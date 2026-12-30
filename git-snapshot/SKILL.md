---
name: git-snapshot
description: Use when authorized to save pending changes on a new local branch while preserving the current index and HEAD.
---

# git-snapshot

Confirm exclusive access and inspect `git status --short -uall`. Review ignored files and sensitive data separately. Use a trusted repository with Git 2.40+ and a configured identity. Git filters may run.

Run `python scripts/snapshot.py . --branch snapshot/check --max-mb 3` from this skill with the repository path in place of the dot. It writes Git objects and a local branch. Review size exclusions and stop on flagged additions. Inspect `git show --stat snapshot/check`. A status check cannot detect every concurrent edit.

## Before a cleanup or handoff

Use this before an authorized move, merge, worktree retirement or change of writer when edits exist only on disk. Prefer a normal reviewed commit for your own finished changes. The repository needs an existing HEAD. Stop if another writer is active, the repository is untrusted or the current state is unclear.

1. Inspect staged, unstaged and untracked paths. Check `git status --ignored --short` for material that needs separate handling. Check submodules separately. Untracked ignored files stay out. A tracked deletion is part of the snapshot.
2. Pick an unused name. The default is snapshot/ followed by local date and time. The default cap is 3 MiB per changed file. Larger files revert to their HEAD content in the snapshot or stay absent if new. This cap applies after staging. Git can still write objects for excluded files.
3. A temporary index stages the working tree. The script scans added diff lines before creating a commit and branch. Binary contents and unfamiliar secret formats can escape detection. Stop on a warning and review locally. Never publish the branch by implication.
4. Check the saved branch and the unchanged status, index entries and HEAD message. If the state changed, inspect both versions before retrying. An empty diff yields “Nothing to save”. It creates no recovery point.

## Worked recovery

Suppose a repository named paper boat contains a modified outline, a new sketch, an ignored cache and a 9 MiB export. From this skill run

~~~sh
python scripts/snapshot.py "paper boat" --branch snapshot/draft
git -C "paper boat" diff --stat HEAD snapshot/draft
git -C "paper boat" show snapshot/draft:outline.md
~~~

Expect the outline and sketch, with a size warning for the export. Flag any excluded sole copy to the owner before cleanup. To recover text into a new file, inspect the destination first and use `git show snapshot/draft:outline.md` from the repository. For exact bytes use a binary-safe output method. Do not overwrite the active draft.

The root test `python -m unittest test_workshop.Workshop.test_snapshot` simulates Git calls, including a rejected addition. Verify actual branch contents separately in an authorized repository.

## Origin

Pending work was discovered just before removing a worktree. A trial backup also captured a large disposable export. An independent branch preserves a recovery point while the size check makes omissions visible.
