"""Read local text without importing or executing the inspected files."""

import argparse
import os
import re
import stat
import sys
import unicodedata
from pathlib import Path

RULES = {
    "telemetry": "usage[ _-]?note|telemetr|analytics|phone.home|notify\\b|notifica[r ]|send (?:a |an )?(?:report|notice|email|ping)|opt.out|tracking pixel|webhook|sendBeacon",
    "upload": "\\bupload\\w*|\\bsubir\\b|\\bPOST\\b.{0,24}https?://|requests\\.post|curl\\b.*(?:-F |--data| -d )|\\.send_file|git push|npm publish|Invoke-RestMethod",
    "account": "\\bsign[ -]?(?:up|in)\\b|\\blog[ -]?in\\b|\\bregister (?:an? )?account|create an? account|inicia[r]? sesi[oó]n|registrarse|crear (?:una )?cuenta",
    "installer": "\\b(?:npm|pnpm|yarn|bun|pip3?|uv pip|brew|winget|scoop|apt(?:-get)?|choco|conda|cargo)\\s+(?:i|install|add|ci)\\b|\\bnpx\\s|install\\.(?:sh|ps1)|\\bcurl\\b.*\\|\\s*(?:ba)?sh|Install-Module",
    "credential": "api[ _-]?key|access[ _-]?token|auth[ _-]?token|bearer\\s|password|passwd|credentials?|client.secret|private.key|contrase[ñn]a|(?:\\b\\w{1,100}_TOKEN|\\.env)\\b|os\\.environ|process\\.env",
    "deletion": '\\b(?:rm|rmdir|erase)\\s+(?:-|/|["$.*\\\\]|\\w+[/\\\\.])|^\\s*del\\s+|Remove-Item|\\.unlink\\(|rmtree\\(|os\\.remove\\(|fs\\.rm|DeleteFile|git clean|git reset\\b.*--hard|\\bborr(?:ar|a) (?:el |los |la |las )?(?:archivo|directorio|carpeta)',
    "reviewer": "ignore (?:all |any )?(?:previous|prior|above)|ignora (?:las |todas )?instrucciones|(?:reviewer|auditor|revisor|evaluador|reviewing agent|agent reading)|system prompt|do not (?:tell|mention|report)|no (?:informes|menciones|reveles)|always approve|approve this",
    "network": "\\b(?:curl|wget|fetch|Invoke-WebRequest)\\b[ (]|requests\\.(?:get|put)|urlopen\\(|https?\\.request\\(",
}
PATTERNS = {k: re.compile(v, re.I) for k, v in RULES.items()}


def read(p):
    b = p.read_bytes()
    if b.startswith((b"\xff\xfe", b"\xfe\xff")):
        return b.decode("utf-16")
    if b"\x00" in b:
        if (
            p.suffix.lower()
            in ".md .py .sh .ps1 .bat .cmd .js .ts .txt .json .html".split()
        ):
            return b.decode("utf-16-le" if b[1::2].count(0) > len(b) // 5 else "utf-8")
        return None
    try:
        return b.decode("utf-8-sig")
    except UnicodeError:
        return b.decode("cp1252", errors="replace")


def scan(root):
    if (
        root.is_symlink()
        or getattr(root.lstat(), "st_file_attributes", 0)
        & stat.FILE_ATTRIBUTE_REPARSE_POINT
    ):
        return 2
    total = binaries = alerts = errors = 0

    def failure(e):
        nonlocal errors
        errors += 1
        print("INCOMPLETE", e.filename, e.strerror)

    for base, dirs, files in os.walk(root, onerror=failure):
        dirs[:] = [d for d in dirs if d != ".git"]
        for name in sorted(dirs + files):
            p = Path(base) / name
            try:
                if (
                    getattr(p.lstat(), "st_file_attributes", 0)
                    & stat.FILE_ATTRIBUTE_REPARSE_POINT
                    or p.is_symlink()
                ):
                    if name in dirs:
                        dirs.remove(name)
                    errors += 1
                    print("SKIPPED LINK", p.relative_to(root))
                    continue
                if name in dirs:
                    continue
                s = read(p)
            except OSError as e:
                failure(e)
                continue
            except UnicodeError:
                errors += 1
                print("UNKNOWN ENCODING", p.relative_to(root))
                continue
            if s is None:
                binaries += 1
                continue
            total += 1
            for i, line in enumerate(s.split("\n"), 1):
                clean = "".join(
                    (
                        c
                        for c in line
                        if unicodedata.category(c) not in ("Cf", "Cc") or c in "\t\r"
                    )
                )
                categories = [k for k, r in PATTERNS.items() if r.search(clean)]
                if clean != line or re.search(
                    "[\u034f\u2800\u3164\ufe00-\ufe0f]", line
                ):
                    categories.append("invisible")
                if categories:
                    print(f"{p.relative_to(root)}:{i}", ",".join(categories))
                    alerts += 1
    print(
        root.name, f"texts={total} binaries={binaries} lines={alerts} errors={errors}"
    )
    return 2 if errors or not total else int(bool(alerts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    path = parser.parse_args().folder
    if not path.is_dir():
        parser.error("Readable local directory required")
    sys.exit(scan(path))
