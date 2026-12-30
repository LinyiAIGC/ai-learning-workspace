# AI 学习工作区

这里按“轻重分层、主题聚合”的方式管理 AI 辅助学习产生的笔记、路线图、外部源码仓库、AI 搭建项目与原始资料。换一个新聊天窗口或换一个 AI 客户端，也能通过主题入口接上上次的学习进度、卡点和下一步。

本模板对应 AI Learning Workspace `v0.1.0`。

AI 执行入口：[AGENTS.md](AGENTS.md)。落盘纪律与续学流程：[学习工作区操作约定](.agents/workspace.md)。整理与维护：[维护约定](.agents/maintenance.md)。整理前的旧对话：[旧对话接续](.agents/old-chats.md)。个人学习偏好：[本地规则](.agents/local.md)。

## 目录用途（轻重分层）

| 位置 | 定位 | 内容与特点 |
| --- | --- | --- |
| `AGENTS.md` | 规则入口 | 读取顺序、五问存储门禁和少量硬规则 |
| `.agents/workspace.md` | 日常流程 | 落盘决策、轻重分层、跨对话续学、原件与推断区分，首次落盘前读取 |
| `.agents/maintenance.md` | 维护流程 | 整理老资料、登记已有目录、归档、复习查询与记录决定，用到才读 |
| `.agents/old-chats.md` | 旧对话 | 整理之前产生的对话如何找回文件并继续，用户说明后才读 |
| `.agents/local.md` | 本地偏好 | 当前学习工作区的个人规则（时区、外部大盘路径、笔记深度等），升级不覆盖 |
| `.agents/root-allowlist.txt` | 白名单 | 安装前已有的根目录内容清单 |
| `.agents/adopted.txt` | 原地登记 | 保持原位并登记为学习主题的老目录，按需创建 |
| `.agents/moves.tsv` | 移动记录 | 由脚本 `move` 命令维护，供 `where` 查询 |
| `.agents/tools/workspace_doctor.py` | 检查脚本 | 检查断链与元数据、生成索引、查找主题、查询待复习、清点目录与按计划移动 |
| `topics/` | **轻资产主阵地** | 学习主题目录；只放纯文本入口、路线图、连贯笔记、复盘和无重依赖小脚本（适合 Obsidian 与 Git 同步） |
| `repos/` | **共享源码池** | `git clone` 的外部开源项目与课程仓库；跨主题共享、默认只读，避免嵌套 `.git` 与重复克隆 |
| `builds/` | **AI 搭建项目** | 用 AI 搭建的带依赖或可独立演进的实战项目；依赖环境隔离在项目内，不污染笔记 |
| `assets/` | **重资料与中间物** | `assets/materials/` 放不可变原件（PDF/电子书/PPT/图片）；`assets/scratch/` 放可随时清理的数据集、权重与临时中间物 |
| `archive/` | 归档区 | 用户明确要求归档的学习主题 |
| `inbox/` | 投放区 | 用户可选的待整理学习资料投放区，不预建 |

所有内容目录均按需创建，不预建空目录。物理上轻重分流，逻辑上在 `topics/<主题>/CONTEXT.md` 中用标准相对链接统一登记，由脚本检查断链。

## 阅读与搭配建议

- 底层坚持**标准 Markdown + 标准相对路径链接**，不绑定任何单一软件或 Agent（Codex、Claude Code、Antigravity、DeepSeek Harness 等均可直接使用）。
- 推荐用 **Obsidian** 打开本目录浏览笔记（可按需搭配 Claudian 等插件在侧栏调用原生 Agent）。为保持 Obsidian 秒开与搜索纯净，建议在 Obsidian「设置 → 文件与链接 → 忽略的文件」中排除 `repos/`、`builds/`、`assets/` 和 `.agents/`。
- 也可直接用 VS Code 或任意支持 Markdown 预览的编辑器打开，便于一边看笔记一边跳转 `repos/`、`builds/` 中的代码。

## 学习主题元数据

主题位于 `topics/<目录名>/` 或 `archive/<目录名>/`；不宜移动的老学习目录或课程仓库可以保持原位，登记到 `.agents/adopted.txt` 后也是主题。主题根目录有 `CONTEXT.md` 时以它为入口，否则使用 `README.md`；已有项目的 `README.md` 继续承担项目说明时，另建 `CONTEXT.md` 作为学习入口。

入口顶部使用以下简单 front matter：

```markdown
---
title: Transformer 原理与实现
aliases: [注意力机制, Attention 学习]
tags: [llm, deep-learning]
status: learning
mastery: familiar
next_review: 2027-01-05
updated: 2026-12-30
---
```

- `title`、`status`、`updated` 必需；`aliases`、`tags`、`mastery`、`next_review` 可省略。
- `status` 使用 `learning`（学习中）、`review`（待复习）、`todo`（待开始）、`paused`（暂停）、`mastered`（已掌握）、`archived`（已归档）。
- `mastery` 可选，使用 `novice`（初学）、`familiar`（熟悉）、`proficient`（熟练）、`mastered`（精通）。
- `next_review` 可选，使用 `YYYY-MM-DD`，记录下次建议复习日期。
- `topics/` 和原地登记的主题不能是 `archived`；`archive/` 中的主题必须是 `archived`。
- 有实质学习产出或状态变化时更新 `updated`，不因阅读或格式整理更新。

## 主题索引

索引由脚本从主题入口生成，只替换下面标记之间的内容：

<!-- ai-learning-workspace:topic-index:start -->
暂无主题
<!-- ai-learning-workspace:topic-index:end -->

索引表包含主题、入口、状态、掌握度、标签五列，按状态顺序、再按标题排序，不含更新日期。状态取值为“学习中”“待复习”“待开始”“暂停”“已掌握”“已归档”。本表只做学习导航；目录是否存在以文件系统为准，学习进度、关联资源和下一步以入口为准。

## 使用方式

- 随口提问：“解释一下反向传播，不保存。”→ 直接回答，不建目录。
- 开启新主题：“我想系统学一下 Transformer，帮我建个学习主题并列个大纲。”→ 查重后建 `topics/transformer/` 和入口。
- 跨对话续学：“继续学 Transformer。”→ 用 `find` 找到原主题，先读入口里的进度、卡点、关联资源和下一步，无缝接续。
- 拉取源码学习：“把 nanoGPT 拉下来对照着学。”→ 克隆到 `repos/nanoGPT/`，在主题入口登记链接，源码解读笔记写进 `topics/transformer/notes/`。
- 搭实战项目：“基于这个主题用 AI 搭一个最小训练项目。”→ 建在 `builds/mini-gpt-trainer/`，在主题入口登记链接，依赖留在项目内。
- 结束交接：“今天先学到这里，更新一下进度和下一步。”→ 更新入口的大纲勾选、进度、卡点、掌握度、复习日期与索引。
- 查看待复习：“有哪些主题该复习了？”→ 运行 `review` 列出处于待复习状态或到达 `next_review` 日期的主题。
- 查看各区体积：“看看 `repos` 或 `assets` 占了多少空间。”→ 运行 `scan repos` / `scan builds` / `scan assets`。
- 归档主题：“把这个主题归档。”→ 整体移入 `archive/`，更新状态、索引和相关链接。

## 脚本检查

在学习工作区根目录运行：

```text
python .agents/tools/workspace_doctor.py check
python .agents/tools/workspace_doctor.py index
python .agents/tools/workspace_doctor.py index --write
python .agents/tools/workspace_doctor.py find <关键词>
python .agents/tools/workspace_doctor.py review
python .agents/tools/workspace_doctor.py scan [子目录]
python .agents/tools/workspace_doctor.py where <旧路径>
python .agents/tools/workspace_doctor.py move --plan <计划文件>
python .agents/tools/workspace_doctor.py --version
```

命令示例统一写 `python`；按环境依次尝试 `python3`、`python`、`py -3`。`check`、`find`、`review`、`where` 和默认 `scan` 只读；`index --write` 只改索引标记区块；`review` 可加 `--as-of YYYY-MM-DD` 按指定日期筛选待复习和已到期主题；`scan repos` / `scan builds` / `scan assets` 可查看对应存储区的体积与标记；`move --plan` 默认只校验，加 `--apply` 才移动并写入记录，`move --undo` 撤销最近一批。脚本只使用 Python 3.9+ 标准库，也可用 `--root <路径>` 从其他目录运行。

`index --write` 只把元数据有效的主题写入索引；写入后若仍有主题元数据错误，脚本会报告错误并返回 `1`。

## 规则加载

以本目录作为 AI 客户端的工作目录。新聊天可以先问“你加载了哪些工作区规则？”，确认根 `AGENTS.md` 已生效。

单独打开 `repos/`、`builds/` 下的某个项目时，客户端不一定读取本目录的规则。需要继承时，在该项目的规则入口中说明先读取本工作区的 `AGENTS.md`，同时保留项目自己的规则。

本约定不提供后台监听、写入拦截或完整聊天备份；`archive/` 也不等于独立备份。
