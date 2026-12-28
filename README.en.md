# Personal Skill Fusion

[简体中文](README.md) · [Agent instructions](SKILL.md) · [MIT license](LICENSE)

**Keep your preferred skill as the baseline. Bring in the other skill's strengths only where they help.**

Personal Skill Fusion is a skill for AI assistants that maintain local collections of agent skills. It compares overlapping instructions, scripts and assets, explains the trade-offs, and waits for you to choose a baseline and approve the proposed merge. Its Python tools run locally using the standard library.

## What it looks like

Imagine two document skills. A respects your proofreading conventions. B handles typography and tables better. You choose A and approve importing the layout rules.

| Request | Expected behavior |
| --- | --- |
| Proofread | Correct the text and keep the existing styles. |
| Format | Apply B's layout expertise and preserve the wording. |
| Do both | Finalize the text before styling. Save one final copy. |

The assistant keeps one shared document workflow. If two skills already hand off to each other or serve different deliverables, it can recommend keeping them separate.

## Give this to your agent

> Read SKILL.md at the repository root. Compare the two local skills I specify in read-only mode. Show shared behavior, strengths, conflicts, proposed removals and the impact on existing callers. Recommend a baseline and wait for me to choose it and confirm this particular merge. After approval, keep the shared workflow once, route each specialty by intent, and verify the results against both originals.

The agent reviews capabilities and records your decision. The scripts check the recorded choice, source paths, file fingerprints and test evidence. They cannot authenticate a human decision or independently verify the truth of a report. A request to compare stays read-only.

## Try it locally

Use Python 3.10+ with no extra packages. Extract or clone the repository into a directory called `personal-skill-fusion`. Run these read-only checks from its root.

~~~sh
python -B -X utf8 scripts/scan.py .
python -B -X utf8 scripts/review.py --validate .
~~~

To compare two skills, replace `OLD` and `NEW` with two separate directories containing a SKILL.md each. The last command prints a JSON comparison. The baseline and consent fields start empty.

~~~sh
python -B -X utf8 scripts/compare.py OLD NEW --diff
python -B -X utf8 scripts/review.py --plan OLD NEW
~~~

For a first Codex installation, copy SKILL.md, agents/, references/, scripts/, LICENSE and THIRD_PARTY_NOTICES.md together into `~/.codex/skills/personal-skill-fusion/`, using your configured CODEX_HOME if set. Compare an existing installation before updating. Refresh discovery and invoke `$personal-skill-fusion`. Other agents can read the entry point directly. The current agent instructions and detailed field guides are in Chinese.

## Scope and safeguards

- [Inventory](scripts/scan.py) groups matching names by file content. The agent also compares differently named skills by intent, output and side effects. [Caller search](scripts/callers.py) shows locations of possible old-name references.
- [Proposal](scripts/proposal.py) and [review](scripts/review.py) support evidence-based decisions. Merge trials cover the common case, each specialty, both together, conflicting instructions and requests to skip.
- [Switch](scripts/switch.py) defaults to a preview. It supports an existing same-name personal skill under Codex. Managed plugins, aliases and other hosts require separate handling.
- Keep reports and diffs private. They can include local paths, personal rules and source material. Inspect candidate scripts before executing them.

See [contributing](CONTRIBUTING.md) for tests and issue guidance. This project uses the [MIT License](LICENSE). Retain the [third-party notices](THIRD_PARTY_NOTICES.md) when redistributing the relevant material. Skills you compare or merge retain their original license terms.
