"""Compare three trees and check manually recorded same-input trials."""
import argparse
import json
from pathlib import Path
from compare import compare
from proposal import propose, verify_choice
from skill_tree import fingerprint, validate

ROLES = ("old", "new", "fused")
KINDS = ("normal", "conflict", "skip")


def prepare(old, new, fused, approval=None):
    if approval is not None:
        verify_choice(approval, old, new)
    if any(fused.samefile(source) for source in (old, new)):
        raise ValueError("Use an independent candidate directory")
    sources = dict(zip(ROLES, (old, new, fused)))
    roots = {key: str(path.resolve(strict=True)) for key, path in sources.items()}
    checks = {key: fingerprint(path) for key, path in sources.items()}
    changes = {key: compare(old, sources[key], False) for key in ("new", "fused")}
    cases = []
    for kind in scenario_kinds(approval):
        results = {key: {"status": "pending", "evidence": ""} for key in ROLES}
        cases.append(dict(kind=kind, input="", expect="", results=results))
    return dict(schema=2, approval=approval, roots=roots, fingerprints=checks, changes=changes,
                cases=cases, decision="pending", reason="")


def scenario_kinds(approval):
    if approval is None:
        return KINDS
    return ("normal", "old_only", "new_only", "combined", "conflict", "skip")


def require_text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Missing input, expectation, evidence or reason")


def check(report):
    if report["schema"] not in (1, 2) or report["decision"] not in ("keep", "merge", "replace", "separate"):
        raise ValueError("Review needs a decision")
    require_text(report["reason"])
    for key in ROLES:
        if fingerprint(report["roots"][key]) != report["fingerprints"][key]:
            raise ValueError(f"{key} changed; repeat comparison and tests")
    selected = report["decision"]
    if selected == "replace" and report["fingerprints"]["new"] != report["fingerprints"]["fused"]:
        raise ValueError("Replacement must equal the reviewed new source")
    approval = report.get("approval")
    if selected == "merge":
        if not isinstance(approval, dict) or report["schema"] != 2:
            raise ValueError("Merge requires a baseline and explicit user confirmation")
        verify_choice(approval, report["roots"]["old"], report["roots"]["new"])
    if not set(scenario_kinds(approval)).issubset(case["kind"] for case in report["cases"]):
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
    parser.add_argument("--plan", nargs=2, type=Path, metavar=("OLD", "NEW"))
    parser.add_argument("--approval", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--check", type=Path)
    parser.add_argument("--validate", type=Path)
    args = parser.parse_args()
    try:
        if args.approval and (args.check or args.validate or len(args.paths) != 3 or not args.out):
            parser.error("--approval needs OLD NEW FUSED --out FILE")
        if args.plan:
            if args.paths or args.out or args.approval or args.validate or args.check:
                parser.error("--plan only prints the comparison")
            print(json.dumps(propose(*args.plan), indent=2, ensure_ascii=False))
        elif args.validate:
            print(json.dumps(validate(args.validate), ensure_ascii=False))
        elif args.check:
            print(check(json.loads(args.check.read_text(encoding="utf-8-sig"))))
        elif len(args.paths) == 3 and args.out:
            approval = None
            if args.approval:
                approval = json.loads(args.approval.read_text(encoding="utf-8-sig"))
                if not isinstance(approval, dict):
                    raise ValueError("Expected a comparison plan with a recorded decision")
            report = prepare(*args.paths, approval)
            with args.out.open("x", encoding="utf-8") as stream:
                json.dump(report, stream, indent=2, ensure_ascii=False)
        else:
            parser.error("Use --plan OLD NEW, OLD NEW FUSED [--approval PLAN] --out FILE, --check FILE or --validate DIR")
    except (ValueError, OSError, KeyError, TypeError) as exc:
        parser.error(str(exc))
