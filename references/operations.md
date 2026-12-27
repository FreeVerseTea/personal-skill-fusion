# 从比对到恢复

Python 3.10+。工作区和报告放在宿主搜索范围外。以下命令从本仓库根目录运行，OLD、NEW、FUSED 和 REPORT 均换成实际路径。生成的报告包含本机路径，留在本机。

~~~sh
python -B scripts/scan.py --plugins --deep
python -B scripts/compare.py OLD NEW --diff
python -B scripts/review.py OLD NEW FUSED --out REPORT
~~~

OLD 为已安装目录，NEW 为审查过的来源，FUSED 为独立暂存目录，末级名称与目标相同。先定稿再生成报告。如有改动，换新报告重测。逐条填写 cases 的 input、expect、results 下 old、new、fused 的 status 和 evidence。状态可填 pass、fail、blocked。跳过任务正确避开时填 pass，注明实际接手者和副作用。decision 填 keep 保留、separate 分开、merge 融合或 replace 直接采用，reason 说明依据。禁止为通过检查虚构结果。任一 blocked 或融合版有失败即暂停切换。replace 要求新版与暂存版文件一致。

~~~sh
python -B scripts/review.py --check REPORT
python -B scripts/review.py --validate FUSED
python -B scripts/switch.py --report REPORT
python -B scripts/switch.py --report REPORT --apply
python -B scripts/switch.py --restore BACKUP
python -B scripts/switch.py --restore BACKUP --apply
~~~

仅支持 CODEX_HOME（默认 ~/.codex）的 skills 下既有同名个人目录。备份在同级 skill-backups，使用输出的完整备份目录。执行时暂停并发编辑。先在备份位置校验副本，再移动旧目录、切入新目录，异常时尝试恢复。恢复也保留当时版本。意外断电时先检查备份目录和目标状态。目录漂移、软链接、目录联接、硬链接、忽略项或跨卷移动遇阻时人工检查。脚本校验普通文件内容，无法证明报告真实、授权、权限继承或运行效果。

扫描和比较忽略 .git、node_modules、.venv、__pycache__、.pytest_cache。元数据只解析常见顶层字符串和缩进块。复杂 YAML 需用宿主复核。显式扫描目录报错时返回非零，默认目录缺失也应查看标准错误。脚本不下载、不执行候选内容。新增安装、插件、跨名和共享目录需按宿主机制单独处理。

Windows 宿主占用目录、重命名被拒时，先复制并核对完整备份，再逐文件切换，入口最后写入。此期间请暂停使用该技能。文件模式恢复后可能留有空子目录。
