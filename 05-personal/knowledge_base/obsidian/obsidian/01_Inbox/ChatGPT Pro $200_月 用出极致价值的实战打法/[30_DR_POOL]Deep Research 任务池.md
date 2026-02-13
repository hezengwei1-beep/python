---
feishu_doc_id: N7PUdmysaoBtF9xIvY4cBEd1nke
feishu_node_token: QEsQwDwapiiDuPkIcPMcBzoHnUb
synced_at: '2026-02-10 00:29:33'
title: '[30_DR_POOL]Deep Research 任务池'
feishu_path: 0 Inbox（临时收集）/ChatGPT Pro（$200_月）用出极致价值的实战打法/「05_知识与工具 OS」 从零到一的完整落地
  SOP/[30_DR_POOL]Deep Research 任务池.md
tags:
- inbox
- ChatGPT Pro $200_月 用出极致价值的实战打法
- 「05_知识与工具 OS」 从零到一的完整落地 SOP
---

好的，下面把 **【30_DR_POOL】Deep Research 任务池** 从 0 到 1 的**完整搭建**写成可复制执行的 SOP。
 （含中英对照：Deep Research=深度研究；Brief=研究任务卡；One-Pager=一页纸；DoD=验收标准；Rubric=评分规程）


# 一、创建与连接（3 步）

1. 在 05_知识与工具 OS 项目内 → 新建聊天，命名：
【30_DR_POOL】Deep Research 任务池（Index）
1. 把此聊天置顶（前缀【30_】可自然排前）。
1. 回到 [00_HOME] → 目录与链接，把 “[30_DR_POOL] Deep Research 任务池” 链接到本聊天。


# 二、首条消息（复制整段粘贴即可）

```plaintext
# 【30_DR_POOL】Deep Research 任务池（Index）

目标（Goal）
- 把所有研究类问题统一进入「Brief → 研究 → 一页纸 → 决策卡」流水线，并带引用沉淀，周更闭环。

工作流（Workflow）
Capture → Classify → Brief → Deep Research（带引用）→ One-Pager → Decision Card → Sync 到各项目 [60_DECISION]

状态列（Status）
- Backlog｜待办　- In-Progress｜进行中　- Blocked｜阻塞　- Done｜已完成　- Archived｜归档

命名规范（Naming）
- Brief/研究编号：`BR-YYYY-WW-##`（例：BR-2025-W34-01）
- 一页纸编号：`OP-YYYY-WW-##`
- 决策卡编号：`DEC-YYYY-WW-##`

优先级评分（Rubric，0–5 分）
- 影响（Impact，对 KPI/TAT/FTF/Fill Rate/DOA 的潜在提升）
- 紧急性（Urgency，与当前项目/窗口期强相关）
- 可行性（Feasibility，资料可得性/执行路径清晰度）
- 努力成本（Effort，越低分越好，最终优先级= (影响+紧急性+可行性) − 努力）

验收标准（DoD）
- 交付《一页纸》（3–5 个关键发现），**每条发现≥1 条可核验引用**；附全文/PPT/CSV 链接
- 给出「下一步 Top-3（Owner/Deadline）」；如涉及决策，生成 DEC 卡并同步到对应项目 [60_DECISION]

工具规范（Tools SOP）
- 研究：优先用 **Deep Research**；复杂网页链路可改用 **Agent 模式（虚拟电脑）**执行浏览/抓取
- 数据清洗/图表：用 **ADA（Advanced Data Analysis）**
- 连接器：项目内暂不使用；如需 Drive/Docs，请在「连接器工作台」聊天完成后回贴链接

---

## A) Backlog（待办池）
| BR-ID | 主题（Title） | 关联 KPI | 影响 | 紧急 | 可行 | 努力 | 优先级 | 状态 | Owner | 截止 | 链接 |
|---|---|---|:-:|:-:|:-:|:-:|:-:|---|---|---|---|
| （粘贴下方样例） |  |  |  |  |  |  |  | Backlog | 你 |  |  |

## B) In-Progress（进行中）
| BR-ID | 主题 | Owner | 截止 | 进度 | 备注 |
|---|---|---|---|---|---|

## C) Done（已完成）
| OP-ID | 主题 | 关键发现（摘要） | 引用合规 | 决策卡 | 链接 |
|---|---|---|---|---|---|

## D) 证据库（Evidence Library）
> 统一存「可核验摘录」，用于一页纸与审计
- 模板：
  - [CIT] 引用条目：`作者/机构，日期，标题（链接或 文件名/页码）`
  - 关联主张（Claim）：……
  - 相关性（Relevance）：……
  - 可信度（Reliability，1–5）：……
  - 备注：……
```


# 三、模板区（放在同一聊天的第二条消息，随取随用）

1. DR Brief 模板（研究任务卡｜Brief）

```plaintext
# BR-YYYY-WW-##｜<主题 Title>
- Business Question（商业问题）：
- Why Now（为何现在，影响哪个 KPI）：
- Scope（In / Out）：
- Data & Sources（项目文件 + 公开网页，先列 3–5 个起始来源）：
- Deliverables（交付）：≥1500 字、≥10–15 条引用、对比表/时间线/图表 + 《一页纸》
- DoD（验收）：结论-证据-行动-风险；引用可点开核验
- Owner / Deadline：
- Tags：{服务运营/备件/网点/政策/价格/客服} {CN/NA/EU}
- Status：Backlog｜In-Progress｜Blocked｜Done
```

1. 搜索计划模板（Search Plan）

```plaintext
问题拆解（Sub-questions）：
检索式（Seed Queries，含同义词/中文英文）：
优先级信息源（Priority Sources）：
排除项（Exclusions）：
记录方式（Evidence 记录到「证据库」+ 链接）：
```

1. 一页纸模板（One-Pager）

```plaintext
# OP-YYYY-WW-##｜《主题》
1) KPI 影响（目标值/测算口径）
2) 关键发现（3–5 条）— 每条后附 [引用]
3) 证据与引用（Annotated Bibliography）
4) 风险与假设（Unknowns / Bias / Next Test）
5) 下一步 Top-3（Owner / Deadline）
附：全文/PPT/CSV 链接
```

1. 决策卡模板（Decision Card）

```plaintext
- 问题：  
- 选项 A/B/C：  
- 评估（Pros/Cons/Risks + 引用）：  
- 选择 & 触发条件：  
- 承诺（Owner / Deadline / Checkpoint）：  
- Sync：已推送到 {项目名/[60_DECISION]}（链接）
```


# 四、你的场景首批「可直接用」的 6 条 Brief（复制到 Backlog）

**BR-2025-W34-01｜服务网点覆盖度对 TAT 的弹性影响**

- KPI：TAT（周转天）、FTF（一次解决率）
- Scope：In=CN/NA 主流品牌售后网点密度、覆盖半径、到店/上门 SLA；Out=纯电话支持
- Sources：品牌官网/服务政策、公开网点地图、券商/行业报告、论坛口碑
- Deliverables：对比表（覆盖度×TAT）、弹性曲线、最佳覆盖建议（省会/核心城市优先级）

**BR-2025-W34-02｜备件 DOA 降本的全球最佳实践（高影响低成本集）**

- KPI：DOA 率、售后毛利/件
- Scope：In=入库 IQC、供应商分层、返工返修策略、客诉闭环；Out=生产端工艺细节
- Sources：OEM/ODM 白皮书、RMA 年报、权威博客/论坛实证
- Deliverables：Top-10 实践清单+成本影响测算+一页决策卡

**BR-2025-W34-03｜京东平台服务口碑抓取→周报流程（方法论 + 合规）**

- KPI：口碑指数、主题 Top-N、情感分布
- Scope：In=公开评价文本的抓取/去重/主题聚类/情感打分；合规说明；Out=商业化爬取
- Sources：平台公开页面、学术/开源中文情感词典、竞品报告
- Deliverables：方法 SOP + 首周样本≥200 +「口碑雷达 & 词云」可视化

**BR-2025-W34-04｜板级/芯片级维修：成本-时效-良率对比模型（原机维修推进）**

- KPI：TAT、维修成本/台、一次通过率
- Scope：In=典型机型的板换 vs 芯片级路径；Out=极端个案
- Deliverables：三维对比（成本/时效/良率）+ 何时触发芯片级的决策阈值

**BR-2025-W34-05｜北美呼叫中心：自建 vs 外包的 SLA/成本/风险对比**

- KPI：ASA/Abandon Rate/CSAT、单位成本
- Scope：In=PH/US 语音、自建与 BPO 模式；Out=纯邮件后端
- Deliverables：SLA & 成本矩阵 + 迁移路线（混合模式试点）

**BR-2025-W34-06｜在保期×销量×故障率 → 备件需求预测（联合模型）**

- KPI：Fill Rate、缺货率、备件周转
- Scope：In=24 个月销量/在保量/故障率/使用量；Out=机理级寿命模型
- Deliverables：SKU 级预测表 + 95% 服务水平安全库存 + 误差带


# 五、运行手册（你每天/每周怎么推进）

1. 周一 09:00：清空 [CAPTURE] → 选择 1–2 个 Backlog → 填好 Brief → 状态置为 In-Progress。
1. 启动研究：在该 Brief 聊天内选择 Deep Research 工具（或切 Agent 深链浏览）；证据按「证据库模板」记录。
1. 产出：生成 One-Pager（按模板），并把关键结论回填 KPI；如需决策，同步 DEC 到业务项目 [60_DECISION]。
1. 周五 18:00：在 [REVIEW_YYYYWW] 汇总本周研究与决策，迁移状态为 Done；Backlog 迭代优先级。


# 六、质量门（Quality Gate）

- 每条关键结论至少 1 条可核验引用（链接或 文件名/页码）；
- 一页纸必须包含：KPI 影响、3–5 关键发现、引用、风险、Next-3；
- 转化率与任务执行率每周回填到 [00_HOME] KPIs；
- 重要结论同步到对应项目的 [60_DECISION]。


# 七、10 分钟上线清单

-  建立并置顶 【30_DR_POOL】…；
-  粘贴首条消息与模板区；
-  把 6 条 Brief 贴入 Backlog，挑 1 条置为 In-Progress；
-  在 [00_HOME] 的「目录与链接」与 KPI 表补上锚点；
-  运行一次 DR（或 Agent），当天先交付一页纸草稿。