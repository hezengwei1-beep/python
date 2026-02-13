---
feishu_doc_id: QdZWdshRHoz3h3xqhlRcIZFWnch
feishu_node_token: Rvp4wbpSXiMkkikHrOfco58snTd
synced_at: '2026-02-10 00:23:33'
title: Logseq x OmniFocus
feishu_path: 0 Inbox（临时收集）/【OmniFocus】搭建个人管理体系/Logseq x OmniFocus.md
tags:
- inbox
- OmniFocus】搭建个人管理体系
---

下面给你一整套 **Logseq 知识卡片体系**（可直接粘贴到 Logseq）。
 目标：把“**OmniFocus + ChatGPT‑5 Pro + NotePlan + Apple 生态**”方案，拆解为**页面（pages）+ 模板（templates）+ 闪卡（flashcards）**，用于**学习—执行—回顾**的闭环。


# 体系索引（入口页）

```plaintext
title:: 📚体系/OmniFocus（索引）
tags:: #体系 #OmniFocus #GTD #OKR
owner:: [[何增伟]]
updated:: <% today %>

- 总览
  - [[OmniFocus/概念/三日期（Planned·Defer·Due）]]
  - [[OmniFocus/概念/互斥标签（Mutually-Exclusive Tags）]]
  - [[OmniFocus/视图/Today Focus 3]]
  - [[OmniFocus/视图/Deep Work 90]]
  - [[流程/日-周-月 回顾运行手册]]
  - [[集成/ChatGPT 提示词库（TaskPaper·周回顾）]]
  - [[集成/NotePlan 联动]]
  - [[集成/Apple 生态（Shortcuts·Focus·Health·Mail Drop）]]
  - [[自动化/Omni Automation 脚本库]]
  - [[项目/AI智能客服上线（2025Q4）]]
  - [[项目/备件供应模式切换（2025Q4）]]
  - [[项目/客诉与口碑提升（2025Q4）]]
  - [[习惯/健康与减脂（每日打卡）]]
  - [[习惯/英语学习（500词+口语15m）]]
  - [[财务/现金流项目（100万净流入）]]
- 术语速查
  - [[术语表/中英对照（OmniFocus·GTD·OKR·NotePlan·Apple）]]
- 模板
  - [[🧩Templates]]
- 快速开始
  - [[Checklist/7天落地清单]]
  - [[Checklist/每日-每周-每月 例行清单]]
```


1. 术语表（中英对照）

```plaintext
title:: 术语表/中英对照（OmniFocus·GTD·OKR·NotePlan·Apple）
tags:: #术语 #OmniFocus #NotePlan #Apple #ChatGPT

- 三日期字段
  - Planned（计划日期）:: 我打算何时做
  - Defer（开始/可见日期）:: 何时开始出现/可执行
  - Due（截止日期）:: 硬死线/错过有后果
- 标签
  - Mutually-Exclusive Tags（互斥标签）:: 在同组内仅能选其一（如 P1/P2/P3）
- 视图
  - Perspective（视图）:: 自定义筛选/排序/分组视图
  - Forecast（预测视图）:: 以日历视图管理 Planned/Defer/Due
- 其他
  - TaskPaper:: 纯文本项目/任务格式，可一键导入 OmniFocus
  - Shortcuts（快捷指令）:: iOS/iPadOS/macOS 自动化
  - Omni Automation:: OmniFocus 内置 JS 自动化
  - Mail Drop:: 邮件转任务的专属收件地址
  - SRS（Spaced Repetition）:: 间隔重复（Logseq 闪卡）
```


1. 概念卡｜三日期（Planned·Defer·Due）

```plaintext
title:: OmniFocus/概念/三日期（Planned·Defer·Due）
tags:: #概念 #OmniFocus
principle:: Due 只给硬死线；Planned 管“打算做哪天”；Defer 管“从何时开始可见”

- 为什么
  - 避免“把想做日当成截止日”导致全局红字焦虑
- 如何用
  - 日排程：在 Forecast 里将任务**拖到某天**＝设为 Planned
  - 可见性：用 Defer 控制任务何时出现（避免任务海）
  - 硬约束：只有法定/对外承诺/miss有后果的设 Due
- 执行手势
  - Forecast 拖拽：⌘ 改 Due，⌥ 改 Defer，⇧ 改 Planned
- 规则卡（SRS）
  - Q:: Planned/Defer/Due 的职责边界？
  - A:: Planned=计划做，Defer=开始可见，Due=硬死线。
  - card:: true
```


1. 概念卡｜互斥标签（P1·P2·P3 / 精力·时段）

```plaintext
title:: OmniFocus/概念/互斥标签（Mutually-Exclusive Tags）
tags:: #概念 #标签 #OmniFocus
goal:: 让选择更快，避免“多重优先级”

- 分组建议（设为互斥）
  - 优先级:: P1｜P2｜P3
  - 精力:: 高｜中｜低
  - 时段:: AM｜PM｜Evening
- 非互斥标签（可多选）
  - 时长:: ≤10m｜25m｜50m｜90m
  - 场景:: 电脑｜在家｜现场｜出差｜电话
  - 议程:: Boss｜Anthony｜Brittany｜供应商A｜甲方GM
  - Waiting For、Region（中国/北美/仓库…）
- 操作
  - 在 Tag 组上勾选「Mutually Exclusive」
- 规则卡（SRS）
  - Q:: 哪三组标签必须互斥？
  - A:: 优先级、精力、时段。
  - card:: true
```


1. 视图卡｜Today Focus 3

```plaintext
title:: OmniFocus/视图/Today Focus 3
tags:: #视图 #执行 #OmniFocus
purpose:: 只看“今天最重要的三件事”

- 过滤逻辑
  - 可用 + (P1 或 Flagged) + (Planned=今天 或 Due=今天)
- 排序
  - 先 Due 再 Planned；分组按 Project
- 使用法
  - 早上选定 3 件 → 设 Planned=今天 → 标记 Flag（可选）
  - 晚上：未完成要么改 Planned/Defer，要么删/进 Someday
- 规则卡（SRS）
  - Q:: Today Focus 3 的入选条件是什么？
  - A:: 可用且 P1/Flag，并且 Planned=今天或 Due=今天。
  - card:: true
```


1. 视图卡｜Deep Work 90 & Quick Wins

```plaintext
title:: OmniFocus/视图/Deep Work 90 & Quick Wins
tags:: #视图 #深度工作 #效率
- Deep Work 90
  - 过滤:: 可用 + 时长=90m + 精力=高
  - 使用:: 上午 1 块 90m（开「专注模式」自动跳转此视图）
- Quick Wins
  - 过滤:: 可用 + 时长≤10m
  - 使用:: 中午/会前 30m 批处理
- 规则卡（SRS）
  - Q:: 深度工作与快赢各自的筛选条件？
  - A:: 90m+高精力；≤10m。
  - card:: true
```


1. 流程卡｜日-周-月 回顾运行手册

```plaintext
title:: 流程/日-周-月 回顾运行手册
tags:: #流程 #回顾 #执行

- 每日 AM（15m）
  - 清空 Inbox → 生成 Today Focus 3 → 在日历画 90m & 50m 深度块
- 每日 PM（10m）
  - 回收未完成：改 Planned/Defer 或 删/入 Someday
  - 健康打卡：体重/HRV；英语打卡
- 每周（45–60m，建议周五 16:30）
  - 清空 Waiting/Agenda；检查 14 天内 Due/Planned
  - 关键项目：每项一句（进展/阻碍/下一步）
  - 生成下周 Today Focus 3 候选；标记已评审
- 每月/季度
  - 月：KR（体重/英语时长/净现金流/NPS/二返率）
  - 季：项目组合再平衡、Review 频率调整
```


1. 集成卡｜ChatGPT 提示词库（TaskPaper·周回顾）

```plaintext
title:: 集成/ChatGPT 提示词库（TaskPaper·周回顾）
tags:: #ChatGPT #提示词 #TaskPaper

- 任务提取器（会议/想法 → TaskPaper）
  - 角色:: OmniFocus 助手
  - 输出:: 仅 TaskPaper，含 @tags()、@defer()、@due()、@repeat-rule()；给出互斥标签建议
- 项目生成器（OKR → 项目）
  - 输入:: 目标+KR+时间窗
  - 输出:: Sequential/Parallel 结构、里程碑、风险/前置、Review 频率（TaskPaper）
- 周回顾 Co-Pilot
  - 提问:: 本周 3 完成/3 未完成/3 阻碍
  - 输出:: 下周 Planned 建议+延期清单+两段《周报摘要》（老板/团队）
- URL 快速添加（含 Planned）
  - 模式:: `omnifocus:///add?...&planned=YYYY-MM-DD`
```


1. 集成卡｜NotePlan 联动

```plaintext
title:: 集成/NotePlan 联动
tags:: #NotePlan #联动 #时间盒

- 角色分工
  - NotePlan:: 计划-日志-时间盒；逐日记录与复盘
  - OmniFocus:: 承诺-执行-回顾；任务与项目的中枢
- 写入当日日记（x-callback-url）
  - 示例:: `noteplan://x-callback-url/addText?noteDate=today&text=<URLENCODED>&mode=append`
- 用法
  - 每日上午：从 OF 读 Today 任务 → 生成 Markdown → 追加到 NotePlan 当日
```


1. 集成卡｜Apple 生态（Shortcuts·Focus·Health·Mail Drop）

```plaintext
title:: 集成/Apple 生态（Shortcuts·Focus·Health·Mail Drop）
tags:: #Apple #Shortcuts #Health #MailDrop

- Shortcuts（三条必备）
  - 快速收集到 Inbox（Add Item；默认标签 P2/≤10m 可选）
  - 剪贴板→项目（TaskPaper 导入）
  - 今日清单→NotePlan（日记化）
- 专注模式（Focus）
  - 开启“工作/深度工作”时，自动打开 `omnifocus:///perspective/Deep%20Work%2090`
- 健康打卡（Health）
  - 读取/记录 体重/HRV → 写入 OF 备注；周末汇总
- Mail Drop
  - 关键邮件转任务（主题=任务名；正文/附件进备注）
```


1. 自动化卡｜Omni Automation 脚本库

```plaintext
title:: 自动化/Omni Automation 脚本库
tags:: #OmniAutomation #脚本 #OmniFocus

- 为“事业运营”下所有项目设 Review=每周
  - code::
    - (() => {
        const target = flattenedFolders.byName("事业运营");
        if (!target) return;
        target.projects.forEach(p => {
          const ri = p.reviewInterval || new Project.ReviewInterval();
          ri.unit = "weeks"; ri.amount = 1;
          p.reviewInterval = ri;
        });
      })();
- 批量给所选任务加 P1/AM/高精力（三标签）
  - code::
    - (() => {
        const t1 = flattenedTags.byName("P1");
        const t2 = flattenedTags.byName("AM");
        const t3 = flattenedTags.byName("Energy-高");
        selection.tasks.forEach(t => { t.addTag(t1); t.addTag(t2); t.addTag(t3); });
      })();
```


1. 项目卡｜AI智能客服上线（2025Q4）

```plaintext
title:: 项目/AI智能客服上线（2025Q4）
tags:: #项目 #AI客服 #KR-Finance #并行
review:: weekly
owner:: [[何增伟]]
context:: 计费基于按点击/按消息；需兼顾 SLA/成本/满意度

- 目标（Goals）
  - MVP 上线并稳定服务；计费与风控可控；满意度/NPS 达标
- 范围（Scope）
  - 话术语料库、SLA、风控与计费、监控看板、试运行与复盘
- 里程碑（Milestones）
  - v1 SLA/KPI → 试运行 1 周 → 复盘 → 上线
- 行动（建议 TaskPaper 粘入 OmniFocus）
  - 定义 SLA 与 KPI（响应时延/一次解答率） @P1 @Energy-高 @AM
  - 计费与风控（按点击/按消息） @P1
  - 话术语料库组装（高频FAQ/负评场景） @P2
  - 小流量试运行 & 看板搭建 @P1
  - 复盘：成本/满意度/召回率 @P1
- 风险/前置（Risks/Prereqs）
  - 隐私合规、客服人工兜底、计费风控阈值、灰度监控
- 复盘字段（Logseq）
  - weekly‑summary:: 
  - blockers:: 
  - next‑step:: 
```


1. 项目卡｜备件供应模式切换（2025Q4）

```plaintext
title:: 项目/备件供应模式切换（2025Q4）
tags:: #项目 #备件 #供应链 #并行
review:: weekly

- 目标
  - 从“拨备”转“采购”，以折旧率与保有量驱动资金与库存周转
- 关键工作
  - 资金拨付机制（甲→乙）；折旧率表与备件池规模
  - 采购/账务（ERP 对账）；良/不良判定一致；仓网与 SLA
- 行动（导入 OF 建议）
  - 折旧率与拨付机制确认 @P1 @Agenda-Boss
  - 采购与账务流程对齐（ERP/对账） @P1
  - 良/不良判定一致（点亮/亮线标准） @P1 @Agenda-Anthony
  - 仓网与 SLA（无锡/广州/北京/成都） @P2
- 指标
  - 备件周转天数、缺件率、一次修复率、资金占用
```


1. 项目卡｜客诉与口碑提升（2025Q4）

```plaintext
title:: 项目/客诉与口碑提升（2025Q4）
tags:: #项目 #NPS #质量 #并行
review:: weekly

- 目标
  - 二返率下降，负评率下降，NPS 提升
- 行动
  - 二返聚集分析（机型×部件×7–14天） @P1
  - FMEA 复核 & 替代 BOM 验证 @P1
  - SOP 再训（Anthony→Brittany） @P1 @Agenda-Anthony
- 看板字段
  - weekly‑batch‑defect:: 
  - nps‑delta:: 
  - actions‑closed:: 
```


1. 习惯卡｜健康与减脂（每日打卡）

```plaintext
title:: 习惯/健康与减脂（每日打卡）
tags:: #习惯 #健康 #减脂 #重复
schedule:: 早餐 08:00（周末10:00）｜午餐 12:00｜晚餐 18:00｜体重/HRV 22:30

- 打卡项（由 Shortcuts 从 Health 读数写入备注）
  - 体重（kg）:: 
  - HRV（ms）:: 
  - 当日热量/蛋白 :: 
  - 训练（力量/有氧）::
- 规则卡（SRS）
  - Q:: 餐点与打卡时间？
  - A:: 工作日 8/12/18；周末 10/12/18；体重/HRV 22:30。
  - card:: true
```


1. 习惯卡｜英语学习（500词+口语15m）

```plaintext
title:: 习惯/英语学习（500词+口语15m）
tags:: #习惯 #英语 #SRS #重复

- 每日例行
  - 500词精读（AM）:: 记录词表与例句
  - 口语15m（晚间）:: 跟读+录音复听
- 数据字段
  - 阅读分钟:: 
  - 生词量:: 
  - 口语打卡:: 
```


1. 财务卡｜现金流项目（100万净流入）

```plaintext
title:: 财务/现金流项目（100万净流入）
tags:: #财务 #现金流 #项目化
- 四段法
  - 研究 → 决策 → 执行 → 复盘（每段一到两件最关键行动）
- 记录字段
  - inflow‑mtm:: 
  - decision‑log:: 
  - risk‑notes:: 
```


1. 模板库（Templates）——一键复用

```plaintext
title:: 🧩Templates
tags:: #模板 #Template #可复用

- template:: 项目页（Project Page）
  - title:: <% current page %>
  - owner:: [[何增伟]]
  - review:: weekly
  - area:: [[事业运营]] / [[个人成长]] / [[健康与减脂]] / [[家庭与财务]]
  - goals:: 
  - scope:: 
  - milestones:: 
  - actions:: （把下方 TaskPaper 粘入 OmniFocus）
  - risks:: 
  - metrics:: 
  - weekly‑summary:: 
  - blockers:: 
  - next‑step:: 

- template:: 周回顾（Weekly Review）
  - 时间:: <% today %> 16:30
  - ✅ 本周完成（3）
  - ⛔ 未完成（3）
  - 🧱 阻碍（3）
  - 🔜 下周 Today Focus 3 候选
  - 🧾 老板版周报（3–5行）
  - 👥 团队版周报（3–5行）

- template:: 每日日志（Daily Log）
  - 日期:: <% today %>
  - Today Focus 3::
  - Deep Work 90::
  - Quick Wins（≤10m 批处理）::
  - 复盘（金句+1）::
  - 健康/英语 打卡::
```


1. 闪卡合集（SRS，10题速记）

```plaintext
title:: 闪卡/OmniFocus 核心十题
tags:: #闪卡 #SRS #OmniFocus

- Q:: Planned/Defer/Due 分别用于什么？
  A:: Planned=计划做；Defer=开始可见；Due=硬死线。 
  card:: true
- Q:: 哪三组标签必须“互斥”？
  A:: 优先级、精力、时段。 
  card:: true
- Q:: Today Focus 3 的筛选逻辑？
  A:: 可用 +（P1/Flag）+（Planned=今天 或 Due=今天）。
  card:: true
- Q:: 深度工作视图如何筛选？
  A:: 时长=90m + 精力=高。 
  card:: true
- Q:: 快赢清单的筛选？
  A:: 时长≤10m。 
  card:: true
- Q:: 每日 AM 的三件事？
  A:: 清空 Inbox、选 Today Focus 3、画 90m/50m 时间盒。 
  card:: true
- Q:: 每周回顾四步？
  A:: 清 Waiting/Agenda；查 14天内 Due/Planned；关键项目一句话；生成下周 Focus 3。 
  card:: true
- Q:: 会议只产出哪三类动作？
  A:: 我做（Action）/别人做（Waiting）/一起聊（Agenda‑某人）。 
  card:: true
- Q:: Mail Drop 的用途？
  A:: 邮件→任务，主题=任务名，正文/附件进备注。 
  card:: true
- Q:: NotePlan 与 OmniFocus 的分工？
  A:: NotePlan：计划/日记/时间盒；OmniFocus：承诺/执行/回顾。 
  card:: true
```


1. Checklist｜7天落地清单（执行页）

```plaintext
title:: Checklist/7天落地清单
tags:: #Checklist #落地 #执行

- Day1：升级到 OF 4.7；建立互斥标签（优先级/精力/时段）
- Day2：创建视图（Today/Deep Work/Quick Wins/Agenda/Ops）；Forecast 勾选显示 Planned
- Day3：导入 5 个关键项目的 TaskPaper；本周逐项设 Planned
- Day4：装 3 条 Shortcuts（收集、TaskPaper导入、Today→NotePlan）
- Day5：启用 Mail Drop；转入 3 封关键邮件并澄清
- Day6：完成一轮 Weekly Review（45–60m）
- Day7：健康/英语/亲子/现金流重复项设置“自动跳过/重复直到…”
```


1. Checklist｜每日-每周-每月 例行清单

```plaintext
title:: Checklist/每日-每周-每月 例行清单
tags:: #Checklist #例行

- 每日 AM（15m）:: Inbox 清空 → Today Focus 3 → 90m/50m 深度块
- 每日 PM（10m）:: 改 Planned/Defer 或 删/Someday；健康/英语打卡
- 每周（45–60m）:: Waiting/Agenda 清空；查 14天；关键项目一句话；生成下周 Focus3
- 每月:: KR 回顾（体重/英语时长/净现金流/NPS/二返率）
- 每季:: 组合再平衡；Review 频率调整
```


1. 参考片段｜TaskPaper 模板（可复制到 OmniFocus）

```plaintext
title:: 片段/TaskPaper 模板（导入 OmniFocus）
tags:: #TaskPaper #片段

- 事业运营:
    - AI智能客服上线 @parallel @review-weekly
        - 定义SLA与KPI(响应时延/一次解答率) @tags(P1, Energy-高, AM) @defer(2025-09-15)
        - 计费与风控(按点击/按消息) @tags(P1) @defer(2025-09-16)
        - 话术语料库组装(高频FAQ/负评场景) @tags(P2, Energy-中)
        - 小流量试运行&看板 @tags(P1) @defer(2025-09-20)
        - 复盘: 成本/满意度/召回率 @tags(P1)
    - 备件供应模式切换 @parallel @review-weekly
        - 折旧率与拨付机制确认(甲→乙) @tags(P1, Agenda-Boss)
        - 采购与账务流程对齐(ERP/对账) @tags(P1)
        - 良/不良判定统一(点亮/亮线标准) @tags(P1, Agenda-Anthony)
        - 仓网与SLA(无锡/广州/北京/成都) @tags(P2)
    - 客诉与口碑提升 @parallel @review-weekly
        - 二返聚集分析(机型×部件×7–14天) @tags(P1)
        - FMEA复核 & 替代BOM验证 @tags(P1)
        - SOP再训(Anthony→Brittany) @tags(P1, Agenda-Anthony)

- 个人成长:
    - 英语学习 @parallel @review-weekly
        - 每日500词精读 @repeat-rule(FREQ=DAILY;INTERVAL=1) @defer(08:00)
        - 口语15m(跟读+录音复听) @repeat-rule(FREQ=DAILY;INTERVAL=1) @defer(20:30)

- 健康与减脂:
    - 每日健康打卡 @single-action @review-weekly
        - 早餐(工作日08:00/周末10:00) @repeat-rule(FREQ=DAILY;INTERVAL=1) @defer(08:00)
        - 午餐(12:00) @repeat-rule(FREQ=DAILY;INTERVAL=1) @defer(12:00)
        - 晚餐(18:00) @repeat-rule(FREQ=DAILY;INTERVAL=1) @defer(18:00)
        - 体重/HRV记录 @repeat-rule(FREQ=DAILY;INTERVAL=1) @defer(22:30)
```


1. 常见误区卡（纠偏）

```plaintext
title:: 误区/常见与纠偏
tags:: #误区 #纠偏 #习惯

- 把 Planned 当 Due → 红字焦虑
  - 纠偏:: Due 仅硬死线；日排程用 Planned；可见性用 Defer
- 标签越多越好 → 决策疲劳
  - 纠偏:: 优先/精力/时段 3 组互斥；其他尽量稀疏
- 重复任务堆积 → 挫败感
  - 纠偏:: 打开“自动跳过/重复直到某日”，错过不追罚
```


### 建议下一步（1 分钟起步）

- 在 Logseq 新建页面并粘贴 《📚体系/OmniFocus（索引）》；
- 然后依次粘贴 《🧩Templates》 与 《闪卡/OmniFocus 核心十题》；
- 最后把三大在做项目页（AI 客服、备件模式、口碑）落地为 项目页（模板），每周用 周回顾模板填一次。

需要的话，我可以把你目前在 OmniFocus 里的**真实项目与标签**导出为**一页 Logseq“状态盘点”卡**（仅摘要不含隐私细节），方便你在 Logseq 中持续复盘与校准。