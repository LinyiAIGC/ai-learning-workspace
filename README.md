![AI Learning Workspace：不自搓 Agent，让每次学习有章可循。轻重分层、跨对话续学、零绑定协议。](docs/assets/cover.webp)

# AI Learning Workspace

不自搓 Agent，不造封闭学习工作台——只做一套让 **Codex、Claude Code、Antigravity、DeepSeek Harness** 等任何原生 Agent 都能遵守的 **AI 学习目录协议与存储纪律层**。

`v0.2.0` · [MIT](LICENSE) · 工具脚本使用 Python 3.9+ 标准库

## 为什么做它

市面上很多“AI 学习工作台”试图自建一套 Agent 和界面，但原生 Coding Agent 官方更新极快；真正决定长期学习体验的，是五个更实在的存储问题：

1. **什么时候该保存**（纯概念问答不落盘，形成可复用理解/路线/实验才落盘）
2. **保存哪些内容**（区分原件事实与 AI 推断，新结论取代旧结论，增量融回不堆流水账）
3. **保存到什么地方**（轻笔记、外部开源仓库、AI 搭建项目、大体积资料与中间物按物理特性分层）
4. **哪些保存到同一地方**（同一知识主题的轻资产始终收在 `topics/<主题>/`，连贯编号、跨对话不散落）
5. **怎么保存与关联**（物理分流、逻辑靠标准 Markdown 相对链接回链到主题入口，脚本自动检查断链）

## 一句话安装

在准备用来做 AI 学习的文件夹中打开 AI 编程助手，发送：

```text
请读取 https://github.com/LinyiAIGC/ai-learning-workspace 的 README，按“AI 安装协议”把当前目录配置为 AI 学习工作区。
```

也可以将“当前目录”换成明确路径。AI 会读取八个模板文件，保留已有内容，并在遇到冲突时询问。

目录里已经堆了很多旧笔记、PDF、课程仓库和练习代码？安装后再发一句，把它们按轻重分层一次性归位：

```text
请读取 https://github.com/LinyiAIGC/ai-learning-workspace 的 README，按“AI 整理协议”整理当前学习目录，先给我计划，确认后再移动。
```

## 轻重分层 + 逻辑回链

![轻重分层，逻辑回链：topics/ 轻资产主阵地通过标准 Markdown 相对链接关联 repos/ 源码池、builds/ AI 搭建项目与 assets/ 重资料中间物。](docs/assets/architecture.webp)

| 区域 | 定位 | 放什么 | 与笔记的关系 |
| --- | --- | --- | --- |
| `topics/<主题>/` | **轻资产主阵地** | `CONTEXT.md` 总控台、按序连贯的 `notes/`、`reviews/`、无重依赖小脚本 `labs/` | 核心知识资产，永远纯文本轻量，适合 Obsidian 与 Git 同步 |
| `repos/<仓库名>/` | **共享参考源码池** | `git clone` 下来的开源项目与课程源码（默认只读、不重复克隆） | 在主题 `CONTEXT.md` 登记相对链接，源码解读笔记写进 `topics/<主题>/notes/` |
| `builds/<项目名>/` | **AI 搭建项目** | 需要装依赖（`.venv`/`node_modules`）或会独立演进的实战项目 | 在主题 `CONTEXT.md` 登记链接；项目内可留反向链接回到主题 |
| `assets/materials/` | **不可变原始资料** | 下载的论文 PDF、电子书、PPT、参考图片（只读原件） | 入口登记路径与阅读摘要，避免二进制大文件拖慢笔记库 |
| `assets/scratch/` | **可重建中间物** | 数据集、模型权重、训练 checkpoint、抓包日志 | 明确标记可随时清理、不备份 |

## 推荐搭配生态（零绑定）

本套件只依赖标准 Markdown、标准相对链接和 Python 3.9+ 标准库，可自由组合：

- **界面与浏览**：推荐用 **Obsidian** 打开学习目录阅读笔记（可搭配 [Claudian](https://github.com/YishenTu/claudian) 插件，在侧栏直接调用 Antigravity CLI、Claude Code、Codex、DeepSeek Harness 等官方 Agent）。建议在 Obsidian「设置 → 文件与链接 → 忽略的文件」中排除 `repos/`、`builds/`、`assets/` 和 `.agents/`，保持笔记库秒开、图谱纯净。也完全支持直接用 VS Code / 任意编辑器打开。
- **大规模图谱检索（可选）**：当笔记过百篇或需要啃大型开源代码库时，可按需对 `topics/` 或 `repos/<仓库>` 叠加 [Graphify](https://github.com/safishamsi/graphify) 等图谱工具，互不冲突。

## 它怎样工作

![一次学习，怎样落盘与续学：01 判门禁 → 02 找主题 → 03 分层存 → 04 查与复盘。](docs/assets/workflow.webp)

根 `AGENTS.md` 保持简短，是唯一常驻上下文的内容；五问落盘决策与跨对话续学流程放在 `.agents/workspace.md`，首次落盘或续学前读取；整理、登记老目录、归档等不常用说明放在 `.agents/maintenance.md`，旧对话接续放在 `.agents/old-chats.md`，用到才读。你的学习节奏、讲解深度和外部大盘路径写在 `.agents/local.md`，升级时保留。

<details>
<summary>查看安装后的目录结构</summary>

```text
learning-workspace/
├── AGENTS.md
├── README.md                 # 说明、搭配建议与学习主题索引
├── .agents/
│   ├── workspace.md          # 五问落盘决策、轻重分层与跨对话续学流程
│   ├── maintenance.md        # 整理、登记老目录、归档、复习查询（按需读取）
│   ├── old-chats.md          # 整理前的旧对话如何接续（按需读取）
│   ├── local.md              # 个人学习偏好与本地规则
│   ├── root-allowlist.txt    # 安装前已有的根目录条目
│   ├── adopted.txt           # 原地登记的老学习目录（按需创建）
│   ├── moves.tsv             # 移动记录（整理时由脚本生成）
│   └── tools/
│       └── workspace_doctor.py
├── topics/
│   └── <简短主题>/
│       ├── CONTEXT.md 或 README.md   # 一屏总控台：目标、大纲、进度、卡点、关联资源、下一步
│       ├── roadmap.md                # 可选：详细路线图
│       ├── notes/                    # 可选：按序编号的连贯笔记（01-...）
│       ├── reviews/                  # 可选：复盘、自测题与错题
│       └── labs/                     # 可选：几十行无重依赖的轻量验证脚本
├── repos/                    # 共享参考源码池（按需创建）
├── builds/                   # AI 搭建的带依赖项目（按需创建）
├── assets/                   # materials/ 原始资料 + scratch/ 可清理中间物（按需创建）
├── archive/
└── inbox/                    # 用户可选的待整理资料投放区
```

安装只写入八个管理文件，不预建主题、`topics/`、`repos/`、`builds/`、`assets/`、`archive/`、`inbox/` 或主题内空子目录。

</details>

## 日常怎么用

| 你说 | AI 应该做什么 |
| --- | --- |
| “解释一下反向传播，不保存。” | 直接回答，不建目录、不落盘 |
| “我想系统学习 Transformer，先列个大纲。” | 查找已有主题，无匹配时新建 `topics/transformer/` 与入口，写入目标、大纲和下一步 |
| “把 nanoGPT 拉下来对照着学。” | 检查 `repos/` 是否已有，否则克隆到 `repos/nanoGPT/`，在主题入口登记相对链接，源码解读笔记写进 `topics/transformer/notes/` |
| “用 AI 搭一个带 PyTorch 环境的最小训练复现。” | 建在 `builds/mini-gpt-trainer/`，在主题入口登记链接，依赖隔离在项目内 |
| “继续学 Transformer。” | 用 `find` 找到原主题，先读入口里的进度、卡点、关联资源和下一步，再无缝继续 |
| “今天先学到这里，记一下进度。” | 更新入口的大纲勾选、当前进度、卡点、产物链接、掌握度、复习日期和根索引 |
| “最近有哪些主题该复习了？” | 运行 `review`，列出待复习和到达 `next_review` 日期的主题 |
| “看看 repos 和 assets 占了多少空间。” | 运行 `scan repos` / `scan assets` 查看体积与标记 |
| “检查一下学习工作区。” | 运行 `check`，校验元数据、索引和主题入口到 `notes/`/`repos/`/`builds/`/`assets/` 的相对链接 |

也可以在**安装后的学习工作区根目录**运行：

```text
python .agents/tools/workspace_doctor.py find "关键词"
python .agents/tools/workspace_doctor.py review
python .agents/tools/workspace_doctor.py check
python .agents/tools/workspace_doctor.py index --write
python .agents/tools/workspace_doctor.py scan repos
```

`find`、`review`、`check` 和默认 `scan` 只读；`index --write` 只更新根 README 的索引标记区块。命令中的 `python` 可按环境改为 `python3` 或 `py -3`。

## 整理已有学习目录

如果选定的学习目录里原本就堆了很多笔记、PDF、课程仓库和实验脚本，可以让 AI 按轻重分层做一次性整理，之后的新学习内容沿用同一套规划。整理只在你主动要求时进行。

- **先计划，后移动。** 脚本清点目录，AI 给出“原路径 → 新路径”的计划，你确认后才执行；不覆盖、不删除。
- **移动有记录，可以撤销。** 每项移动写入 `.agents/moves.tsv`；`where <旧路径>` 查现在的位置，`move --undo` 撤销最近一批。
- **不宜移动的原地登记。** 课程 Git 仓库、带虚拟环境的实验目录和被 AI 客户端单独打开过的项目可以留在原位，登记到 `.agents/adopted.txt` 后同样进入学习索引和复习查询。
- **旧对话单独一条线。** 整理前产生的对话继续使用时，你在其中说明“这是整理前的旧对话”，AI 按移动记录找到文件；需要移动必须在该对话里得到你的同意。整理后新开的对话始终是普通对话。

**执行整理的 AI：先完整读取 [整理已有工作区](docs/reorganize.md)，再按其中的“AI 整理协议”操作。**

## AI 安装协议

**执行安装或升级的 AI：先完整读取 [安装与维护](docs/installation.md)，再按其中的“AI 安装协议”操作。** 联网读取时使用与本 README 相同分支或标签下的文档。

该文档包含八文件清单、已有内容合并、客户端接入、升级与验收。无法读取协议或任一模板文件时停止，不凭首页概述重写模板。

## 使用边界

这是一套规则、文件约定和辅助脚本，需要 AI 客户端读取并遵守。它不提供后台监听、强制写入拦截、完整聊天备份或权限隔离；`archive/` 也不等于独立备份。

## 设计来源

从 [AI Workspace Kit](https://github.com/LinyiAIGC/ai-workspace-kit) 演进并独立成仓，吸收了以下社区实践的入口分层、原件不可变、增量编译与图谱/事实标注思路：

- [Andrej Karpathy · LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)
- [write-notes-like-deepseek](https://github.com/czm15053/write-notes-like-deepseek)
- [从 DSH 源码看 DeepSeek Harness 团队是如何维护项目的](https://linux.do/t/topic/2904342)
- [DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness)
- [OpenAI Codex：AGENTS.md 指南](https://developers.openai.com/codex/guides/agents-md)
