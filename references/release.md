# 发布自己的 Skill

1. 使用与 name 一致的目录。仅提交入口、必要资源、说明、脱敏案例、测试与持续集成配置。检查第三方授权和署名要求，明确项目许可。公开分发前清除个人路径、令牌、真实报告和业务文件。
2. 在仓库根目录执行以下检查。若从 GitHub 下载源码压缩包，先将解压目录改回 personal-skill-fusion。

~~~sh
python -B -X utf8 scripts/review.py --validate .
python -B -X utf8 -m unittest discover -s tests -v
git status --short
git diff --check HEAD
git ls-files
~~~

3. 在 GitHub 创建同名空仓库。确认可见范围、远程地址和提交身份。仅在确定要上传时执行下面两条命令，将 YOUR_REPOSITORY_URL 换为仓库地址。已有 origin 时先核对地址。

~~~sh
git remote add origin YOUR_REPOSITORY_URL
git push -u origin main
~~~

4. 查看 Actions 的系统与 Python 矩阵。发布版本时从核对过的提交导出压缩包，用解压副本再次测试。

~~~sh
git archive --format=zip --prefix=personal-skill-fusion/ --output=../personal-skill-fusion.zip HEAD
~~~

如需公开允许他人复制、修改与分发，请由作者决定许可条款。

发布前再从空目录解压并复跑测试。明确由人批准合并、Agent 判断能力、脚本核对报告的各自边界。仓库地址确定后把实际地址加入 README 的使用示例，供其他 AI 查阅。外部来源的脚本、文档和许可单独复核，公开包不附带私人合并记录与第三方原件。
