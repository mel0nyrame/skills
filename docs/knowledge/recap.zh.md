# Recap 怎样把会话变成以后能读懂和查到的知识

[English](recap.md) | 简体中文 · [全部指南](../README.zh.md)

`recap` 会把指定会话整理成专题文档，保留解释、理由、操作过程和来源。它还可以查询已有专题，或维护指定知识。适合保存那些以后还需要重新理解的内容，例如排障过程、工程决策理由和可重复执行的方法。

一次长会话可能讨论了两个独立问题，后来又纠正了其中一条结论。整理后，读者应能分别理解这两个主题，知道哪条结论被修正，以及哪些来源支持当前说法。只保存一个聊天日期或几句结论，达不到这项工作的目标。

下面的文件说明来自[执行指令](../../skills/knowledge/recap/SKILL.md)、[文档格式](../../skills/knowledge/recap/references/formats.md)和[辅助脚本](../../skills/knowledge/recap/scripts/knowledge.py)。本页介绍现有流程，不会替你初始化知识库。

## 先决定知识保存到哪里

知识库位置按显式指定的根目录、`RECAP_KNOWLEDGE_ROOT` 环境变量、`~/.agents/knowledge` 默认目录的顺序决定。它是独立的知识目录，不应因为你正在修改某个项目，就默认把资料写进该项目。

本地脚本需要 Python 3 和 Git。[GitHub 同步](#同步到私有-github-仓库)还需要已登录的 `gh`。全文检索通常使用 Python 自带 SQLite 的 FTS5 功能；不可用时，可以明确采用文本检索降级。助手访问知识库前先读取该目录自己的 `AGENTS.md`。

**初始化会建立 Git 仓库并创建首次提交。** 后续候选检查和正式发布也可能创建提交。如果你要求全程不创建 Git 提交，就先要求输出未提交草稿，避免启动这些流程。

## 怎样提出一次保存请求

下面是请求示例。把目录换成你决定使用的位置。

```text
$skills:recap
把这段会话里的排障方法和决策理由整理成专题知识。
知识库使用 /path/to/my-knowledge，先核对该目录及其已有规则。
保留问题背景、判断依据、失败尝试、适用条件和来源位置。
先给出准备新增或更新的主题及实际写入位置，等我确认后再运行会创建 Git 提交的步骤。
不要修改当前项目的 Git 状态。
```

示例使用本项目的 Codex 插件。单独安装时用 `$recap`，Claude Code 中用 `/skills:recap`。它只由用户显式调用，普通对话不会自动触发保存。

## 保存过程中会发生什么

OpenCode 回执用 `range_rows` 表示 `after < seq <= cutoff` 内的行数，用 `session_rows` 表示整个会话的行数，用 `excluded_rows` 表示两者之差。互斥的 `row_counts` 分类用于核对范围行数。旧字段 `persisted_rows` 仍表示整个会话的行数。

助手先确认选中的会话、分支和读取范围，查找已有相关主题。已有主题能够容纳新发现时，就在原有解释上更新，避免为每次聊天生成一份近似副本。会话中的推测、已执行测试和用户纠正应当分开处理。

随后准备专题正文和必要来源记录。来源要说明实际读过的范围，未读附件或缺失历史也要保留。来源链接可以帮助追溯，但原始会话以后被删除时，只能独立核查已经保留下来的必要摘录，不能保证完整重放聊天。

保存流程分为六个阶段。先确认来源覆盖，再整理主题、选择写作指导、准备候选、集成并审查，最后发布和验证。每个阶段都给出完成条件。普通辅助命令顺序见[命令清单](../../skills/knowledge/recap/references/checklist.md)。

助手按当前步骤选择参考章节，例如来源恢复、增量连续性、专题字段、来源字段、批准或恢复。短来源仍使用相同的覆盖检查和发布检查。助手先通过专题摘要选择相关内容，再读取专题全文。

本地提取后，`sessions.py show CHUNK` 会把一个分块显示为文本，保留原始定位和片段偏移。长行只在显示时换行，JSONL 文件保持原样。助手读取 receipt，并为每个分块选择一种文本视图。出现截断或纠正时，仍可定点补读。工具对整体输出的限制仍需要分段处理。见[分块读取规则](../../skills/knowledge/recap/references/sessions.md#read-extracted-chunks)。

正式保存走候选工作区和检查流程。并发修改同一篇内容时，还需要独立审查。发布时使用已经检查并批准的同一候选哈希。是否需要用户明确批准，仍按当前任务授权和现有审批规则判断。清理前，需要重新打开正文，并检查重要检索。报告增量进度时，对应游标必须与其代表的知识一同发布。`cleanup` 只删除匹配的已发布工作区和分支。显式使用 `cleanup OP --temp` 还会删除 `.state/tmp/OP/`，但会拒绝符号链接、非目录目标和保留的 `preserved/` 材料。普通清理完成后仍可重试此命令。如果宿主策略阻止删除，应报告保留位置，不得绕过限制。移动或重命名数据不能证明删除成功。失败或待审查的工作应保留。

## 同步到私有 GitHub 仓库

本地保存并验证后，recap 自动尝试推送知识库的正式分支及其完整 Git 历史。如果没有远端，脚本用已登录的 `gh` 创建名为 `recap-knowledge` 的私有仓库。如果已有远端，脚本只向唯一且可验证为私有的 GitHub 目标推送。临时分支和未提交材料不会上传。

历史可能包含当前文件中已经删除的材料。要跳过传输，请在保存请求中说明「只存本地」。同步失败不影响本地保存。要指定不同的仓库名称或单独重试，请参阅[同步命令](../../skills/knowledge/recap/references/operations.md#private-github-sync)。

## 创建个人机器人「拾知」

将[机器人创建提示词](recap-bot.zh.md)和完整的 recap skill 一起提供给宿主。机器人在给出实质性回答后询问是否保存，只在用户明确同意后调用 recap。

## 具体会生成什么

下面展示经过初始化、保存和检索后可能出现的目录。文件名为示意，实际主题名应描述读者的问题，通常采用用户语言。

```text
my-knowledge/
├── AGENTS.md
├── index.md
├── CHANGELOG.md
├── topics/
│   └── 一个具体专题.md
├── sources/
│   └── host-session-id.md
├── drafts/
├── .git/
├── .state/
│   ├── library.json
│   ├── index.sqlite
│   ├── cursors/
│   └── published/
└── .worktree/
```

| 位置 | 内容和出现条件 |
| --- | --- |
| `topics/**/*.md` | 正式专题正文，包含解释、示例、适用范围和来源链接 |
| `sources/<host>-<session-id>.md` | 会话来源、读取范围、缺口和支持结论的必要摘录 |
| `index.md` | 自动生成专题清单；导读通过已批准的候选维护；清单后的正文保留原样 |
| `CHANGELOG.md` | 本次知识新增或修正了什么、为什么改 |
| `drafts/` | 尚未正式发布的材料，例如来源覆盖仍有缺口的草稿 |
| `.state/library.json` | 知识库格式和分支等机器状态 |
| `.state/index.sqlite` | FTS5 检索时生成或更新的缓存，不是正式知识正文 |
| `.state/cursors/` | 需要追踪增量会话范围时保存的检查点，必须与代表的知识同步 |
| `.state/published/` | 发布操作记录 |
| `.worktree/` | 候选工作区，成功清理后不必持续保留本次操作目录 |

初始化还会建立 `.gitignore` 和内部目录，例如 `.history/`。这些辅助位置不需要人工填满。机器状态、候选目录和检索缓存，也不能替代 `topics/` 里的可读正文。

## 一篇专题打开以后应当是什么样

如果整理的是本集合的打包讨论，正文可以从下面这个片段开始。它是教学示例，不是已经写入知识库的文件。正式文档的元数据由实际保存流程生成。

```markdown
# 外部 Skill 的子模块检出规则

本文说明本集合为什么默认不检出外部上游仓库。
适用范围是当前十个内置 Skill 共用分类目录的打包结构。

## 约定及原因
外部引用使用 Git 子模块，并在 .gitmodules 中设置 update = none。
上游完整仓库包含其他 Skill，检出后可能改变递归扫描结果。

## 怎样核对
确认外部引用仍是 gitlink，正常初始化会跳过内容检出。
再检查安装器发现的内置 Skill 是否仍为十个。

## 来源
见[会话记录](../sources/host-session-id.md)，保留实际消息范围和必要摘录。
```

这样的正文要让下一位读者理解原因，也知道什么时候需要重新检查。只有“子模块不用初始化”一句话，会丢掉适用条件和验证方式。

## 保存完以后怎样使用

以后可以要求查询一个具体问题。默认检索范围是正式专题，草稿和原始来源不会混进普通结果。

```text
$skills:recap
查询知识库里关于导出权限检查的专题。
解释它为什么需要放在统一服务入口，并给出对应文件和来源。
这次不新增或修改正式知识。
```

查询可能更新检索缓存和锁文件，因此“只查询”不等于磁盘上绝对零写入。如果你需要严格的只读访问，应先说明这一限制，让助手核对访问方式。

检索分别处理标题、别名、摘要和正文。日期、状态和来源路径等元数据不会产生匹配。已定义的参考式链接键名也不参与检索，显示给读者的标签仍可检索。查询 `session.prompt`、`foo_bar`、`std::vector` 时保留完整标识符；也可以单独查询其组成部分。查询 `session.prompt` 时，只提到 `session.stop` 和 `client.prompt` 的页面不会命中。

结果包含正文片段和原文件行号。片段根据归一化后的词元匹配定位，也支持跨标点或跨行的短语。词元是索引处理文字的基本单位。只命中别名时，片段可能显示正文开头，因此仍需阅读专题后再下结论。检索仍依赖字面用词，应提取短关键词，并尝试其他说法。例如，可以要求“查找 `session.prompt`，解释它的完成行为”，或“搜索 `并发 写入`，解释为什么需要锁”。匹配规则和缓存说明见[检索约定](../../skills/knowledge/recap/references/search.md)。已有检索缓存会自动重建，不会修改正式专题或其 Git 历史。

要先确认工具和目录能力，可以在本集合根目录运行下面的检查。替换 `/path/to/my-knowledge`，这个命令本身不创建知识库。

```sh
python3 -B skills/knowledge/recap/scripts/knowledge.py --root /path/to/my-knowledge doctor
```

报告包含 `portability.ok`，并按行指出错误。这个静态检查仅覆盖 `workflow.py` 中显式使用 UTF-8 的 `read_text()` 调用和解析后的 Git 根路径比较，不检查其他文件或 `bytes.decode()` 调用。发现这些错误时退出码为 2，不初始化或写入知识库；静态检查通过不代表完整健康检查通过。Windows 路径按解析后的路径对象比较，知识文本始终按 UTF-8 读取，不依赖系统默认编码。

已有内容的目录不能直接当作空库初始化，需要先检查迁移方案。相关步骤见[发布、迁移和恢复](../../skills/knowledge/recap/references/operations.md)。

## 怎样维护导读和查找待处理操作

```text
$skills:recap
列出保留的操作，找出候选工作区缺失的记录。
更新 index.md 的导读，让它覆盖当前专题。
先准备候选并展示差异，再记录我的批准。
保留未发布候选和无关本地文件。
```

`knowledge.py status --all` 列出操作记录、工作区和分支是否存在、是否有发布记录，以及需要恢复的中断事务。旧的 `ready` 操作不能自动视为已放弃。自动清理仍只适用于已成功发布且内容匹配的候选。

查找保留工作时，先用 `status --all --summary`。它省略哈希和工作区路径，保留所有操作、逐项错误、审查和冲突状态，以及中断事务。用 `status OP` 和 `diff OP` 查看选中操作的详情。新捕获从 `begin OP` 开始，无需列出全部历史操作。摘要减少输出量，仍执行相同的清单检查。

某条操作记录损坏时，汇总仍保留其他操作和恢复信息。损坏条目包含错误，汇总标记 `complete: false`。即使命令成功退出，也要检查这个字段。知识库元数据或恢复事务记录损坏时，命令仍会报错。`worktree_exists` 只表示目录存在，不代表 Git 身份有效或候选可以发布。

导读维护只修改生成清单之前的介绍文字。它采用与专题相同的候选、集成和发布流程，并要求用户批准当前候选哈希。两次操作同时修改导读时，需要独立审查。仅生成清单更新不会触发这项要求。维护导读不需要直接修改正式文件。[导读维护决策](../agents/adr/0005--recap-guide-maintenance.md)说明了这项边界的原因。

新空库按[首次捕获准备](../../skills/knowledge/recap/references/checklist.md#first-capture)初始化。确认来源覆盖、形成专题并选定写作指导后，首次与后续捕获使用同一份[发布命令表](../../skills/knowledge/recap/references/checklist.md#publication-commands)。输入示例把专题、来源和检查点放在同一变更包中。本地正文链接必须是留在库根内的相对路径，不能使用本机绝对路径；对应分支见[正文链接](../../skills/knowledge/recap/references/formats.md#body-links)和[捕获检查点](../../skills/knowledge/recap/references/formats.md#capture-cursor)。检查失败可能使候选文件变脏，而正式库尚未改变；应保留并调查该候选，而不是重置正式库。

普通发布可先读[命令清单](../../skills/knowledge/recap/references/checklist.md)。`knowledge.py packet OP --from-dir DIR` 从操作基准版本计算哈希，把明确列出的专题、来源和回执转换为变更包。作者仍需填写修改理由、证据和真实覆盖范围。`reason` 必须是非空单行字符串。`evidence` 必须是非空数组，其中每项都是互不重复的非空单行字符串；只有一个定位时也必须使用数组。重定向保存的 JSON 必须采用 UTF-8，具体方法见[输出说明](../../skills/knowledge/recap/references/operations.md#utf-8-redirected-output)。生成命令不会执行 `inspect` 或发布候选。输入结构见[输入目录格式](../../skills/knowledge/recap/references/formats.md#packet-input-directory)。

如果作者在 `inspect` 后发现缺陷，可以对没有批准记录或审查历史的普通 `ready` 候选使用 `revise OP FILE`。它在同一操作内替换选中的已声明路径，并返回最新候选哈希；旧哈希和原始变更包不能发布该候选。返回结果中的 `packet_json` 可以按精确的 UTF-8 字节保存，用于核验 `packet_sha256`，或通过 `inspect`/`apply` 重放修订后的变更包。游标关系无效时会在写盘前拒绝，修正输入后仍可重试。保留变更仍要求用户批准精确候选，并不自动要求独立审查。冲突和审查退回仍使用 `resolve`，原有审查规则保持不变。具体见[候选修订](../../skills/knowledge/recap/references/operations.md#revise-an-unapproved-candidate)。如果没有允许的修正路径，应保留候选而不发布已知缺陷。

生成变更包要求正式库和候选没有未提交修改。候选必须存在、处于编辑状态，并具有匹配的仓库和分支身份。命令在读取声明的文档前报告这些问题，保留外部文件。正式库可以推进到更新的干净版本，哈希仍取自操作基准。单项输入检查不能替代 `inspect` 对整个候选的链接和来源关系验证。

OpenCode 提取必须使用精确的 `session_v2.id`，不能使用工作区目录名。如果需要核对分支或截止位置，请在提取前运行 `sessions.py inspect --host opencode --session-id ID`。该命令报告可用的元数据，并在能验证时建议根会话的截止位置。它不会切换会话，也不证明覆盖完整。截止位置采用 OpenCode 的 `session_message.seq`，不能直接使用 OpenChamber 缓存序号或界面轮次。需要通过共享消息 ID 或明确的元数据映射坐标。具体边界见[宿主说明](../../skills/knowledge/recap/references/sessions.md#host-notes)。OpenCode 的消息序号表示事件位置，可以从大于 1 的数字开始，也可以跳号。提取器保留原始位置，单独记录数字间隙。完整提取只说明已读取受支持格式的持久化快照，不能证明宿主从未删除或漏存历史。分支、附件、格式或增量前缀确有问题时，仍不能获得完整回执。

提取默认排除工具输出。`--include-tools` 只读取受支持的返回内容，不读取工具输入或外部产物。因此，渲染的 HTML 可能需要另行授权读取。提取内容很少或回执标记为 `complete`，都不能证明工具相关结论已有证据。见[辅助提取](../../skills/knowledge/recap/references/sessions.md#helper-extraction)。

在审查前，生成变更包和渲染游标候选会把 `source.locator` 替换为 `redacted:local-source`，并移除 `incremental.prior_receipt`。原始回执和输入文件保持不变。其他元数据和覆盖检查也保持不变。旧游标与规范化后的游标都可用于验证增量连续性。这项处理只针对两个路径字段，不清除任意秘密或历史 Git 提交。其他元数据和摘录仍需单独检查。具体限制见[游标约定](../../skills/knowledge/recap/references/formats.md#capture-cursor)。

对于外部研究目录，`research_index.py /path/to/research` 只向标准输出打印 Markdown 目录。它不写入索引，也不修改知识库。入库状态保持未标记，直到另行核对。正文开头摘录只用于导航。保存目录和添加外部配置指针，需要对应写入授权。覆盖已有批注的索引前，先读[研究资料目录](../../skills/knowledge/recap/references/operations.md#research-inventory)。

## 怎样判断这次知识值得保留

单独打开一篇 `topics/` 文档，读者应能知道它解释哪个问题、在什么条件下适用，以及结论从哪里来。再用另一种说法检索同一问题，检查是否能找到它。

看见发布提交、索引条目或“保存成功”还不够。正文如果只剩几句摘要，理由和操作条件没有留下，就仍然需要重写。默认库位于本机，也不等于已经有异地备份。
