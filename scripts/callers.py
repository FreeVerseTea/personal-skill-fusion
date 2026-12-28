"""Find references to a skill name in explicitly scoped local text. Read-only."""
import argparse
import json
from pathlib import Path
import re
import sys

from skill_tree import SLUG, files, linked

TEXT = {".md", ".mdx", ".yaml", ".yml", ".json", ".toml", ".txt", ".py",
        ".mjs", ".js", ".ts", ".sh", ".ps1", ".cmd", ".bat"}


def mentions(name, roots):
    if not SLUG.fullmatch(name):
        raise ValueError("Use a skill name without a slash or dollar prefix")
    word = re.compile(r"(?<![\w-])" + re.escape(name) + r"(?![\w-])", re.ASCII | re.I)
    seen = set()
    for root in roots:
        if linked(root):
            raise ValueError(f"Inspect linked root separately: {root}")
        for path in files(root) if root.is_dir() else (root,):
            if path.suffix.lower() not in TEXT or path.resolve() in seen:
                continue
            if not path.is_file():
                raise ValueError(f"Expected a regular text file: {path}")
            seen.add(path.resolve())
            with path.open(encoding="utf-8-sig") as stream:
                for number, line in enumerate(stream, 1):
                    if word.search(line):
                        yield {"file": str(path), "line": number}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name")
    parser.add_argument("roots", nargs="+", type=Path)
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        for hit in mentions(args.name, args.roots):
            print(json.dumps(hit, ensure_ascii=False))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
