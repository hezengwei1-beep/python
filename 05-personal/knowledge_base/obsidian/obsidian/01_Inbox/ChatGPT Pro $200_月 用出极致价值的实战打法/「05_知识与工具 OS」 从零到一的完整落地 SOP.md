---
feishu_doc_id: MEfad4mAQoO3mQxBC8LczazenWg
feishu_node_token: N7RuwO99WiJzj8kytaOcP9Tqn9c
synced_at: '2026-02-10 00:29:30'
title: 「05_知识与工具 OS」 从零到一的完整落地 SOP
feishu_path: 0 Inbox（临时收集）/ChatGPT Pro（$200_月）用出极致价值的实战打法/「05_知识与工具 OS」 从零到一的完整落地
  SOP.md
tags:
- inbox
- ChatGPT Pro $200_月 用出极致价值的实战打法
---

增伟，好——下面把 **「05_知识与工具 OS」** 从零到一的**完整落地 SOP** 写给你。按顺序做就能搭好、跑起来，并把 **Deep Research / Agent / Tasks** 的价值吃满。
 （文中关键功能给出**中英对照**与**官方依据**）


## 0）准备（2 分钟）

- 在侧边栏点 新项目 New project，命名：05_知识与工具 OS（Knowledge & Tools OS）。
- 说明：项目内的项目级指令 Project Custom Instructions会覆盖你账户的全局指令，且该项目里所有聊天共享这些指令与上传文件。(OpenAI Help Center)


## 1）写“项目级指令”（一次配置，长期受益）

进入项目 → **添加指令（Add project instructions）**，粘贴下方整段（可直接用）：

（项目级指令只作用于该项目，并**优先于**账户级自定义指令。([OpenAI Help Center](https%3A%2F%2Fhelp.openai.com%2Fen%2Farticles%2F10169521-using-projects-in-chatgpt))）


## 2）建立“种子聊天”（Seed Chats）

在项目里**新建这些固定聊天**并置顶（命名与职责如下）：

1. [00_HOME] 首页：放项目目标/KPI、目录与链接。
1. [10_SOP] 规则与模板：放口径/模板/命名规范（下面提供模板）。
1. [30_DR_POOL] Deep Research 任务池：研究 Brief 的“待办池”。
1. [BOOK] 书籍卡库：每本书一条聊天（见第 4 节模板）。
1. [LANG] DAILY SPEAKING：10 分钟口语卡（见第 5 节）。
1. [LANG] BUSINESS EMAIL 模板库：常用英文商务邮件模板。
1. [BOARD] 私董会·决策卡：问题→选项→评估→选择→承诺。
1. [CAPTURE] 灵感收集箱：临时想法一律丢这里。
1. [REVIEW_YYYYWW] 周复盘：每周归档、分发到其他项目。


## 3）Deep Research 任务池：从 Brief 到带引用的报告

**3.1 在 ****`[30_DR_POOL]`**** 贴入这张任务卡模板（复制即可）**

```plaintext
# Deep Research Brief（研究任务卡）
- 主题/Question：
- 背景/为何重要：
- 范围（In/Out of scope）：
- 数据源（本项目文件 + 公开网页）：
- 交付（Deliverables）：≥1500字、≥10–15条引用、对比表/时间线/图表
- 验收（DoD）：一页纸摘要 + 引用清单 + 下一步建议
- 截止/Owner：
```

**3.2 开始研究（两种入口）**

- 方式 A｜在工具栏选“Deep Research”直接运行；它会多步联网+带引用，耗时 5–30 分钟。(OpenAI)
- 方式 B｜切到“Agent 模式（Agent mode）”，直接输入研究问题；Deep Research 现已可通过 Agent 的可视化浏览器更深链路地检索与整合。(OpenAI)

**3.3 输出与沉淀**

- 报告统一存到该聊天，并把一页纸摘要同步至 [REVIEW_YYYYWW] 与相关业务项目的 [60_DECISION]。
- 注意：项目内暂不支持 Connectors（连接器）；若要接入 Drive/Dropbox，请在项目外开“连接器工作台”聊天获取资料，再贴回此项目。(OpenAI Help Center)


## 4）读书模块：[BOOK] 卡片法（每本书 1 条聊天）

在 `[BOOK] 书籍卡库` 内，每本书**新建一个聊天**，命名：`[BOOK] 《书名》_YYYYMM`，首条消息粘贴：

```plaintext
# [BOOK] 读书卡（可复用）
- 术语表（Glossary）：
- 关键论点与结构（Key Arguments & Structure）：
- 证据/引用（Evidence）：
- 反例/局限（Counter-Arguments / Limitations）：
- 可实践清单（Actionable Checklist）：
- 与我业务的迁移（Transfer to Service Ops / Finance / Health）：
- 一页纸摘要（One-Pager）：
```


## 5）英语模块：10 分钟口语 + 邮件模板库

**5.1 [LANG] DAILY SPEAKING（10 分钟卡）**
 首条消息粘贴：

```plaintext
你是我的口语教练。每次用 10 分钟完成：
1) 1分钟热身（音标/连读1组）；
2) 4分钟情境对话（今日主题：售后/备件/仓配/客户升级等）；
3) 2分钟词块讲解（3个Collocations/Chunks）；
4) 2分钟纠错与反馈（Pronunciation/Grammar/Word choice）；
5) 1分钟复习与家庭作业（Shadowing/写1封邮件）。
输出：中文要点 + 英文对话稿。
```

**5.2 [LANG] BUSINESS EMAIL 模板库**（放 6 条常用模板）

```plaintext
[Delay Apology] / [Status Update] / [Escalation to Vendor] / [Warranty Inquiry] / 
[Negotiation - Pricing] / [RMA Approval]
结构：Subject 行 → Opening → Context → Ask/Next step → Closing（礼貌+签名）
占位符：{PO#} {SLA} {ETA} {RMA#} {Root cause} {Action owner} {Deadline}
```


## 6）私董会（Decision Board）：只留“决策卡”

在 **[BOARD] 私董会·决策卡** 中用这张模版：

```plaintext
# 决策卡 Decision Card
- 问题（Problem）：
- 选项（Options）：
- 评估（Pros/Cons/Risks + 依据链接）：
- 决策（Decision）与触发条件（Triggers）：
- 承诺（Owner / Deadline / Checkpoint）：
- 复盘日期（Review on）：
```

**落地**：关键决策复制到对应业务项目的 `[60_DECISION]`，保持跨项目一致。


## 7）灵感好问题：收集 → 每周分发

- [CAPTURE] 收集箱（任何想法先丢这里），首条消息粘贴：

```plaintext
请把我输入的内容归类为：{研究Brief/读书卡/英语练习/业务问题/私董会}，
并给出“下一步最小行动（≤15分钟）”。
```

- [REVIEW_YYYYWW] 周复盘：
 每周五 18:00 建一条新的 [REVIEW_YYYYWW] 聊天，然后设任务让 ChatGPT 每周五自动把 [CAPTURE] 的条目归档+分发到对应模块（研究池/书籍卡/决策卡等）。


## 8）[10_SOP] 放上“规则与模板”（复制即可）

```plaintext
## 命名规范
- 聊天： [前缀] 名称_YYYYMM / _YYYYWW
- 文件： Project_Item_YYYYMMDD.ext

## 一页纸（One‑Pager）
- KPI / 指标
- 关键发现（3-5条）
- 证据与引用（链接/文件名/页码）
- 风险与假设
- 下一步 Top-3（Owner/Deadline）

## Deep Research 使用规范
- 入口：工具栏选“Deep Research”，或用 Agent 模式 + 可视化浏览器
- 交付：≥10–15条引用；对比表/图；洞察→证据→行动建议→风险
- 沉淀：报告留在 [30_DR_POOL]，摘要同步 [REVIEW_YYYYWW]

## Agent 使用规范
- 典型任务：抓网页/下载/清洗/做PPT/出CSV；需要时“接管浏览器”登录
- 成功后可设“重复执行（Tasks）”；任务上线前先在聊天中跑通一次

## Tasks（定时任务）规则
- 仅支持 o3 / o4‑mini；最多 10 个活跃任务；
- 不支持：语音、文件上传、GPTs；
- 管理：Settings→Notifications→Manage tasks
```

（Deep Research 用法与 Agent 模式、Tasks 的功能与限制，均见官方文档与帮助中心。([OpenAI](https%3A%2F%2Fopenai.com%2Findex%2Fintroducing-deep-research%2F), [OpenAI Help Center](https%3A%2F%2Fhelp.openai.com%2Fen%2Farticles%2F11752874-chatgpt-agent))）


## 9）把“Plus/Pro 功能”用到刀刃上（与你此项目相关）

- Projects 特性：该项目里的聊天共享文件与项目指令；文件限额：Plus 每项目 20、Pro 每项目 40；项目内暂不支持 Connectors。(OpenAI Help Center)
- Deep Research：可作为工具直接用；也可在Agent 模式下结合可视化浏览器走更深链路；输出带引用的长文报告。(OpenAI)
- Agent（代理模式）：能上网、点页面、处理文件、编辑表格，并可设为周期任务在后台执行，完成后通知你。(OpenAI Help Center)
- Tasks（定时任务）：支持一次性或循环、跨端通知；10 个活跃任务上限，且不支持语音/文件上传/GPTs（所以口语练习的提醒可自动，语音互动需你点开开始）。(OpenAI Help Center)


## 10）上线 3 个自动化（建议）

1. [LANG] DAILY SPEAKING：
1. [REVIEW_YYYYWW] 周复盘：
1. 研究周计划：


## 11）每天/每周怎么用（极简日程）

- 每天：看一张口语卡（10 分钟）；随手把想法丢 [CAPTURE]。
- 每周一：Deep Research 自动/手动跑 1 个研究；你只需审阅与改写一页纸。
- 每周五：看 [REVIEW_YYYYWW] 复盘，把需要行动的决策复制到对应业务项目的 [60_DECISION]。


### 需要我接着做的两步（可直接生成内容给你粘贴）

- 我可以立即为你生成：

你只需回我：**一项最想先跑的研究主题** + **你想练口语的具体场景**（如“与北美维修中心邮件沟通 RMA”），我就把对应内容发给你，直接复制进项目就能用。