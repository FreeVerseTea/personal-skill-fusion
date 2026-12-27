"""Read-only local inventory. A plugin cache is not proof of activation."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from skill_tree import IGNORED, fingerprint, linked, metadata


def inventory(roots, *, deep=False, issues=None):
    seen, walked = {}, set()

    def report(path, error):
        if issues is not None:
            issues.append(str(path))
        print(f"{path}: {error}", file=sys.stderr)

    def visit(folder):
        try:
            key = folder.resolve(strict=True)
            if key in walked:
                return
            walked.add(key)
            for entry in sorted(folder.iterdir()):
                if entry.name in IGNORED:
                    continue
                if entry.name == "SKILL.md" and entry.is_file():
                    record(entry)
                elif entry.is_dir():
                    if linked(entry):
                        if (entry / "SKILL.md").is_file():
                            record(entry / "SKILL.md")
                        else:
                            report(entry, "Linked directory skipped; supply as an explicit root if intended")
                    else:
                        visit(entry)
        except (ValueError, RuntimeError, OSError) as exc:
            report(folder, exc)

    def record(file):
        try:
            actual = file.resolve(strict=True)
            if actual in seen:
                if file != actual and str(file) not in seen[actual]["aliases"]:
                    seen[actual]["aliases"].append(str(file))
                return
            if linked(file):
                raise ValueError("Linked entry file; inspect manually")
            data = actual.read_bytes()
            raw = data.decode("utf-8-sig")
            header = metadata(raw)
            item = dict(name=header.get("name") or file.parent.name,
                        description=header.get("description", ""), lines=len(raw.splitlines()),
                        path=str(actual), aliases=[] if actual == file else [str(file)],
                        sha256=hashlib.sha256(data).hexdigest())
            if deep:
                item["tree_sha256"] = fingerprint(actual.parent)
            seen[actual] = item
        except (ValueError, OSError, RuntimeError, UnicodeError) as exc:
            report(file, exc)

    for root in roots:
        if not root.is_dir():
            report(root, "Missing scan root")
            continue
        visit(root)
    return list(seen.values())


def groups(items):
    by_name = {}
    for item in items:
        variants = by_name.setdefault(item["name"], {})
        variants.setdefault(item["tree_sha256"], []).append(item["path"])
    for name, variants in by_name.items():
        count = sum(len(paths) for paths in variants.values())
        if count > 1:
            yield dict(name=name, copies=count, identical=len(variants) == 1, variants=variants)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("roots", nargs="*", type=Path)
    parser.add_argument("--plugins", action="store_true")
    parser.add_argument("--match", help="Regular expression for name or description")
    parser.add_argument("--deep", action="store_true", help="Hash support files too")
    parser.add_argument("--groups", action="store_true", help="Group repeated names by full hash")
    args = parser.parse_args()
    home = Path.home()
    codex = Path(os.getenv("CODEX_HOME") or home / ".codex")
    roots = args.roots or [Path.cwd()/".agents/skills", codex/"skills", home/".agents/skills"]
    if args.plugins:
        roots.append(codex/"plugins/cache")
    try:
        pattern = re.compile(args.match, re.I) if args.match else None
    except re.error as exc:
        parser.error(str(exc))
    issues = []
    matched = []
    for item in inventory(roots, deep=args.deep or args.groups, issues=issues):
        if not pattern or pattern.search(item["name"] + " " + item["description"]):
            matched.append(item)
    for item in groups(matched) if args.groups else matched:
        print(json.dumps(item, ensure_ascii=False))
    return int(bool(issues) and bool(args.roots))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
