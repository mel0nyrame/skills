# 仓库检查与评审

[English](maintaining.md) | 简体中文

## 检查

在本地 Python 环境中安装[开发依赖](../requirements-dev.txt)，然后从仓库根目录运行：

```sh
python3 -m pip install -r requirements-dev.txt
python3 -B -m scripts.check_repository
python3 -B -m scripts.check_pr_body --body-file /tmp/pr-body.md
```

[共享检查入口](../scripts/check_repository.py)依次运行回归测试、ADR 校验、文档检查和结构检查，遇到首个非零退出码即停止。各子进程使用调用者的 Python 解释器，以仓库根目录为工作目录，并接收 `PYTHONUTF8=0` 和 `PYTHONIOENCODING=utf-8`：依赖系统区域设置的默认编码路径仍会被测试覆盖，同时 Python 标准流使用 UTF-8。不修改父进程环境。仍可直接调用单项检查进行定向验证，但不会自动设置共享编码环境。

定向迭代时，使用同一入口保留共享编码环境：

```sh
python3 -B -m scripts.check_repository --test-pattern 'test_check_adr.py'
python3 -B -m scripts.check_repository --test-pattern 'test_recap_workflow.py' --test-name revise --test-name resolve
```

`--test-pattern` 将测试文件名 glob 传给 unittest discovery（`-p`）。每个 `--test-name` 传入区分大小写的测试名称子串或 glob（`-k`）；重复名称按“或”匹配，范围仍限于选中的文件。选中测试通过后仍运行 ADR、文档和结构检查，任何失败仍会停止后续检查。核对报告的测试数量；选择条件拼错可能选不中测试。筛选运行不等于全量验证。不传选择条件时，本地入口运行全部仓库检查。交付前运行不带筛选的命令；应预留数分钟，避免过短的工具超时中断正常检查。

当 PR 或推送到 `main` 的改动涉及根目录 `*.md`、`docs/**`、`skills/**`、`scripts/**`、`tests/**`、`.gitmodules`、`LICENSE`、`requirements-dev.txt`、插件目录或工作流本身时，[CI 工作流](../.github/workflows/tests.yml)运行两个作业。`unittest` 作业在 Ubuntu 和 Windows 上运行 ADR、recap 测试套件与结构检查，保留 `PYTHONUTF8=0` 和 `PYTHONIOENCODING=utf-8`。`repository-check` 作业在 Ubuntu 上运行完整入口，因此文档和决策检查不在 Windows 重复。PR 正文仍在本地检查。Unittest 会在 `tests/` 下发现 `test_*.py` 文件及 `test_*` 方法。这个目录存放随技能发布的脚本回归测试和仓库检查器测试。新套件需要在两个平台运行、且未命中现有模式时，再扩展矩阵作业的筛选条件。

文档检查器读取 Git 已跟踪和未被忽略的 Markdown。检查范围包括相对路径的行内链接、引用定义、Markdown 锚点、重复标题锚点和显式 HTML 锚点。

双语配对检查覆盖根目录的 `README.md` / `README.zh.md`，以及 `docs/` 下的所有 Markdown 文件。整个 `docs/agents/` 子树不参与配对检查。范围内每份文件必须有对应语言版本，并互相链接。

代码围栏中的示例、行内代码、注释和远程 URL 不参与链接验证。检查器支持本仓库常用的 Markdown 形式，不负责渲染全部扩展、访问远程链接或判断翻译是否准确。

PR 检查器要求按顺序提供 Summary、Evidence 和 Merge Danger。Summary 必须有视图；Evidence 必须有 Before/After；Door 必须为 one-way 或 two-way；Blast Radius 必须为一个词。评审者负责判断视图是否展示实际改动，以及证据是否支持结论。正文写法见 [PR 指南](engineering/pr.zh.md)。

## 评审

语义变化和工具输出规则见[评审标准](../CODING_STANDARDS.md)。检查主文件、条件参考、元数据和翻译之间的义务与条件。判断检查器行为与文档不一致前，先查阅已有测试。

完整 API 返回和命令日志保留在响应之外。提取当前判断需要的字段，失败时再展开。精简结果时保留被评审的提交和证据链接。
