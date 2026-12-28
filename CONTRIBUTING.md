# 参与贡献 · Contributing

感谢你帮忙改进 Personal Skill Fusion。最有价值的反馈是说明同一个请求下，哪些能力被误合并、误触发或丢失。

## 提交问题 / Report a problem

给出宿主、系统、Python 版本和可复现的最小样例。分别写明预期和实际结果。涉及合并时，注明选定的主干、专项应该在哪种情形启用，以及是否发生意外写入。

Use synthetic skills and the smallest input that reproduces the problem. Include the host, OS, Python version, requested outcome and actual result. Describe which behavior you wanted to preserve and which side effects you observed.

请用虚构路径与数据。不要粘贴令牌、账号、私人日志、原始审批记录或无权分发的技能内容。发现敏感信息时请先私下联系维护者。
Keep credentials, private reports, unlicensed inputs and personal paths out of public issues.

## 开发与验收 / Local checks

在名为 personal-skill-fusion 的仓库根目录运行。Python 3.10+，标准库即可。

~~~sh
python -B -X utf8 scripts/review.py --validate .
python -B -X utf8 -m unittest discover -s tests -v
git diff --check
~~~

入口优先写清交付目标和授权边界。专项细节放到按需读取的参考文件。修改行为时，尽量提供一个能复现问题的隔离测试。涉及写盘时检查预演、失败处理和回滚。新增的命令示例应在干净副本里试跑。

Keep instructions focused on outcomes and user decisions. Add an isolated test for behavior changes. For operations that write files, cover preview, failures and recovery. Describe what you verified and any limits in your pull request.

提交前确认有权按本项目 [MIT 许可](LICENSE) 提供贡献。涉及外部材料时，标明来源、许可和需要保留的声明。
Submit only material you may contribute under this project's [MIT license](LICENSE). Identify any third-party sources and required notices.
