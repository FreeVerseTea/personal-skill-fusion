"""Compare three trees and check manually recorded same-input trials."""
import argparse
import json
from pathlib import Path
from compare import compare
from skill_tree import fingerprint, validate

ROLES = ("old", "new", "fused")
KINDS = ("normal", "conflict", "skip")


def prepare(old, new, fused):
    sources = dict(zip(ROLES, (old, new, fused)))
    roots = {key: str(path.resolve(strict=True)) for key, path in sources.items()}
    checks = {key: fingerprint(path) for key, path in sources.items()}
    changes = {key: compare(old, sources[key], False) for key in ("new", "fused")}
    cases = []
    for kind in KINDS:
        results = {key: {"status": "pending", "evidence": ""} for key in ROLES}
        cases.append(dict(kind=kind, input="", expect="", results=results))
    return dict(schema=1, roots=roots, fingerprints=checks, changes=changes,
                cases=cases, decision="pending", reason="")


def require_text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Missing input, expectation, evidence or reason")


def check(report):
    if report["schema"] != 1 or report["decision"] not in ("keep", "merge", "replace", "separate"):
        raise ValueError("Review needs a decision")
    require_text(report["reason"])
    for key in ROLES:
        if fingerprint(report["roots"][key]) != report["fingerprints"][key]:
            raise ValueError(f"{key} changed; repeat comparison and tests")
    selected = report["decision"]
    if selected == "replace" and report["fingerprints"]["new"] != report["fingerprints"]["fused"]:
        raise ValueError("Replacement must equal the reviewed new source")
    if not set(KINDS).issubset(case["kind"] for case in report["cases"]):
        raise ValueError("Missing required scenario")
    for case in report["cases"]:
        require_text(case["input"])
        require_text(case["expect"])
        for key in ROLES:
            result = case["results"][key]
            require_text(result["evidence"])
            if result["status"] not in ("pass", "fail", "blocked"):
                raise ValueError("Incomplete test")
            if selected in ("merge", "replace") and (
                result["status"] == "blocked" or key == "fused" and result["status"] != "pass"
            ):
                raise ValueError(f"Unverified or failed case: {case['kind']} {key}")
    return selected


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="*", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--check", type=Path)
    parser.add_argument("--validate", type=Path)
    args = parser.parse_args()
    try:
        if args.validate:
            print(json.dumps(validate(args.validate), ensure_ascii=False))
        elif args.check:
            print(check(json.loads(args.check.read_text(encoding="utf-8-sig"))))
        elif len(args.paths) == 3 and args.out:
            report = prepare(*args.paths)
            with args.out.open("x", encoding="utf-8") as stream:
                json.dump(report, stream, indent=2, ensure_ascii=False)
        else:
            parser.error("Use OLD NEW FUSED --out FILE, --check FILE or --validate DIR")
    except (ValueError, OSError, KeyError, TypeError) as exc:
        parser.error(str(exc))
