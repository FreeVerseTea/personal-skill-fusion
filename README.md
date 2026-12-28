# Personal Skill Fusion

[English](README.en.md) · [给 AI 的入口](SKILL.md) · [使用示例](examples/baseline.md) · [MIT 许可](LICENSE)

**当两份 Skill 大部分相同、各有一部分更好用时，通过skill升级旧ai，融合成新版本ai。**

Personal Skill Fusion 本身就是一份 Skill。它让 AI 先找本地旧版，解释两份技能各自擅长什么、合并会改变什么。通过选主干并确认后，AI 才开始融合。共性只写一遍，专项能力按场景调用，熟悉的旧名字也可以保留。

适合已有个人模板、经常试用 GitHub 新技能，或同时维护多个 AI 客户端的人。配套脚本使用 Python 3.10+ 标准库，可在本地离线检查。

## 它会怎样帮你选

假设 A 擅长中文校对，B 擅长标题和表格排版。你平时更常校稿，也有习惯的交付模板。

| 你的要求 | 选 A 作主干后，应该看到的结果 |
| --- | --- |
| 只校对 | 改正错字，保留原样式。 |
| 只排版 | 使用 B 的版式能力，原文逐字保留。 |
| 校对并排版 | 先定稿再排版，交付一份结果和一份摘要。 |

如果选 B，原来的模板入口和版式偏好可以沿用，A 只在涉及校对时介入。如果两份技能分别负责不同产物，也可以继续独立。详见 [主干选择案例](examples/baseline.md) 和 [HyperFrames 实测案例](examples/hyperframes.md)。

## 交给 AI 试一次

把本目录或可访问的仓库地址交给支持读取文件的助手，附上两份待比较的技能。可以直接复制这段话：

> 请先阅读仓库根目录的 SKILL.md，用 personal-skill-fusion 比较我指定的两份技能。先只读列出共同点、独有能力、冲突、建议舍弃的规则和旧调用影响。推荐主干并解释理由，等我选主干、确认此次合并。未确认前停在比较结果。

只说“选 A”时，助手还会等你确认是否合并。你也可以在看过差异后一次说清楚“以 A 为主干，确认按这份取舍合并”。来源发生变化时需要重新核对。

## 本地快速体验

下载并解压整个项目，进入名为 `personal-skill-fusion` 的根目录。将以下命令中的 `python` 换成你本机的 Python 3.10+ 命令即可。两条命令都可以在未安装 Skill 时运行。

~~~sh
python -B -X utf8 scripts/scan.py .
python -B -X utf8 scripts/review.py --validate .
~~~

第一条列出仓库中的技能，第二条检查入口、目录名和资源指纹。要比较自己的两份技能，把下面的 `OLD` 和 `NEW` 换成两个包含 `SKILL.md` 的本地目录。

~~~sh
python -B -X utf8 scripts/compare.py OLD NEW --diff
python -B -X utf8 scripts/review.py --plan OLD NEW
~~~

`--plan` 将来源、文件差异和待选字段打印到终端。主干和同意记录初始为空。脚本能检查记录是否齐全、来源文件是否变化。对能力的判断和对用户真实意愿的核实由执行助手负责。

## 安装与使用范围

Codex 首次安装可将 `SKILL.md`、`agents/`、`references/`、`scripts/`、`LICENSE` 和 `THIRD_PARTY_NOTICES.md` 一起复制到 `~/.codex/skills/personal-skill-fusion/`。已设置 `CODEX_HOME` 时用对应目录。已有同名版本请先比较。刷新技能列表后可点名 `$personal-skill-fusion`。其他支持 Skill 的助手按宿主约定放置目录，也可直接读取 [SKILL.md](SKILL.md)。

- **找重复**　[scan.py](scripts/scan.py) 按名称和文件指纹找副本。[compare.py](scripts/compare.py) 对比正文和配套资源。[callers.py](scripts/callers.py) 定位可能受影响的旧名引用。跨应用副本、兼容入口和仅缓存的插件分别核对。
- **选取能力**　参考 [能力取舍](references/merge.md)。AI 判断哪些规则适合就地保留、哪些按需读取，决定冲突时各自负责的范围。对照代码见 [proposal.py](scripts/proposal.py) 和 [review.py](scripts/review.py)。
- **验证与恢复**　用同一组输入覆盖共性、双方专项、组合、冲突和跳过场景。切换默认预演，仅支持 Codex 已安装的同名个人技能。正式切换前备份并校验。详见 [同题验收](references/evaluation.md)、[操作与回滚](references/operations.md) 和 [switch.py](scripts/switch.py)。
- **新建技能**　[scaffold.py](scripts/scaffold.py) 可生成带示例评测的初始目录。

## 隐私、贡献与许可

比较工具在本机读取指定目录。报告和文本差异可能包含本机路径、私有规则和业务素材，公开前请脱敏。安装或执行候选脚本前另行审查。支持的对象是 Skill 目录，普通应用代码的 Git 合并需使用相应开发工具。

欢迎提交可复现的误判和边界用例。见 [贡献指南](CONTRIBUTING.md) 和 [发布检查](references/release.md)。

项目采用 [MIT License](LICENSE)。分发时保留版权与许可声明。项目参考了 `consolidate-skills` 的重复分类和旧名兼容设计，出处和原许可见 [第三方声明](THIRD_PARTY_NOTICES.md)。通过本工具处理的第三方技能各自沿用原有许可。
