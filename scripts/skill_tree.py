"""Local Skill inventory primitives. Python 3.10+, no execution of scanned content."""
import hashlib
import json
import os
from pathlib import Path
import re
import stat

IGNORED = {".git", "__pycache__", ".pytest_cache", ".venv", "node_modules"}
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
FIELDS = re.compile(r"^([A-Za-z_-][\w-]*):[ \t]*(.*)$", re.M)


def metadata(raw):
    """Extract only top-level simple strings or indented blocks, never load YAML tags."""
    raw = raw.lstrip("\ufeff").replace("\r\n", "\n")
    block = re.match(r"\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|\Z)", raw, re.S)
    if not block:
        return {}
    header = block[1]
    values = {}
    keys = list(FIELDS.finditer(header))
    for i, match in enumerate(keys):
        key, value = match.groups()
        if key in values:
            raise ValueError(f"Repeated metadata field: {key}")
        if not value or value in (">", "|", ">-", "|-", ">+", "|+"):
            end = keys[i + 1].start() if i + 1 < len(keys) else len(header)
            value = " ".join(header[match.end():end].split())
        elif value.startswith('"') and value.endswith('"'):
            try:
                value = json.loads(value)
            except ValueError:
                value = value[1:-1]
        elif value.startswith("'") and value.endswith("'"):
            value = value[1:-1].replace("''", "'")
        values[key] = value.strip()
    return values


def linked(path):
    info = path.lstat()
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def files(base):
    """No nested link traversal. Report unreadable files instead of returning a partial snapshot."""
    def walk(directory):
        for path in sorted(directory.iterdir()):
            if path.name in IGNORED:
                continue
            if linked(path):
                raise ValueError(f"Linked resource requires review: {path}")
            if path.is_dir():
                yield from walk(path)
            elif path.is_file():
                yield path
            else:
                raise ValueError(f"Not a regular file: {path}")
    yield from walk(base)


def snapshot(root):
    root = Path(root).resolve(strict=True)
    if not (root / "SKILL.md").is_file():
        raise ValueError(f"Missing SKILL.md in {root}")
    result = {}
    for file in files(root):
        digest = hashlib.sha256()
        with file.open("rb") as stream:
            for block in iter(lambda: stream.read(65536), b""):
                digest.update(block)
        result[file.relative_to(root).as_posix()] = digest.hexdigest()
    return result


def fingerprint(root):
    entries = sorted(snapshot(root).items())
    return hashlib.sha256(json.dumps(entries, ensure_ascii=False).encode("utf-8")).hexdigest()


def validate(root):
    root = Path(root).resolve(strict=True)
    digest = fingerprint(root)
    data = (root / "SKILL.md").read_text(encoding="utf-8-sig")
    header = metadata(data)
    name = header.get("name", "")
    if name != root.name or len(name) > 64 or not SLUG.fullmatch(name):
        raise ValueError("Use the folder name as name (lowercase letters, digits, single hyphens, <=64)")
    desc = header.get("description", "")
    if not desc or len(desc) > 1024 or any(c in desc for c in "<>"):
        raise ValueError("Provide a description, 1–1024 characters with no angle brackets")
    if "[TODO" in data or not data.split("---", 2)[-1].strip():
        raise ValueError("Incomplete SKILL.md")
    return {"name": name, "fingerprint": digest, "description": desc}
