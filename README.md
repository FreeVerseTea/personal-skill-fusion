# Personal Skill Fusion · 个人技能融合助手

**让 AI 帮你比较同类 Skill，由你选主干并确认合并。**

两份技能八成一样，该留谁的结构？Personal Skill Fusion 会拿同一个任务比较它们的触发条件、实际产物和使用边界。它保留你选定的主干，把另一份真正更强的能力放到合适的场景。你可以继续使用熟悉的旧名字。

**A local-first AI skill for comparing and merging overlapping agent skills.** Show the trade-offs, let the user choose a baseline and authorize this merge, then bring over only the capabilities that earn their place. Python 3.10+, standard library, offline inspection.

## 让 AI 使用

将整个仓库交给能读取本地文件的 AI，或把仓库地址发给支持读取 Git 仓库的助手。下面这段可以直接复制。

> 请阅读仓库根目录的 SKILL.md，把 personal-skill-fusion 用于本次 Skill 比较。只读查看两份来源和本地已有版本，列出共同点、独有能力、冲突和旧调用影响。推荐主干，并等我选定主干、明确确认本次合并。确认后按任务吸收互补能力，实测共性、单项和组合效果，给出恢复办法。

> Read SKILL.md at the repository root. Compare these two skills read-only, show the trade-offs, and ask me to choose a baseline and confirm this merge. Wait for both decisions before creating a merged candidate. Test the common case, each specialty in isolation and their combination.

## 一个例子

同一份文档，A 擅长校对，B 擅长版式。若你选 A，校对约定沿用 A。只做排版时调用 B 的样式能力，原文不变。两者都需要时先定稿后排版。两个来源都有的读写逻辑只保留一份。详见 [带选择和验收的示例](examples/baseline.md)。

如果一个入口已经转交给另一个，或两个技能各自交付不同产物，助手可以建议直接保留。相同内容在不同客户端也可能都有调用者。

## 安装与试用

仓库根目录即技能目录。下载或克隆后保留目录名 personal-skill-fusion。首次使用可把 SKILL.md、agents、scripts 和 references 一起复制到 ~/.codex/skills/personal-skill-fusion/。已有同名版本时先做比较。其他支持 SKILL.md 的助手可以直接阅读入口，按宿主约定使用自己的安装目录。Python 工具只在本机读取指定内容，原代码需先审查。

~~~sh
python -B -X utf8 scripts/scan.py --plugins --groups
python -B -X utf8 scripts/review.py --plan OLD NEW
python -B -X utf8 scripts/callers.py old-name SKILLS_ROOT
python -B -X utf8 -m unittest discover -s tests -v
~~~

OLD 和 NEW 替换为两个技能目录。SKILLS_ROOT 替换为允许检查的目录。第一条按同名和完整资源指纹聚类。第二条只打印来源和文件变化，不会选择主干。Agent 负责阅读内容、解释能力差异、询问用户并如实记录选择。核对和恢复命令见 [操作说明](references/operations.md)。

| 想了解什么 | 打开哪里 |
| --- | --- |
| AI 收到请求时遵循的规则 | [SKILL.md](SKILL.md) |
| 重复、互补、能力覆盖与旧入口 | [能力取舍](references/merge.md) |
| 扫描与文件差异 | [scan.py](scripts/scan.py) · [compare.py](scripts/compare.py) |
| 差异预览、主干与确认记录 | [proposal.py](scripts/proposal.py) · [review.py](scripts/review.py) |
| 引用检查和新技能框架 | [callers.py](scripts/callers.py) · [scaffold.py](scripts/scaffold.py) |
| 产物验收与预演、备份、恢复 | [同题评估](references/evaluation.md) · [switch.py](scripts/switch.py) |
| 同主题下多个专项协作 | [HyperFrames 案例](examples/hyperframes.md) |

## 适用范围

适用于合并和维护 Skill 目录。普通应用代码仓库、Git 历史和数据库迁移需要各自的合并机制。脚本能检查来源版本、记录完整性和测试状态。能力判断、用户授权和实测真实性由人和执行助手负责。切换工具默认预演，仅支持 Codex 已安装的同名个人目录。其他应用和托管插件按各自管理方式处理。

本机报告含路径与实测内容，留在仓库外。首次发布前确认许可、可见范围和版本来源，参见 [发布说明](references/release.md)。
