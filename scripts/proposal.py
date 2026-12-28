"""Read-only evidence for a choice. Never select or authorize a baseline here."""
from pathlib import Path
import re

from compare import compare
from skill_tree import fingerprint, metadata


def describe(root):
    text = (root / "SKILL.md").read_text(encoding="utf-8-sig")
    fields = metadata(text)
    name = fields.get("name", "")
    if not name:
        raise ValueError(f"Missing skill name: {root}")
    links = re.findall(r"\]\(\.\./([^/()]+)/SKILL\.md\)", text)
    return dict(path=str(root), name=name, description=fields.get("description", ""),
                links=sorted(set(links)), fingerprint=fingerprint(root))


def propose(old, new):
    left, right = (Path(path).resolve(strict=True) for path in (old, new))
    delta = compare(left, right, False)
    if delta["same_directory"]:
        raise ValueError("One physical directory; count this alias once")
    return dict(sources={"old": describe(left), "new": describe(right)},
                files={"added": delta["added"], "removed": delta["removed"],
                       "changed": [item["path"] for item in delta["changed"]]},
                differences="", baseline="", consent="")


def verify_choice(plan, old, new):
    """Bind the user's recorded choice to this pair, including its current contents."""
    if plan.get("baseline") not in ("old", "new"):
        raise ValueError("Ask which skill to use as baseline")
    for key in ("differences", "consent"):
        value = plan.get(key)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Missing {key}; present differences and ask for confirmation")
    for key, source in (("old", old), ("new", new)):
        saved = plan["sources"][key]
        actual = Path(source).resolve(strict=True)
        if saved["path"] != str(actual) or saved["fingerprint"] != fingerprint(actual):
            raise ValueError(f"{key} source changed; show differences and confirm again")
    if Path(old).samefile(new):
        raise ValueError("One physical directory cannot be merged with itself")
