---
feishu_doc_id: J91tdIFx6okMcux3Dl2cFVD1nge
feishu_node_token: ZlUjwJNkRij8s3kF7Uac2uApnFh
feishu_path: 0 Inbox（临时收集）/从零到一在 Logseq 完成记录与搭建体系的可执行 SOP.md
tags:
- inbox
- 从零到一在 Logseq 完成记录与搭建体系的可执行 SOP
type: moc
---
好的，按你“直奔主题、分类分点”的偏好，下面给出**从零到一在 Logseq 完成记录与搭建体系**的**可执行 SOP**。你只要**逐步照做 + 复制粘贴模板**即可跑起来。


# 0）目标与成果物（你将得到什么）

- 一个新 Graph（Markdown 模式），含固定目录：Journals / Projects / Areas / SOP / Reference / Templates / Queries / Decisions / Metrics
- 6 套可复用模板（项目、会议、周复盘、日记金句、属性规范、命名规范）
- 3 个查询看板（今日任务/本周到期/待复盘决策）
- 1 个迁移与验收清单（只迁高价值内容，随用随迁）
- 日常工作流（Daily/Weekly），确保“捕获→行动→复盘”闭环


# 1）初始化（一次到位）

**Step 1｜创建 Graph 与目录**

1. 安装 Logseq（桌面端 + 移动端）。
1. 新建文件夹（示例）：~/KnowledgeOS/LogseqGraph/
1. 在该文件夹内新建子目录：
Journals/  Projects/  Areas/  SOP/  Reference/  Templates/  Queries/  Decisions/  Metrics/
1. 打开 Logseq → Create new graph → 指向此文件夹 → 选择 Markdown（关键）。

**Step 2｜基础设置（Settings）**

- Date format：YYYY-MM-DD
- Enable Journals：开
- Whiteboards：开（可选）
- Editor：显示块属性（Properties）
- 主题与字数计数按喜好即可。


# 2）粘贴这 8 个页面（立即可用）

### 2.1 《属性规范（Properties SOP）》

```plaintext
title:: Logseq-属性规范
type:: sop  status:: active  owner:: [[何增伟]]
- type:: project/area/sop/template/query/decision/risk/metric/quote
- owner:: [[何增伟]]
- status:: active/hold/done/archived
- due:: YYYY-MM-DD
- region:: CN/NA
- priority:: high/medium/low
- related:: [[关联页面]]
- source:: ChatGPT/会议/文档/书籍
说明:: 页属性写页首；块属性写任务或段落的下一行；属性值标准化，便于查询。
```

### 2.2 《命名规范（Naming SOP）》

```plaintext
title:: Logseq-命名规范
type:: sop  status:: active
页名规则:: [类型]-[主题]-[日期或版本]（例：Project-Logseq试点-2025-09）
目录结构:: Journals/ Projects/ Areas/ SOP/ Reference/ Templates/ Queries/ Decisions/ Metrics/
```

### 2.3 《模板-项目页（Project）》

```plaintext
title:: 模板-项目页
type:: template
title:: <项目名称>  type:: project  owner:: [[何增伟]]  status:: active
due:: <YYYY-MM-DD>  region:: <CN/NA>  priority:: <high/medium/low>

## 目标
- <3-5 条可验收目标>

## 下一步行动（块级任务）
- NOW <首个可执行动作> due:: <YYYY-MM-DD>
- TODO <动作2>
- LATER <动作3>

## 关联资料
- [[SOP/...]] [[Reference/...]]

## 任务聚合（将 <本页名> 替换为你的项目页名）
{{query (and (task todo now later) [[<本页名>]])}}
```

### 2.4 《模板-会议纪要（Meeting Notes）》

```plaintext
title:: 模板-会议纪要
type:: template
title:: <会议主题 - YYYY-MM-DD>  type:: meeting  owner:: [[何增伟]]  status:: done
attendees:: [[<与会人1>]] [[<与会人2>]]

## 结论/决策
- <关键结论>

## 行动项（Action Items）
- TODO <动作> owner:: [[<负责人>]] due:: <YYYY-MM-DD> related:: [[<项目页>]]
```

### 2.5 《模板-周复盘（Weekly Review）》

```plaintext
title:: 模板-周复盘
type:: template
周次:: <YYYY-W##>  review:: weekly
目标进展::
- 本周完成：
- 偏差与原因：
- 下周三件大事（Big 3）：
指标/KPI::
- 服务时效：<数值/趋势>
- 备件周转：<数值/趋势>
- 满意度/客诉：<数值/趋势>
下周行动::
- NOW ...
- TODO ...
```

### 2.6 《模板-每日复盘金句（Daily Quote）》

```plaintext
title:: 模板-每日复盘金句
type:: template
title:: 复盘金句-<YYYY-MM-DD>  type:: quote  source:: <来源>
quote:: "<原句>"
tags:: #mindset #复盘
reflection:: <我的解读/落地做法>
action:: TODO 将此原则应用到 <具体场景> due:: <YYYY-MM-DD>
```

### 2.7 《查询-今日任务 / 本周到期 / 待复盘决策》

```plaintext
title:: 查询-任务与决策
type:: query

## 今日任务（把当天日记里的 NOW/TODO 聚合出来）
{{query (and (task now todo) [[<%today%>]])}}

## 本周到期任务（未来7天）
{{query (and (task todo now) (between [[<%today%>]] [[<%today+7d%>]]))}}

## 待复盘决策
{{query (and (page-property type decision) (not (page-property status archived)))}}
```

### 2.8 《知识库切换决策（2025-09-03）》

```plaintext
title:: 知识库切换决策（2025-09-03）
type:: decision  owner:: [[何增伟]]  status:: approved
principles:: 渐进切换；日记驱动；少插件；遇用即迁；保留旧库只读
scope:: 个人知识与工作沉淀；对外协作文档走飞书
risks:: DB 模式成熟度；块引用不等价；同步/发布链路差异
mitigations:: 仅 Markdown；仅迁高价值块；周复盘校对显示
next-review:: 2025-09-17
```


# 3）建立三个“领域 Areas”壳页（先有外框，随用随填）

```plaintext
title:: Area-售后服务中心管理（CN/NA）
type:: area  owner:: [[何增伟]]  status:: active
KPI:: TAT/FTF/96h超期/二返率/满意度
当前重点:: 北京形象店/武汉同城当日/覆盖率/样机展示

title:: Area-备件供应链
type:: area  owner:: [[何增伟]]  status:: active
KPI:: 周转天数/库存金额/跌价计提/DOA率
当前重点:: 采购模式切换（买断vs寄售）/仓网设计/供应商周转

title:: Area-客户体验与呼叫中心
type:: area  owner:: [[何增伟]]  status:: active
KPI:: 接通率/放弃率/AHT/CSAT/差评率
当前重点:: 三地协同（PH/US/CN）/SOP改版/质检抽检
```


# 4）把“今天就要用的三个项目”落地（直接用模板-项目页）

1. Project-Logseq试点-<月份>（本次搭建项目）
1. Project-中部服务中心提速-<城市>（你的区域目标）
1. Project-备件供给模式切换-评估与落地（买断/寄售切换）


# 5）第一次“日记 Journals”正确姿势（当日就做）

在 `Journals/2025-09-03`（或当天）写入以下结构（**可复制**）：

```plaintext
# 2025-09-03
- Big 3（今日三件大事）
  - NOW 初始化 Graph 并创建 8 个核心页面 due:: 2025-09-04 related:: [[Project-Logseq试点-2025-09]]
  - NOW 以模板建 3 个项目页并写首个动作 due:: 2025-09-04
  - TODO 在 Journals 顶部嵌入《查询-任务与决策》中的“今日任务”块

- Inbox（收件箱，随手记，待归档）
  - TODO 把《属性规范》字段同步到现有项目页 due:: 2025-09-05
  - LATER Whiteboards 绘服务中心关系图

- Notes（笔记摘录）
  - quote:: "长期 = 在当下做对的小事，并重复到不能错。"
    reflection:: 用“模板-每日复盘金句”生成一页并连回 Journals
```


# 6）最小迁移法（今天就能开始）

**原则：先活后史；先 SOP/在研项目/常用卡片，后大历史。**

1. 在 Obsidian 中，挑选3–5 个在研项目 + 1 个 SOP，直接复制原 Markdown到新 Graph 对应目录。
1. 校验：页首 YAML frontmatter → 在 Logseq 会显示为页属性；有不映射的字段就手动转成 key:: value。
1. 图片/附件：把相关 assets/ 一并拷贝；若是 ![[...]]/相对路径，Logseq 可识别。
1. 块引用不等价：只迁“关键块”，必要时改为页面引用或直接展开为段落。
1. 每迁完一页，补上属性（type/status/owner/due），并在关联项目页用 related:: 互链。


# 7）同步方案（先选其一，越简单越好）

- 方案A｜iCloud/OneDrive/Dropbox：把 Graph 放在云盘目录，多端同一文件夹即可；手机端从“文件”打开。
- 方案B｜Syncthing：内网/跨设备自由同步，适合隐私和大体量。
- 方案C｜Git（进阶）：在 Graph 根目录初始化 Git，定期 commit；适合版本管理与回滚。


# 8）飞书协作的“最小闭环”

- 输出需要对外可见的内容（会议纪要/周报）→ 复制 Logseq 页面正文到飞书文档（保持外链/图片）。
- 在飞书文档页尾加一行：source:: [[Logseq页面名]]（便于回链定位）。
- 若需要半自动化，再评估 API/脚本，先不复杂化。


# 9）Daily / Weekly 例行（写在你自己的《模板-周复盘》中）

**Daily（≤10 分钟）**

1. Journals 顶部查看“今日任务”查询块
1. 写 1 句“金句” + 1 个“下一步行动”
1. 收件箱清空（Inbox → 归档到 Projects/Areas/SOP）

**Weekly（周五/周日）**

1. 用《模板-周复盘》产出一页
1. 更新 3 个核心 KPI（TAT/备件周转/满意度）
1. 选择下周 Big 3并写成 NOW 任务


# 10）Definition of Done（完成判定）

-  8 个核心页面已创建并可导航
-  Journals 能自动聚合“今日任务”
-  至少 3 个项目页落地，且每页 ≥1 个 NOW
-  迁移 ≥1 个 SOP 与 ≥2 个常用卡片，属性齐全
-  本周内完成一次《周复盘》并产出“下周 Big 3”


# 11）给你的一组“首批可落地页面”建议（直接建）

- Project-Logseq试点-2025-09（本项目）
- Project-中部服务中心提速-武汉（结合你地域目标）
- Project-备件供给模式切换-评估落地
- Area-售后服务中心管理（CN/NA）
- Area-备件供应链
- Area-客户体验与呼叫中心
- SOP-备件周转计算口径与阈值
- SOP-客诉闭环与7天回访
- Reference-Obsidian↔Logseq差异速查
- Metrics-本月关键指标面板


## 简短术语中英对照

- 块 Block｜属性 Properties｜模板 Template｜查询 Query
- 领域 Area｜项目 Project｜决策 Decision｜指标 Metrics/KPI
- 日记 Journals｜仪表盘 Dashboard｜同步 Sync


需要我把**上述 8 个页面 + 3 个 Area 壳页 + 3 个项目页**打成**一套可直接导入的 .md 模板包**吗？我可以一次性给你可复制的文件树与内容，你直接放进 `Templates/` 与对应目录即可使用。

## Contents

- [[ChatGPT结合logseq 搭建体系]]
- [[“手机 ↔ 电脑 同步 Logseq”实操指南]]
- [[健康领域]]
