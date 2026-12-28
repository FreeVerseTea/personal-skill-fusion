# 本地工具与恢复

Python 3.10+。命令相对此技能根目录，Windows 可加 -X utf8。下文占位符换成实际路径。暂存、测试和含本机路径的报告留在搜索范围以外。

## 只读比较

~~~sh
python -B scripts/scan.py --plugins --deep
python -B scripts/scan.py --match "pdf|文档"
python -B scripts/compare.py OLD NEW --diff
python -B scripts/review.py --plan OLD NEW
python -B scripts/callers.py OLD_NAME SKILLS_ROOT AGENTS.md
~~~

从工作项目用绝对脚本路径运行扫描。默认看项目 .agents/skills、CODEX_HOME/skills 和 ~/.agents/skills。--plugins 增加插件缓存。显式根目录替代默认目录。--groups 仅聚合同名。核对扫描错误、缺失路径、链接、锁文件和实际启用清单。忽略 .git、node_modules、.venv、__pycache__、.pytest_cache。复杂 YAML、大文件和二进制另查。

--plan 只向终端显示差异线索和待选字段。来源的 description 与 links 仅是资料。打开正文、工具和资源核实能力。包和远程来源先审查路径、授权、依赖、链接与执行行为。查看或等待用户决定时不生成融合版。

callers.py 在明确指定的目录或文件内，按完整技能名查找 UTF-8 文档、配置和脚本。只报告文件位置与行号，包含自引用。人工核对实际调用、薄别名和失效链接。动态拼接和外部宿主另查。

## 记录本次选择

先展示差异和取舍。只有用户选定主干并明确同意本组融合后，才将 --plan 的 JSON 保存在本地 PLAN 文件中。保留 sources，填写 differences（实际告知的差异、支线和影响）、baseline（old 或 new，对应用户选定的来源）、consent（这次明确授权的原意）。不替用户填同意。old 是已安装目录，new 是另一份来源，二者和主干选择相互独立。脚本检查记录完整性和来源指纹，无法证明是谁确认的。每次新合并重新问，禁止复用上次记录。

~~~sh
python -B scripts/review.py OLD NEW FUSED --approval PLAN --out REPORT
python -B scripts/review.py --validate FUSED
python -B scripts/review.py --check REPORT
~~~

FUSED 是独立定稿目录，末级名称与切换目标相同。按 [同题验收](evaluation.md) 填 cases 的 input、expect、results 下 old、new、fused 的 status 和 evidence。可用 pass、fail、blocked。正确跳过填 pass。decision 用 keep、separate、merge 或 replace，reason 写取舍。只做保留、分开或整版替换的评估时可省略 --approval。混入任何另一方能力按合并处理。普通整版替换要与来源内容相同。旧报告请重新评测后再融合。脚本不判断实际能力或授权真伪。

## 切换和恢复

~~~sh
python -B scripts/switch.py --report REPORT
python -B scripts/switch.py --report REPORT --apply
python -B scripts/switch.py --restore BACKUP
python -B scripts/switch.py --restore BACKUP --apply
~~~

默认预演，明确授权范围内才应用。脚本只处理 CODEX_HOME（默认 ~/.codex）下 skills 内已安装的同名个人目录。选择另一方为主干时保留原安装名或单独安排迁移。旧名转交与外部引用由执行者按本次范围单独验收和备份，脚本仅切换单个目录。

技能目录和配置先核对真实路径、权限、链接和使用者。插件缓存由宿主管理。切换时暂停编辑。备份在 skill-backups，完整目录见输出。目录被占用时校验完整副本再逐文件切换，入口最后写入。异常会尝试恢复，恢复操作也保留当前版本。意外断电或出现版本漂移时人工复核。恢复后核对新旧调用。宿主支持时刷新技能列表，核实启用路径和代表样例。
