"""Preview or switch an existing personal skill. Never execute candidate scripts."""
import argparse
import json
import os
from pathlib import Path
import shutil
import tempfile
from review import check
from skill_tree import IGNORED, SLUG, snapshot, fingerprint, linked, validate


def inspect_tree(root):
    for item in root.iterdir():
        if linked(item) or item.name in IGNORED or item.stat().st_nlink > 1 and item.is_file():
            raise ValueError(f"Linked or ignored entry; inspect manually: {item}")
        if item.is_dir():
            inspect_tree(item)
        elif not item.is_file():
            raise ValueError(f"Special file: {item}")


def plain(path):
    for item in (path, *path.parents):
        if os.path.lexists(item) and linked(item):
            raise ValueError(f"Linked path: {item}")


def switch_files(target, staged, previous, expected, desired):
    """Fallback for a Windows host holding the skill directory open."""
    shutil.copytree(target, previous, symlinks=True)
    inspect_tree(previous)
    if fingerprint(previous) != expected or fingerprint(target) != expected:
        raise ValueError("Backup changed")
    before, after = snapshot(previous), snapshot(staged)
    displaced = previous.parent / "displaced"
    moves = []
    try:
        for key in sorted(before.keys() | after.keys(), key=lambda k: k == "SKILL.md"):
            if before.get(key) == after.get(key):
                continue
            live = target / key
            saved = displaced / key
            if key in before:
                saved.parent.mkdir(parents=True, exist_ok=True)
                live.rename(saved)
                moves.append((saved, live))
            if key in after:
                live.parent.mkdir(parents=True, exist_ok=True)
                (staged / key).rename(live)
                moves.append((live, staged / key))
        if fingerprint(target) != desired:
            raise ValueError("File switch mismatch")
    except BaseException:
        for src, dest in reversed(moves):
            src.rename(dest)
        raise


def switch(home, report_path=None, restore=None, apply=False):
    home = home.absolute()
    plain(home)
    skills = home / "skills"
    vault = home / "skill-backups"
    plain(skills)
    plain(vault)
    if restore:
        plain(restore.absolute())
        folder = restore.resolve(strict=True)
        if folder.parent != vault.resolve():
            raise ValueError("Expected a direct backup folder")
        plain(folder / "restore.json")
        meta = json.loads((folder / "restore.json").read_text(encoding="utf-8-sig"))
        if not SLUG.fullmatch(meta["name"]):
            raise ValueError("Invalid backup name")
        source = folder / meta["name"]
        expected, desired = meta["installed"], meta["previous"]
    else:
        review = json.loads(report_path.read_text(encoding="utf-8-sig"))
        if check(review) not in ("merge", "replace"):
            raise ValueError("No switch requested in review")
        source = Path(review["roots"]["fused"]).resolve(strict=True)
        expected, desired = (review["fingerprints"][key] for key in ("old", "fused"))
    plain(source)
    name = validate(source)["name"]
    target = skills / name
    plain(target)
    if restore and not folder.name.startswith(name + "-"):
        raise ValueError("Wrong backup folder")
    if not restore and target.resolve() != Path(review["roots"]["old"]):
        raise ValueError("Target must match reviewed installation")
    if source.is_relative_to(skills.resolve()) or vault.is_relative_to(source) or skills.is_relative_to(source):
        raise ValueError("Use a separate staging tree")
    inspect_tree(source)
    inspect_tree(target)
    if fingerprint(source) != desired or fingerprint(target) != expected:
        raise ValueError("Source or installation changed")
    if desired == expected:
        return "Already identical"
    if not apply:
        return f"Preview: {source} -> {target}"
    vault.mkdir(exist_ok=True)
    backup = Path(tempfile.mkdtemp(prefix=name + "-", dir=vault))
    staged = backup / "staged"
    previous = backup / name
    shutil.copytree(source, staged, symlinks=True)
    inspect_tree(staged)
    if fingerprint(staged) != desired or fingerprint(target) != expected:
        raise ValueError("Changed during staging")
    (backup / "restore.json").write_text(json.dumps(dict(
        name=name, previous=expected, installed=desired), indent=2), encoding="utf-8")
    try:
        target.rename(previous)
    except PermissionError:
        switch_files(target, staged, previous, expected, desired)
        return f"Installed {target} (file mode)\nBackup {backup}"
    try:
        if fingerprint(previous) != expected:
            raise ValueError("Backup mismatch")
        staged.rename(target)
        if fingerprint(target) != desired:
            target.rename(backup / "failed")
            raise ValueError("Installation mismatch")
    except BaseException:
        if not os.path.lexists(target):
            previous.rename(target)
        raise
    return f"Installed {target}\nBackup {backup}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--report", type=Path)
    action.add_argument("--restore", type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    try:
        base = Path(os.getenv("CODEX_HOME") or Path.home() / ".codex")
        print(switch(base, args.report, args.restore, args.apply))
    except (ValueError, OSError, KeyError, TypeError) as exc:
        parser.error(str(exc))
