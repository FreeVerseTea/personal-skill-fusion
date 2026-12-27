# Personal Skill Fusion · 个人技能融合

把你正在用的 Skill 和新版本放在同一组任务里验证。可以从一次只读盘点开始，也可以生成新技能骨架，准备融合候选，再切换和回滚。适合维护个人规则、上游技能和插件并存的 Codex 环境。

**Python 3.10+ · 标准库 · 默认预演 · 中文工作流**

## 直接使用

下载并解压，或克隆到名为 personal-skill-fusion 的独立目录。仓库根目录就是 Skill。若个人技能目录尚无同名入口，把 SKILL.md、agents、scripts 和 references 一起复制到 ~/.codex/skills/personal-skill-fusion/。设置了 CODEX_HOME 时使用对应目录。已安装的用户先比较新旧版本，再按下文切换。刷新技能列表后试用以下请求。

> 用 $personal-skill-fusion 扫描我的 Skill，列出同名不同版和异名同功能的候选，只读比较。
>
> 用 $personal-skill-fusion 对比这两份技能。用同一份样例实测，保留我的模板，择优合并，验证旧入口和恢复路径。

希望以后收到新版本时自动先查旧版，可把下面一句加入个人 AGENTS.md。

> 收到第三方 Skill 链接、新版目录或技能包并准备安装、更新、合并或替换时，先用 $personal-skill-fusion 查找本地旧版、对比资源和同题实测，再按本次授权择优处理。只要求查看或比较时保持只读。

## 五分钟上手

从仓库根目录运行。扫描其他项目时切到项目目录，用本仓库脚本的绝对路径。

~~~sh
python -B -X utf8 scripts/scan.py --plugins --groups
python -B -X utf8 scripts/scan.py --plugins --match "pdf|文档"
python -B -X utf8 scripts/scaffold.py demo-skill --path ../stage --description "根据用户表格生成校对清单"
python -B -X utf8 -m unittest discover -s tests -v
~~~

生成的 demo-skill 含 SKILL.md、agents/openai.yaml、scripts、references、assets 和 evals/cases.json。填写正文和测试后再验证。扫描会读取同名副本的文件内容来计算指纹，异名同功能还需要按实际任务核对。候选脚本需单独审查和运行。

| 需要做的事 | 工具或说明 |
| --- | --- |
| 查项目、用户目录、插件缓存和别名 | [scan.py](scripts/scan.py) |
| 比对正文、脚本、模板和二进制文件 | [compare.py](scripts/compare.py) |
| 生成新技能目录和评测样例 | [scaffold.py](scripts/scaffold.py) |
| 记录三个版本的文件指纹和同题证据 | [review.py](scripts/review.py) |
| 预演、切换自有同名版本、备份与恢复 | [switch.py](scripts/switch.py) |
| 查看操作命令和适用边界 | [实测与恢复说明](references/operations.md) |
| 查看重复与互补并存的例子 | [HyperFrames 案例](examples/hyperframes.md) |

## 验证和发布

本地运行测试覆盖了暂存、差异、版本变化、切换失败和恢复。仓库提供 Windows 和 Linux 的 GitHub Actions 工作流。实测证据由使用者填写，脚本只核查记录和目录一致性。报告、备份、用户素材和凭据都留在本机。

首次发布前核对来源许可、仓库可见性和工作流权限。详见 [发布说明](references/release.md)。
