---
feishu_doc_id: Q6rrdhe74oTjjDxkJSycqKpCnxh
feishu_node_token: DSBbwFihqiRuDfkXTX5ct5yBnBb
synced_at: '2026-02-10 00:23:41'
title: 02_备件供应链 OS（Spare Parts SCM）
feishu_path: 0 Inbox（临时收集）/【工具】ChatGPT 内容整理/02_备件供应链 OS（Spare Parts SCM）.md
tags:
- inbox
- ChatGPT 内容整理
---

# 0｜专线定位（Dedicated Thread）

- 领域：02_备件供应链 OS（Spare Parts SCM）
- 专线（母贴）：【备件供应链】模式切换与周转专线｜Index｜v1.0
- 结构：母贴 + 8–10 张“专题卡（Track Cards）” + 决策日志（Decision Log）+ KPI 仪表板链接。


# 1｜现有条目 → 改名与归类（可直接照抄标题）

1. 行业供应链：关于第二次与软通会议的内部讨论
→ 【备件供应链｜软通】第二次会议内参｜结论&行动｜2025‑09‑15（会议内参卡）
1. 行业供应链：中易×软通 第一次正式会议记录
→ 【备件供应链｜软通】第一次正式会议纪要｜T&A｜2025‑09‑15（纪要卡；T&A=Takeaways & Actions）
1. 【行业主库】库房硬件优化方案
→ 【备件供应链】库房硬件优化｜布局/货架/流转｜v1.1（项目卡；与“仓库SOP”联动）
1. 【行业供应链】协议内容分析
→ 【备件供应链】协议条款分析｜备件×物流×结算｜v1.0（合同与结算卡）
1. 【库房管理】备件库房管理流程
→ 【备件供应链】库房管理流程｜SOP v1.0（SOP 卡；与“稽核/盘点”联动）


# 2｜专题卡（Tracks）— 建 9 张

## T1｜ModeSwitch｜模式切换（Allocation→Procurement）

- Goal：10–12 周内完成模式切换与账务/系统/SLA 落地。
- KPI：切换及时率；欠料（Backorder）≤X%；现金占用（Cash Tie‑up）≤Y%；供应满足率（Fill Rate）≥Z%。
- DoD：账务口径确认（资金池/折旧/税务）；IT对接；试运行两城；风险回退预案。

## T2｜Planning｜补货策略（Min‑Max / ROP）

- Goal：建立 ABC 分层 + 再订货点（ROP） 策略；目标库存天数（DOH）。
- KPI：Fill Rate（满足率）/ Backorder Rate（缺货率）/ DOH / Inventory Turns（周转次数）。
- 要点：

## T3｜Warehouse‑SOP｜库房SOP（收/存/拣/发/退）

- Goal：标准化入库、定位、波次拣选、复核、打包、发运、异常处理。
- KPI：库准率（Inventory Accuracy）≥99%｜拣货一次成功率 ≥99.5%｜Cycle Count 完成率 ≥100%。

## T4｜WH‑Hardware｜库房硬件优化

- Goal：货架/容器/周转车/贴标/动线升级；拍照留档。
- KPI：单位面积吞吐（Units/m²/day）↑；通道拥堵率↓；安全事件=0。

## T5｜RMA｜退回接收与复测标准

- Goal：定义“退回接收（RTV/RMA Intake）→ 复测（Retest）→ 复用/报废/返厂”的口径。
- KPI：退回复测 48h 完成率｜复用率（Reuse Rate）｜报废率（Scrap Rate）。

## T6｜Contract&Settlement｜合同与结算

- Goal：梳理 备件×物流×服务 的价格、SLA、结算周期与考核。
- KPI：账单差错率 ≤0.5%｜对账周期 ≤T 天。

## T7｜Supplier&Risk｜供应商管理与合规

- Goal：SLA/罚则/索赔/暂停机制；合规（跨境/报关/质检）。
- KPI：供应商评分卡（OTD/质量/响应）｜异常关闭时长。

## T8｜KPI‑Board｜指标看板与数据管线

- Goal：在飞书多维表/BI 建 日/周/月 看板，自动拉取订单、库存、工单。
- 核心维度（中英）：

## T9｜War‑Room｜会议节拍 & 决策日志

- Goal：建立周会（Weekly War‑Room）+ 重大议题临时会；沉淀 Decision Log。
- 节拍：周二 10:00（30’）→ KPI / 风险 / 阻塞 / 决策 / 行动。
- 模板：见第 4 节。


# 3｜PPT 与对外材料（来自“软通会议”与管理需求）

1. 模式切换白皮书（Whitepaper）：背景→方案→账务口径→IT→风险回退→试运行计划。
1. 仓库硬件升级方案：现状图→目标图→采购清单→预算→ROI（ROI=节拍 × 吞吐提升 × 错误率下降）。
1. 合同与结算口径：备件/物流/服务三张表（费用项、口径、SLA、举例）。
1. KPI 仪表板示意：字段定义（中英对照）+ 周/月目标。
1. 退回接收与复测标准：流程图 + 样表（收货记录/复测判定/复用/报废）。


# 4｜会议纪要模板（含 T1…Tn 编号）

```plaintext
【会议】主题｜日期｜参会｜主持｜记录
【议题块】A/B/C…

[T1]【Speaker】S1（可能为：姓名，置信度x%）
【原话】……（保留关键措辞）
【意图】……
【要点】• … • … • …
【标签】#结算 #SLA #仓库

[T2] …（依次）

【Decision 决策】
- D1：……（Owner｜DDL）
【Action 行动】
- A1：……（Owner｜DDL）
【Risk 风险】
- R1：……（缓解/触发条件）
```


# 5｜30‑60‑90 天路线图（建议）

**30 天（Establish）**：

- 建立 9 张专题卡与母索引；完成 T9 周会节拍；
- 出台 库房SOP v1.0 与 退回复测v1.0（先覆盖 80% 场景）。

**60 天（Stabilize）**：

- 软通试运行城市×2；完成合同口径清单（备件×物流×服务）；
- KPI 看板上线首版（Fill Rate/Backorder/DOH/Turns/Accuracy）。

**90 天（Optimize）**：

- 模式切换全域上线；
- 库房硬件升级完成 80%；
- 老化库存处置方案落地（打包/拍卖/返厂/拆解）。


# 6｜风险清单（Top‑8）与护栏

1. 账务口径不一致 → 统一“资金池/折旧/税”的定义，形成“口径表”。
1. 系统对接滞后 → 以 CSV/中间表 先跑通，后再 API；设置手工兜底流程。
1. Fill Rate 下降 → 审核 ABC 分层与 ROP 值；紧急补货通道。
1. Backorder 积压 → 每周 War‑Room 点名清理；设红线阈值与升级路径。
1. 库准率不足 → 周度 Cycle Count（循环盘点）+ 异常追责。
1. 退回复测慢 → 48h 节拍与工单 SLA；异常件绿色通道。
1. 老化库存上升 → 月度处置清单与激励机制（转化/拆解/报废）。
1. 供应商响应慢 → 评分卡 + 罚则 + 暂停机制。


# 7｜命名规范（中英）

- 专线/专题卡：【备件供应链】<模块>｜关键词｜vX.Y；
- 会议：【备件供应链｜软通】第X次会议纪要｜YYYY‑MM‑DD；
- SOP/方案：【备件供应链】<SOP/方案>｜vX.Y。


# 8｜数据字段（KPI 定义，CN/EN）

- Fill Rate（满足率） = 当期按时满足的需求量 / 总需求量。
- Backorder Rate（缺货率） = 未满足需求量 / 总需求量。
- Lead Time（交期） = 下单至可用时间。
- Inventory Turns（周转次数） = 年出库成本 / 平均库存。
- DOH（库存天数） = 期末库存 / 日均出库。
- Inventory Accuracy（库准率） = 账面与实物一致的库位数 / 抽查库位总数。
- Aged Inventory（老化库存） = >90/180 天库存占比。
- RMA Turnaround（退回复测周期） = 收货至复测结论时长。


# 9｜自动化与助手（Pro 联动）

- Custom GPT：Spare‑Parts 计划官（已在“执行包 v3”描述）
- Automations：