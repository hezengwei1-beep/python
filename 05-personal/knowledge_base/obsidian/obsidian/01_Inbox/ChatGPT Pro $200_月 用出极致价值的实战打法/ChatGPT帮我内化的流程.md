---
feishu_doc_id: JiyOdihA0oQoOvxLB7HcrK34nCg
feishu_node_token: GlACw05XGilVkMkCgbQcOklgnme
synced_at: '2026-02-10 00:29:26'
title: ChatGPT帮我内化的流程
feishu_path: 0 Inbox（临时收集）/ChatGPT Pro（$200_月）用出极致价值的实战打法/ChatGPT帮我内化的流程.md
tags:
- inbox
- ChatGPT Pro $200_月 用出极致价值的实战打法
---

下面把本轮对话的**核心概念**与**标准流程**做成一页清单（含中英对照），便于你在 ChatGPT「项目（Projects）」里直接落地。


## 一、核心概念（Keywords｜中英对照）

1. 领域操作系统（Area OS）
 把顶层项目收敛为 5 大领域：业务运营、财务资产、健康家庭、知识与工具、增长与品牌。
Area OS
1. 项目级指令
 每个项目单独的角色/KPI/口径/产出格式，覆盖全局设置，保证回答稳定。
Project Custom Instructions
1. 种子聊天
 每个项目固定 6 个聊天作模块：
[00_HOME] 项目首页 / Project Home
[10_SOP] 指标口径与流程 / SOP & Metrics
[20_AGENT] 自动化工作台 / Agent Workbench
[30_DR] 深度研究 / Deep Research
[40_REPORT_YYYYWW/MM] 一页纸报告 / One‑Pager
[60_DECISION] 决策记录 / Decision Log
1. 一页纸产出
 每周/每月固定输出：KPI表 → 变化与原因 → 风险 → 下周Top‑3行动（含Owner/Deadline）。
One‑Pager
1. 代理模式
 ChatGPT 用虚拟电脑拉数→清洗→生成PPT/CSV→草拟邮件，可设置周期执行。
Agent (virtual computer)
1. 深度研究
 面向复杂课题的多步联网研究，带引用，用于竞品/网点/政策等对标。
Deep Research
1. 高级数据分析
 在项目里直接做数据清洗、回归与可视化。
Advanced Data Analysis, ADA
1. 定时任务
 已跑通的 Agent 流水线设为周/月度自动执行。
Scheduled Tasks
1. 数据字典与口径
 在 [10_SOP] 固化字段与计算方式，避免口径漂移。
Data Dictionary & Metric Definitions
1. 归档与复盘
 决策与证据沉淀到 [60_DECISION]；季度归档，保持项目干净。
Archiving & Review


## 二、标准流程（你在每个项目的“操作顺序”）

**Step 1｜收敛结构**
 把现有项目映射到 5 个 Area OS；其它内容下沉为各项目的聊天模块。

**Step 2｜建立 6 个种子聊天**
 在每个项目创建固定6个聊天（见上），把散落的“方案/分析/研究/周报/决策”分别归位。

**Step 3｜写项目级指令（CI）**
 在“添加指令”中写明：角色、KPI、输入优先级（本项目文件与历史）、工具策略（研究→DR；流程→Agent；数据→ADA）、产出格式（One‑Pager+CSV/PPT）、验证（口径/日期/Owner）。

**Step 4｜固化口径**
 在 `[10_SOP]` 放：

- KPI 定义（TAT/FTF/Fill Rate/DOA…）；
- 数据字典（字段、单位、取值范围）；
- 计算公式与示例。

**Step 5｜编排 Agent 流水线**（在 `[20_AGENT]`）
 统一步骤：**登录/导出 → 清洗 → 按口径汇总 → 生成一页纸PPT+CSV → 草拟邮件 → 回写报告链接**。
 （需要密码/验证码时你“接管”）

**Step 6｜设定定时任务**
 把跑通的 Agent 流程各自设为周期任务：

- 周一 09:00《服务中心周报》
- 每月 1 日 09:00《现金流月报》
- 周日 19:00《减脂周复盘》

**Step 7｜开展深度研究**（在 `[30_DR]`）
 用“研究Brief”模板：问题→范围→数据源→交付（≥X条引用）→DoD。产出放入 `[30_DR]`，关键结论同步 `[60_DECISION]`。

**Step 8｜固定报告**（在 `[40_REPORT_*]`）
 每次自动或手动生成一页纸，统一命名：`项目_报告_YYYYWW.pptx/csv`。

**Step 9｜决策与复盘**
 重大结论进入 `[60_DECISION]`（问题/选项/证据/决策/承诺/复盘日期）。月末做一次项目复盘与归档。


## 三、你当前三个高 ROI 场景（带“首条提示模板”）

1. 服务中心周报（业务运营OS｜Agent+ADA）

```plaintext
任务：导出上周服务单/RMA → 按[10_SOP]口径清洗与汇总 → 生成《服务中心周报_YYYYWW.pptx》+ CSV；
输出：KPI表、Top‑3 异常与根因、下周三项行动（Owner/Deadline）；回写到[40_REPORT_YYYYWW]。
```

1. 现金流月报（财务资产OS｜Agent+ADA）

```plaintext
读取 /Data/Transactions.csv 与 /Data/Mapping.xlsx → 分类(经营/投资/筹资) → 形成《现金流月报_YYYYMM.pptx》+ CSV；
必含：环比/同比、Top‑3 变动、风险与对策。
```

1. 减脂周复盘（健康家庭OS｜Agent轻任务+ADA）

```plaintext
汇总本周体重/体脂/步数/训练/睡眠/热量 → 出图与一页纸 → 列出下周饮食/训练/作息各1条行动。
```


## 四、命名与检查清单（Quick Checks）

- 聊天命名：固定前缀 [00_HOME]/[10_SOP]/[20_AGENT]/[30_DR]/[40_REPORT_*]/[60_DECISION]
- 文件命名：项目_类型_YYYYMMDD.ext
- 每份报告：有口径、日期、Owner/Deadline、下一步 Top‑3
- 研究报告：≥指定引用，把关键证据链接到决策卡
- 任务面板：三条定时任务均为“激活”状态