"""Save a local branch via an alternate Git index without switching branches."""

import argparse
import datetime
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

SENSITIVE = re.compile(
    rb"sk-[A-Za-z0-9_-]{24,}|gh[pousr]_[A-Za-z0-9]{30,}|AIza[0-9A-Za-z_-]{30,}|AKIA[0-9A-Z]{16}|PRIVATE KEY"
)


def git(repo, *args, index=None, data=None):
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0")
    if index is not None:
        env["GIT_INDEX_FILE"] = str(index)
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        env=env,
        input=data,
        stdout=subprocess.PIPE,
        check=True,
    ).stdout


def state(repo):
    return tuple(
        git(repo, *args)
        for args in [
            ("status", "--porcelain=v1", "-uall", "-z"),
            ("ls-files", "-s", "-z"),
            ("rev-parse", "HEAD"),
            ("rev-parse", "--abbrev-ref", "HEAD"),
        ]
    )


def snapshot(repo, branch, limit):
    if limit <= 0 or any(
        name in os.environ for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE")
    ):
        raise ValueError("Use a positive size and a normal Git environment")
    root = Path(os.fsdecode(git(repo, "rev-parse", "--show-toplevel").rstrip(b"\r\n")))
    git(root, "check-ref-format", "--branch", branch)
    if (
        branch.startswith("-")
        or branch.startswith("@{")
        or git(root, "branch", "--list", branch)
    ):
        raise ValueError("Choose an unused branch name")
    before = state(root)
    base = before[2].strip().decode()
    with tempfile.TemporaryDirectory() as folder:
        index = Path(folder) / "index"
        source = (
            Path(os.fsdecode(git(root, "rev-parse", "--absolute-git-dir").strip()))
            / "index"
        )
        if source.exists():
            shutil.copyfile(source, index)
        git(root, "add", "-A", index=index)
        changes = git(
            root,
            "diff",
            "--cached",
            "--name-only",
            "--diff-filter=d",
            "-z",
            base,
            index=index,
        )
        excluded = []
        for name in changes.split(b"\0"):
            if name and (root / os.fsdecode(name)).lstat().st_size > limit * 1048576:
                excluded.append(name)
                print("Excluded by size:", os.fsdecode(name))
        if excluded:
            git(
                root,
                "--literal-pathspecs",
                "reset",
                "-q",
                base,
                "--pathspec-from-file=-",
                "--pathspec-file-nul",
                index=index,
                data=b"\0".join(excluded) + b"\0",
            )
        patch = git(
            root,
            "diff",
            "--cached",
            "--no-ext-diff",
            "--no-textconv",
            "--no-color",
            base,
            index=index,
        )
        if not patch:
            print("Nothing to save")
            return
        if any(
            line.startswith(b"+") and SENSITIVE.search(line)
            for line in patch.splitlines()
        ):
            raise ValueError("Review possible sensitive additions before retrying")
        tree = git(root, "write-tree", index=index).strip().decode()
        commit = (
            git(
                root,
                "commit-tree",
                tree,
                "-p",
                base,
                "-m",
                "Local work snapshot",
                index=index,
            )
            .strip()
            .decode()
        )
        if before != state(root):
            raise ValueError("Repository changed before saving")
        git(root, "branch", "--no-track", branch, commit)
        if before != state(root):
            raise ValueError("Branch saved but repository state changed")
        print("Saved", branch, commit, "with unchanged status, index entries and HEAD")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("repo", type=Path)
    p.add_argument(
        "--branch", default=datetime.datetime.now().strftime("snapshot/%Y%m%d-%H%M%S")
    )
    p.add_argument("--max-mb", type=int, default=3)
    args = p.parse_args()
    try:
        snapshot(args.repo, args.branch, args.max_mb)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        p.error(str(error))
