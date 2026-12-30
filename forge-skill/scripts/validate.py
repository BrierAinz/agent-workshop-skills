"""Validate a bilingual skill directory and its script references offline."""

import argparse
import re
from pathlib import Path

SECRET = re.compile(
    r"sk-[A-Za-z0-9_-]{24,}|gh[pousr]_[A-Za-z0-9]{30,}|AIza[0-9A-Za-z_-]{30,}|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY"
)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", re.I)


def validate(folder):
    failures = []
    if (
        not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", folder.name)
        or len(folder.name) > 64
    ):
        failures.append("Use lowercase words separated by hyphens, up to 64 characters")
    for filename, heading, trigger in [
        ("SKILL.md", "## Origin", "use"),
        ("SKILL.es.md", "## Origen", "usar"),
    ]:
        f = folder / filename
        if not f.is_file():
            failures.append(f"Missing {filename}")
            continue
        text = f.read_text("utf8")
        match = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
        if not match:
            failures.append(f"{filename} needs UTF-8 without BOM and front matter")
            continue
        fields = dict(re.findall(r"^([\w-]+):[ \t]*(.*)$", match[1], re.M))
        desc = fields.get("description", "")
        if fields.get("name") != folder.name:
            failures.append(f"Name mismatch in {filename}")
        if (
            not 80 <= len(desc) <= 1024
            or trigger not in desc.lower()
            or re.search(r":\s|\s#", desc)
        ):
            failures.append(
                f"Check the trigger, length and YAML punctuation in {filename}"
            )
        body = match[2]
        if len(body.splitlines()) > 100 or heading not in body:
            failures.append(f"Check length and provenance in {filename}")
        for ref in re.findall(r"scripts/[\w.-]+\.py", body):
            if not (folder / ref).is_file():
                failures.append(f"Missing {ref}")
    for file in folder.rglob("*"):
        if file.is_file() and "__pycache__" not in file.parts:
            text = file.read_text("utf8", errors="ignore")
            if SECRET.search(text) or EMAIL.search(text):
                failures.append(f"Review possible sensitive data in {file.name}")
    return failures


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    errors = validate(p.parse_args().folder.resolve())
    for error in errors:
        print(error)
    print("INVALID" if errors else "VALID")
    raise SystemExit(int(bool(errors)))
