---
feishu_doc_id: TxDNduAlHohBcPxtk5ucXX7inJc
feishu_node_token: U6N0w3tgCiRQn4kl8dFc3KyGnwc
feishu_path: 0 Inbox（临时收集）/Claude Code × ChatGPT 个人管理系统（PGS）蓝图 v1.0.md
tags:
- inbox
- Claude Code × ChatGPT 个人管理系统 PGS 蓝图 v1.0
type: moc
---
# Claude Code × ChatGPT 个人管理系统（PGS）蓝图 v1.0


# 总览（Overview）

**目标（Goals）**：统一「工作/生活/学习/健康/财务」到一个以 AI 为核心的个人管理系统（Personal Governance System, **PGS**），做到 **一处采集（Capture once）→ 多处复用（Reuse everywhere）→ 周期闭环（Weekly/Monthly Closure）**。

**核心理念**：

- SSOT 单一事实来源（Single Source of Truth）：仅维护一个权威数据源（任务、项目、KPI、文档）。
- AI‑as‑OS（AI 即操作系统）：Claude Code 擅长代码与自动化，ChatGPT 擅长结构化思考、写作与决策支持。
- 模块化（Modular）：以 8 大模块为骨架，插件式扩展。
- 低摩擦（Low‑friction）：任何新增步骤必须换来可衡量的回报（KPI）。

**落地节奏**：48 小时 MVP → 14 天稳定运行 → 90 天规模化与自动化。


# 架构（Architecture）

**1.1 工具分工（Division of labor）**

- ChatGPT：策略/结构化产出、会议纪要、PPT 大纲、决策卡（Decision Cards）、知识卡（Knowledge Cards）。
- Claude Code：本地/云端脚本（Python/JS），CSV/Notion/Feishu API 数据处理，定时任务（Scheduled Jobs）。
- 数据承载：

**1.2 文件与命名（Naming）**

- 顶层目录：00_HOME/ 10_SOP/ 20_PROJECTS/ 30_DR_POOL/ 40_LOGS/ 50_ASSETS/ 60_REPORTS/
- ID 规范：{TYPE}-{YYYY}-{WW}-{SEQ}（例如：DEC-2025-W35-01 决策卡；OP-2025-W35-02 一页纸）。

**1.3 数据模型（Data Model）**

- Projects（项目）：ProjectID, Name, Owner, Status, Start, Due, KPI, Risks, Links
- Tasks（任务）：TaskID, ProjectID, Title, Priority, Effort(h), Due, Assignee, Status, Tags
- KPI（指标）：KPIID, Name, Period, Target, Actual, Variance, Owner
- Journal（日志）：Date, Wins, Issues, Learnings, NextActions
- Contacts（人脉/CRM）：ContactID, Name, Org, Role, LastTouch, Notes
- Assets（资料）：AssetID, Type, Path, LinkedProject/Task


# 八大模块（8 Core Modules）

1. 任务与项目（Tasks & Projects）
1. 知识与文档（Knowledge & Docs）
1. 研究与情报（Research & Intelligence）
1. 运营仪表板（Ops Dashboard）
1. 财务与预算（Finance & Budget）
1. 健康与减脂（Health & Cutting）
1. 学习与英语（Learning & English）
1. 旅行与摄影（Travel & Photo）


# 工作流（Workflows）

**3.1 每日（Daily）**

- 07:00 例行（Routine）：健康打卡（体重/睡眠/训练计划）。
- 09:30 工作前 10 分钟：Today View 生成（来自任务看板）。
- 12:00 中午：英语 10 分钟：Speaking Card。
- 18:00 收尾：Inbox Zero，把聊天/便签转为任务或笔记。
- 22:00 睡前：Daily Review（3 赢、3 待改、明日 3 关键）。

**3.2 每周（Weekly）**

- 周六 10:00：Weekly Review（项目状态、KPI 偏差、下一周计划）。
- 周日 20:00：Weekly Challenge 回顾与点评。

**3.3 每月（Monthly）**

- 财务结算（预算 vs 实际、投资复盘）。
- 运营复盘（SLA/DOA 等 KPI），发布《月报（Monthly Ops Report）》。


# 提示词库（Prompt Library）

**4.1 任务分解（Task Breakdown）**

```plaintext
你是项目经理（PM）。目标：把以下事项转成两周 Sprint 计划。
输出：1) 目标说明 2) 任务分组 3) 优先级(RICE) 4) 里程碑 5) 风险(Top5) 6) 本周三件大事。
待办：{粘贴清单}
```

**4.2 决策卡（Decision Card）**

```plaintext
角色：决策顾问。为{议题}输出决策卡：
- 选项A/B/C（含收益/成本/风险/假设）
- 关键验证(3)
- 行动清单(5)
- 触发条件与回滚方案
```

**4.3 周报生成（Weekly Report）**

```plaintext
角色：运营分析师。基于以下 KPI 和事件生成本周周报：
- 亮点(3) / 风险(3) / 下周计划(3)
数据：{粘贴 KPI 表}
```

**4.4 健康与饮食（Cutting Coach）**

```plaintext
角色：Cutting Coach。目标：本周维持训练强度，体重↓0.3–0.5kg。
输出：三餐计划(克数&蛋白)，训练安排(RPE)，补剂与睡眠建议。
约束：{三餐时间、口味、设备}
```

**4.5 英语口语卡（Speaking Card）**

```plaintext
角色：英语陪练。主题：{出差/会议/投诉处理}。
输出：
- 5 轮对话（CEFR B2）
- 我方错句纠正与更佳表达
- 作业：复述与影子跟读 5 句
```


# 自动化（Automations）

**5.1 无代码（No‑code）**

- 飞书表单/Form → Bitable：统一收集 Inbox；基于规则自动分配 Owner/Priority/Due。
- 飞书群机器人（Webhook/Bot）：推送 Today/周报/月报/异常告警。
- Apple Shortcuts（快捷指令）：语音速记 → 追加到 NotePlan 今日页；或提交到 Bitable Inbox。

**5.2 轻代码（Low‑code）**

- Bitable ↔ NotePlan 同步：Claude Code 读取 Bitable JSON，调用 NotePlan x‑callback‑url 生成/勾选任务。
- Obsidian Front‑matter 规范化：脚本批量补齐 id, project, status, tags 并建立反向链接。

**示例：****`generate_today_np.py`****（伪代码/Python）**

```swift
# 1) 从飞书 Bitable 拉取 Today 任务（需 app_id/app_secret 与表/视图 token）
items = fetch_bitable(view="Today", limit=8)

# 2) 渲染 Today 列表
md = "# Today Focus
" + "
".join([
    f"- [ ] ({i['priority']}) {i['title']} · {i['project']} · due {i['due']} #TaskID/{i['id']}" for i in items
])

# 3) 通过 NotePlan x-callback-url 追加到今日页（或写入本地暂存再由快捷指令注入）
append_noteplan_today(md)

# 4) 完成勾选时回调：从 NotePlan 勾选事件中解析 TaskID，回写 Bitable 的 Status=Done
```

**5.3 代码级（Code‑level）**

- 定时任务（Scheduled Jobs）：GitHub Actions/本地 cron：每日 07:00 运行 Today/健康脚本，19:00 周报草稿。
- ETL 与告警：统一字段、缺失补齐、阈值报警（如 DOA、响应时效）。
- 日历桥接：飞书日历 ↔ Apple Calendar（ICS 订阅）→ NotePlan 时间块自动更新。
1. 仪表板与报告（Dashboards & Reports）
- 运营（Ops）：SLA、备件周转、DOA、NPS、成本（本月/滚动 12 个月）。
- 财务（Finance）：资产负债/现金流/预算执行、投资收益（CAGR、回撤）。
- 健康（Health）：体重/体脂趋势、营养达标率、训练合规率、睡眠/HRV。
- 学习（Learning）：学习时长、词汇累积、任务完成度。
- 执行（Execution）：任务燃尽图、双周 Sprint 速率（Velocity）。
1. 权限、安全与备份（Security & Backup）
- 分级：公开 / 内部 / 私密（加密库/私有仓）。
- 备份：本地 Time Machine + 云端（iCloud/Dropbox/OSS），每日增量/每周全量。
- 审计：月度权限回顾，第三方应用授权清单。


# 上线路线图（Roadmap）

**48 小时 MVP**

1. 飞书 Bitable：建 Projects/Tasks/KPI/Health 四表 + 视图（Inbox/Today/By Project/By Owner）。
1. Obsidian：创建 Vault 目录与 Templater 模板（One‑Pager/Decision/Weekly‑Review/HEALTH）。
1. NotePlan：设定每日/每周模板与提醒；今日页加「Today Focus」区块。
1. 自动化雏形：Claude Code 脚本将 Bitable Today → NotePlan 今日页；飞书群机器人推送 Today。

**14 天稳定运行**

1. 飞书表单 → Bitable Inbox；Owner/优先级自动分配；异常告警 webhook。
1. 首个 Ops 月报 自动化：Bitable → 飞书文档 → 群推送；Obsidian 存档。
1. NotePlan 勾选回写 Bitable；健康数据周报自动生成。

**90 天规模化**

1. 项目模板化（新建即带里程碑/KPI/风险）；跨部门协作（飞书共享视图/权限）。
1. ETL 管线 + 阈值报警（DOA/NPS/响应时效）。
1. 学习/英语/旅行子系统沉淀 ≥10 个复用模板，形成「模板商店」。


1. 评估与持续改进（Evaluation & CI）
- 每周 KPI：
- 回顾问题清单：是什么阻碍我？哪些步骤可以自动化？哪类输出最有复用价值？


1. 中英术语对照（Glossary）
- 单一事实来源（Single Source of Truth, SSOT）
- 抽取/转换/加载（Extract‑Transform‑Load, ETL）
- 看板（Kanban）/ 冲刺（Sprint）/ 燃尽图（Burndown Chart）
- 关键绩效指标（Key Performance Indicator, KPI）
- 年化复合增长率（Compound Annual Growth Rate, CAGR）
- 语义链接/双链（Bidirectional Links）
- 触发条件（Trigger Condition）/ 回滚（Rollback）
- 时间块（Time‑blocking）/ 勾选回写（Check‑off Sync‑back）


## 附录 A｜模板索引（Templates）

- One‑Pager.md（Obsidian）
- Decision-Card.md（Obsidian）
- Weekly-Review.md（Obsidian + NotePlan 回链）
- Monthly-Ops-Report.md（飞书文档）
- Cutting-Plan.md（Obsidian）
- Speaking-Card.md（Obsidian）

**示例：****`Weekly-Review.md`****（Obsidian/NotePlan 兼容）**

```plaintext
---
id: REVIEW-{YYYY-W}
week: {YYYY-W}
projects: [ ]
tags: [review, weekly]
---
# Weekly Review — {YYYY‑W}
## 本周 3 件完成
1)
2)
3)
## 本周 3 大风险/问题
1)
2)
3)
## 下周三件大事 & 关键里程碑
- [ ] A（Owner/Date）
- [ ] B（Owner/Date）
- [ ] C（Owner/Date）
## KPI 摘要
| 指标 | 目标 | 实际 | 偏差 | 备注 |
```


## 附录 B｜飞书多维表格（Bitable）字段设计（建议） + NotePlan 模板

**Projects 表**

```plaintext
ProjectID(text) | Name(text) | Owner(user) | Status(select: Idea/Pipeline/Doing/Blocked/Done) | Start(date) | Due(date) | KPIs(relation) | Risks(long text) | Links(url)
```

**Tasks 表**

```plaintext
TaskID(text) | Project(relation) | Title(text) | Priority(select: P0–P3) | Effort(number,h) | Due(date) | Status(select: Inbox/Next/Doing/Waiting/Blocked/Done) | Assignee(user) | Tags(multi‑select) | Source(select: Feishu/Email/Chat/Obsidian/NotePlan) | NotePlanLink(url) | ObsidianRef(text)
```

**KPI 表**

```plaintext
KPIID(text) | Name(text) | Period(select: W/M/Q) | Target(number) | Actual(number) | Variance(formula=Actual-Target) | Owner(user) | LinkedProject(relation)
```

**Health 表**

```plaintext
Date(date) | Weight(kg) | BodyFat(%) | Protein(g) | Fat(g) | Carb(g) | Training(kcal) | Sleep(hh:mm) | HRV | Notes
```

**NotePlan｜每日模板（片段）**

```plaintext
# Today — {YYYY‑MM‑DD}
## Today Focus（来自 Bitable Today 视图）
- [ ]
- [ ]
## Three Wins / Three Fixes
- ✓ …
- ✓ …
- ✓ …
## Plan
- 09:00–11:00 Project A Milestone
- 14:00–15:00 Ops Review
```

**Obsidian｜Front‑matter 片段**

```plaintext
---
id: OP-{YYYY-WW-SEQ}
project: MECHREVO-Service
status: draft
links: [bitable://TaskID-12345]
tags: [onepager, ops]
---
```

**Projects**

```plaintext
Name | ProjectID | Status | Owner | Start | Due | KPI | Risks | Links
```

**Tasks**

```plaintext
Title | TaskID | Project(Rel) | Priority(P0‑P3) | Effort(h) | Due | Status | Assignee | Tags
```


## 附录 C｜打通清单（Integrations）

- 飞书：表单→Bitable Inbox；群机器人 Webhook 推送 Today/周报；日历 ICS 互订阅；文档用于对外分享与审批。
- NotePlan：x-callback-url 追加/勾选任务；与 Apple Calendar 同步作为时间块中枢。
- Obsidian：Git 版本管理；Dataview 汇总任务/项目；Canvas/Graph 可视化项目关联。
- 脚本：Bitable ↔ NotePlan 同步；Bitable 指标 → 飞书月报；Health 周报 → Obsidian。


### 结语

从 **可行的最小系统（MVP）** 起步，用「周报驱动」与「KPI 纠偏」维持系统活力。**凡是重复三次以上的工作，交给 Claude Code/ChatGPT 自动化或模版化。**
 从 **可行的最小系统（MVP）** 起步，用「周报驱动」与「KPI 纠偏」维持系统活力。**凡是重复三次以上的工作，交给 Claude Code/ChatGPT 自动化或模版化。**

## Contents

- [[0→1 搭建手册]]
