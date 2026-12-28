"""Create a staged skill without overwriting an existing directory."""
import argparse
import json
from pathlib import Path
from skill_tree import SLUG


def create(parent, name, description):
    if not SLUG.fullmatch(name) or len(name) > 64:
        raise ValueError("Invalid skill name")
    if not description.strip() or len(description) > 1024 or any(c in description for c in "<>\r\n"):
        raise ValueError("Invalid description")
    root = parent / name
    root.mkdir(parents=True, exist_ok=False)
    for folder in ("agents", "scripts", "references", "assets", "evals"):
        (root / folder).mkdir()
    desc = json.dumps(description, ensure_ascii=False)
    (root / "SKILL.md").write_text(
        f"---\nname: {name}\ndescription: {desc}\n---\n\n# {name}\n\n"
        "## 目标与默认偏好\n\n[TODO 写清要交付的结果、可调整的偏好和验收依据]\n\n"
        "## 何时切换或跳过\n\n[TODO 按场景说明需要的专项、保护范围和恢复方式]\n", encoding="utf-8")
    (root / "agents/openai.yaml").write_text(
        f'interface:\n  display_name: "{name}"\n  short_description: {desc}\n'
        f'  default_prompt: "使用 $' + name + ' 处理当前请求。"\n', encoding="utf-8")
    cases = [{"kind": kind, "input": "", "expect": ""} for kind in ("normal", "conflict", "skip")]
    (root / "evals/cases.json").write_text(json.dumps(cases, indent=2) + "\n", encoding="utf-8")
    return root


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name")
    parser.add_argument("--path", required=True, type=Path)
    parser.add_argument("--description", required=True)
    args = parser.parse_args()
    try:
        print(create(args.path, args.name, args.description))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
