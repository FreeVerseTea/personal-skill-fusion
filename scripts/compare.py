"""Compare two local skill directories, old first. Read-only, Python 3.10+."""
import argparse
from skill_tree import snapshot
import json
import sys
from difflib import unified_diff
from pathlib import Path


def compare(old, new, show_diff):
    before, after = snapshot(old), snapshot(new)
    result = {"old": str(old.resolve()), "new": str(new.resolve()),
              "same_directory": old.samefile(new), "identical": before == after,
              "added": sorted(after.keys() - before.keys()),
              "removed": sorted(before.keys() - after.keys()), "changed": []}
    for name in sorted(before.keys() & after.keys()):
        if before[name] == after[name]:
            continue
        change = {"path": name, "old_sha256": before[name], "new_sha256": after[name]}
        left, right = old / name, new / name
        if show_diff and max(left.stat().st_size, right.stat().st_size) <= 512000:
            try:
                a, b = [p.read_text(encoding="utf-8-sig") for p in (left, right)]
                if "\0" not in a and "\0" not in b:
                    change["normalized_equal"] = (a == b)
                    change["diff"] = list(unified_diff(a.splitlines(), b.splitlines(),
                                                       "old/"+name, "new/"+name, lineterm=""))
            except UnicodeError:
                pass
        result["changed"].append(change)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old", type=Path)
    parser.add_argument("new", type=Path)
    parser.add_argument("--diff", action="store_true", help="Include small UTF-8 text diffs")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        print(json.dumps(compare(args.old, args.new, args.diff), ensure_ascii=False, indent=2))
    except (OSError, ValueError) as error:
        parser.error(str(error))
