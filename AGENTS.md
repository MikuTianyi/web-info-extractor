# 开发约定

用 Python 实现单页信息提取工具。输入一个 HTTP(S) URL，输出标题、按首次出现顺序去重的绝对链接及数量。

- 用 uv 管理环境、依赖和锁文件。用 requests 获取页面，设置超时，用 Beautiful Soup 解析 HTML。
- 包代码放在 src/web_info_extractor/，测试放在 tests/。将网络访问与纯解析函数分开，命令行只负责收集输入和显示结果。
- 使用类型标注和有意义的名称。显式处理空标题、无链接及网络异常。
- Agent 每次只处理当前阶段，先检查差异再提交。测试使用模拟响应，避免依赖外部网站。禁止提交凭据、虚拟环境或本地缓存。

## 测试与提交

- src/web_info_extractor/__init__.py 包含 PageInfo、parse_html、WebInfoExtractor 和命令行入口 main。tests/test_extractor.py 覆盖解析、重定向、超时和 HTTP 错误。
- 在项目根目录执行 uv sync --locked，安装依赖后执行 uv run pre-commit install。
- 执行 uv run pytest -q --cov=web_info_extractor --cov-branch --cov-report=term-missing。业务代码语句覆盖率必须为 100%，分支覆盖率至少 50%。给未覆盖分支标明位置和原因。
- 执行 uv run ruff check . 和 uv run ruff format --check .。行宽 88，启用 E4、E7、E9、F。
- 提交前运行 uv run pre-commit run --all-files，确认两个 Ruff 检查都通过。保留 Git 钩子，不跳过检查。
