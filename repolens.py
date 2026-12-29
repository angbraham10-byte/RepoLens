"""RepoLens 0.1 — local documentation checks."""
import argparse
import json
import re
from pathlib import Path

FILES = {
    "readme": ("readme", "Describe the project and its intended users in README.md."),
    "license": ("license|licence|copying", "Add the applicable license text at the root."),
    "contributing": ("contributing", "Explain how to run tests and submit changes."),
    "security": ("security", "Document a private channel for reporting security issues."),
}
SECTIONS = {
    "setup": ("installation|install|setup|getting started|quick start|instalación|inicio rápido",
              "Add a Setup heading with prerequisites and installation steps."),
    "usage": ("usage|examples?|how to use|uso|ejemplos?",
              "Add a Usage heading with a command and its expected result."),
    "tests": ("tests?|testing|running tests|pruebas",
              "Add a Testing heading with the test command."),
}


def headings(text):
    fence = None
    for line in text.splitlines():
        if fence:
            if re.fullmatch(r" {0,3}" + fence[0] + "{%d,}" % len(fence) + r"\s*", line):
                fence = None
            continue
        start = re.match(r" {0,3}(`{3,}|~{3,})", line)
        if start:
            fence = start[1]
            continue
        title = re.match(r" {0,3}#{1,6}\s+(.+)", line)
        if title:
            yield title[1].strip(" #:\t").casefold()


def audit(root):
    root = Path(root)
    if not root.is_dir():
        raise ValueError("Choose a directory.")
    found = {}
    for folder in (root, root / "docs", root / ".github"):
        if folder != root and (folder.is_symlink() or not folder.is_dir()):
            continue
        for path in sorted(folder.iterdir()):
            if path.is_symlink() or not path.is_file():
                continue
            for key, (pattern, _) in FILES.items():
                if key in found or (key == "license" and folder != root):
                    continue
                if re.fullmatch(r"(?:" + pattern + r")(?:\.(?:md|txt|rst))?", path.name, re.I):
                    with path.open("rb") as stream:
                        content = stream.read(262144).decode("utf-8-sig", "replace")
                    if content.strip():
                        found[key] = (str(path.relative_to(root)), content)
    evidence = {key: value[0] for key, value in found.items()}
    for title in headings(found.get("readme", ("", ""))[1]):
        for key, (pattern, _) in SECTIONS.items():
            if re.fullmatch(pattern, title):
                evidence.setdefault(key, title)
    return [{"check": key, "found": evidence.get(key), "action": "" if key in evidence else tip}
            for key, (_, tip) in {**FILES, **SECTIONS}.items()]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", default=".")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--strict", action="store_true", help="Exit 1 for missing items")
    args = parser.parse_args()
    try:
        rows = audit(args.directory)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    passed = sum(bool(row["found"]) for row in rows)
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    else:
        print(f"RepoLens | {passed}/{len(rows)} checks passed")
        for row in rows:
            print("OK  " if row["found"] else "TODO", row["check"], "-", row["found"] or row["action"])
    return int(args.strict and passed != len(rows))


if __name__ == "__main__":
    raise SystemExit(main())
