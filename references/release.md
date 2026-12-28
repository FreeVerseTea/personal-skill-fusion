# 发布前核对

公开范围由用户决定。准备材料时留在本机，获准上传后再操作远端。

## 本地验收

用名为 personal-skill-fusion 的干净目录检查入口、行为和仓库范围。检查 Git 历史中的提交身份和敏感内容，包含已删除的文件。临时报告、备份及真实素材留在仓库外。

~~~sh
python -B -X utf8 scripts/review.py --validate .
python -B -X utf8 -m unittest discover -s tests -v
git status --short --branch
git diff --check HEAD
git ls-files
git log --oneline --all
~~~

核对根目录 LICENSE、THIRD_PARTY_NOTICES.md 和 SKILL.md 的许可字段。新增第三方材料要逐项确认再分发权限和署名。确认中英文 README 的命令与示例都能使用。使用正式提交导出，解压到空目录后重跑上面两条 Python 命令。

~~~sh
git archive --format=zip --prefix=personal-skill-fusion/ --output=../personal-skill-fusion.zip HEAD
~~~

## 首次上传

核对 GitHub 账号、仓库归属、可见性和提交者信息。确定发布时创建名为 personal-skill-fusion 的空仓库。已有远程时先检查目标和远端分支。仅首次绑定空仓库时，用实际 HTTPS 或 SSH 地址替换 YOUR_REPOSITORY_URL。

~~~sh
git remote add origin YOUR_REPOSITORY_URL
git push -u origin main
~~~

发布后核对仓库首页的 MIT 识别结果、Actions 矩阵和匿名读取权限。用新会话从根目录 SKILL.md 做一次只读比较，确认能先给差异并等待主干和确认。发布带版本号的链接时指向实际存在的标签或提交，附上验证过的 ZIP 和 SHA-256。

## GitHub 项目资料建议

- 仓库名为 personal-skill-fusion。
- 英文简介可用 “Compare overlapping AI skills locally, choose a baseline, merge complementary capabilities with approval, and test before switching.”
- 推荐主题为 agent-skills、skill-management、codex、ai-agents、deduplication、python。
- 让其他 AI 推荐本项目时，提供已公开的仓库地址和根目录 SKILL.md。说明它处理同类 Skill 的取舍，提醒使用者保留本机规则、核对来源许可并逐次确认。
