---
feishu_doc_id: E5L6d6nEaoGN2wxDjTwcyC6Pn3g
feishu_node_token: TZKmwIWc2iItTvkl4hMcRrFunub
synced_at: '2026-02-10 00:23:32'
title: 进阶提问-PRO模型
feishu_path: 0 Inbox（临时收集）/【OmniFocus】搭建个人管理体系/进阶提问-PRO模型.md
tags:
- inbox
- OmniFocus】搭建个人管理体系
---

下面是**基于 OmniFocus 4.7 + ChatGPT‑5 Pro + NotePlan + Apple 生态**的升级版方案。
 目标：让你**彻底掌控个人时间管理与目标管理**，覆盖捕捉→澄清→计划→执行→回顾的全流程，并贴合你过去三个月的项目与习惯（AI客服上线、备件模式切换、客诉口碑、健康/英语、现金流等）。


## A. 本次关键升级（基于 OmniFocus 4.7）

1. 引入“计划日期（Planned Date）”：专门用于“打算在某天做”，不影响可用性与硬约束；与 Defer/Due 分离，计划更清晰。并支持在 Forecast 里直接拖拽设置（⌘/⌥/⇧分别修改 Due/Defer/Planned），以及在设置里将“Planned”纳入角标统计。(The Omni Group)
1. 互斥标签（Mutually‑Exclusive Tags）：比如优先级 P1/P2/P3、精力 高/中/低、时段 早/午/晚放到同一组，只能选其一，切换时自动替换，避免“多重优先级”。(The Omni Group)
1. 重复项升级：支持“重复直到某日期/重复 N 次”“自动跳过到下一次（Automatic Catch Up）”，适合“体重/HRV 打卡、英语练习”等。(The Omni Group)


## B. 信息架构（Folders / Projects / Tags）——升级为“互斥标签驱动”

**Folders（保持你现有结构）**

- 事业运营｜项目制｜个人成长｜健康与减脂｜家庭与财务｜Someday

**Projects（示例）**

- AI 智能客服上线（顺序）｜备件供应模式切换（并行）｜客诉与口碑（并行）｜英语学习（并行）｜现金流项目（并行）等。

**Tags（重构为以下分组，并设为互斥组）**

- 优先级（Priority）{P1｜P2｜P3} → 互斥
- 精力（Energy）{高｜中｜低} → 互斥
- 时段（Time of Day）{AM｜PM｜Evening} → 互斥
- 时长（Time Budget）{≤10m｜25m｜50m｜90m}（非互斥）
- 场景（Context）{电脑｜在家｜现场｜出差｜电话}（非互斥）
- 议程（Agenda）{Boss｜Anthony｜Brittany｜供应商A｜甲方GM}（非互斥）
- Waiting For（非互斥）
- 地区（Region）{中国｜北美｜仓-无锡/广州/北京/成都}（可非互斥）


## C. 视图（Perspectives）与 Forecast（日历联动）

**核心思路**：

- 计划（Planned）= 我打算何时做；开始（Defer）= 何时可见；截止（Due）= 真正最后期限。Due 只给“错过有后果”的事项。(The Omni Group User Forums)

**推荐自定义视图（Pro）**：

1. Today Focus 3：过滤 可用 + (P1 或 标记 Flagged) + (Planned=今天 或 Due=今天)；按 Due→Planned 排序，组按 项目。(Omni Group Support)
1. Deep Work 90：可用 + 时长=90m + 精力=高；组按 项目。(Omni Group Support)
1. Quick Wins：可用 + 时长≤10m。(Omni Group Support)
1. Agenda‑Boss/Anthony…：可用 + 标签=对应人物。(Omni Group Support)
1. Ops Control（运营控制）：文件夹=事业运营 + 可用，排序 Due→Planned。(Omni Group Support)

**Forecast 用法**

- 将任务拖到具体日期设置 Planned/Defer/Due（⌘=Due，⌥=Defer，⇧=Planned），顺手安排本周容量。(Learn OmniFocus)
- 设置角标统计含 Planned，保持“今日盘子可视化”。(Omni Group Support)


## D. 捕捉→澄清→计划→执行→回顾（日/周/月节奏）

**日（AM 15m）**

- 清理 Inbox → 生成 Today Focus 3；为三件事设置 Planned=今天。
- 在日历画 1×90m 深度块（上午）、1×50m 深度块（下午）。

**日（PM 10m）**

- 收尾回收：未完成要么 延期（Planned 改日期/Defer），要么删/入 Someday。
- 写 3 行复盘（金句+1），健康打卡（体重/HRV 记录）。

**周（45–60m，周五 16:30 建议）**

- Waiting / Agenda 清空；检查 14 天内到期/计划项；关键项目每项一句（进展/阻碍/下一步）；
- 重排下周 Planned，生成下周的 Today Focus 3 候选；标记已评审。(Omni Group Support)

**月/季**

- 月：KR 指标（体重/围度、英语时长、净现金流、NPS/二返率）。
- 季：项目组合再平衡，Review 频率微调（Omni Automation 可批量设定 reviewInterval）。(Omni Automation)


## E. ChatGPT‑5 Pro 协同（零代码 + 低代码）

1. 任务提取器（会议/想法 → TaskPaper）
1. OKR → 项目生成器
1. 周回顾 Co‑Pilot
1. URL 快捷添加（含 Planned）


## F. NotePlan 融合（我理解你所说的“NOTPLAN”即 NotePlan；如另有所指，再告诉我）

**定位**：NotePlan 作为“**计划‑日志‑日记**”枢纽；OmniFocus 作为“**承诺‑执行**”中枢。

- 每日自动生成“Day Note”，在同一界面做 Time Blocking（时间盒），并可把任务转成日历块。(NotePlan)
- 用 x‑callback‑url 把 Today 任务清单写进当天日记：

```plaintext
noteplan://x-callback-url/addText?noteDate=today&text=...（需URL编码）&mode=append
```

用 `/openNote`/`/openView` 在特定页面间跳转。([NotePlan](https%3A%2F%2Fhelp.noteplan.co%2Farticle%2F49-x-callback-url-scheme))


## G. Apple 生态协同（Shortcuts / Focus / Health）

1. 快捷指令：一键“今日清单 → NotePlan”
1. 专注模式（Focus）联动
1. 健康打卡自动化
1. 邮件 → OmniFocus


## H. 执行规则（强约束）

- Due 只给硬死线；想完成的日期用 Planned，可见性用 Defer。(Learn OmniFocus)
- 每日仅 P1×3（Today Focus 3），Deep Work 同时仅 1 个。
- 未完成要么改 Planned、要么Defer，否则删/进 Someday。
- 长文档放 Feishu/Obsidian，在任务里只放链接。
- 会议输出三类：我做（Action）/别人做（Waiting）/一起聊（Agenda‑某人）。


## I. 针对你项目的“可拷贝” TaskPaper（4.7 友好版）

```plaintext
# 事业运营:
- AI智能客服上线 @parallel @review-weekly
    - 定义SLA与KPI(响应时延/一次解答率) @tags(P1, Energy-高, AM) @defer(2025-09-15)
    - 计费与风控(按点击/按消息) @tags(P1) @defer(2025-09-16)
    - 话术语料库组装(高频FAQ/负评场景) @tags(P2, Energy-中)
    - 小流量试运行&看板 @tags(P1) @defer(2025-09-20)
    - 复盘: 成本/满意度/召回率 @tags(P1)

- 备件供应模式切换 @parallel @review-weekly
    - 资金拨付机制(甲→乙) @tags(P1, Agenda-Boss)
    - 折旧率表&备件池规模 @tags(P1)
    - 采购/账务(ERP对账) @tags(P1)
    - 良/不良判定一致(点亮/亮线标准) @tags(P1, Agenda-Anthony)
    - 仓网SLA(无锡/广州/北京/成都) @tags(P2)

- 客诉与口碑提升 @parallel @review-weekly
    - 二返聚集分析(机型×部件×7–14天) @tags(P1)
    - FMEA复核 & 替代BOM验证 @tags(P1)
    - SOP再训(Anthony→Brittany) @tags(P1, Agenda-Anthony)

# 个人成长:
- 英语学习 @parallel @review-weekly
    - 每日500词精读 @repeat-rule(FREQ=DAILY;INTERVAL=1) @defer(08:00)
    - 口语15m(跟读+录音复听) @repeat-rule(FREQ=DAILY;INTERVAL=1) @defer(20:30)

- AI技巧 @parallel @review-weekly
    - 每日Prompt练习1条 @repeat-rule(FREQ=DAILY;INTERVAL=1) @defer(21:00)

# 健康与减脂:
- 每日健康打卡 @single-action @review-weekly
    - 早餐(工作日08:00/周末10:00) @repeat-rule(FREQ=DAILY;INTERVAL=1) @defer(08:00)
    - 午餐(12:00) @repeat-rule(FREQ=DAILY;INTERVAL=1) @defer(12:00)
    - 晚餐(18:00) @repeat-rule(FREQ=DAILY;INTERVAL=1) @defer(18:00)
    - 体重/HRV记录 @repeat-rule(FREQ=DAILY;INTERVAL=1) @defer(22:30)

# 家庭与财务:
- 家庭沟通&亲子 @parallel @review-weekly
    - 每晚亲子阅读15m @repeat-rule(FREQ=DAILY;INTERVAL=1) @defer(21:30)
- 现金流项目 @parallel @review-weekly
    - 资产配置研究(美股/港股/现金) @tags(P2)
    - 高流转项目调研(退换/翻新/转售) @tags(P1)
```


## J. 自动化清单（6 条最有用）

1. 快速收集到 Inbox（Shortcuts：Add Item，不指定项目即入 Inbox）。(Omni Group Support)
1. 剪贴板→项目（TaskPaper）（Shortcuts：Add TaskPaper → OmniFocus 创建）。(Omni Group Support)
1. 一键生成“今日清单”到 NotePlan（见 G‑1 动作串，调用 /addText）。(NotePlan)
1. Focus 开启→打开 Deep Work 90 视图（Shortcuts 个人自动化：当开启 Focus 时→打开 omnifocus:///perspective/...）。(Apple Support)
1. 健康数据打卡（Shortcuts：查找/记录健康样本→写入 OF 备注或创建任务；亦可直接用 Siri 查询部分指标）。(Intervals.icu Forum)
1. 邮件直达 Inbox（Mail Drop）（对外提供一次性地址，必要时更换）。(Omni Group Support)


## K. 借鉴达人实践（融入你的体系）

- Due 要克制、Defer/Planned 才是日常排程（MacSparky/Tim Stringer 等长期主张；4.7 引入 Planned 正是为解决“想做日”与“硬期限”冲突）。(MacSparky University)
- 自定义视图是效率倍增器（把你不需要看的全部隐藏，只看“今天/深度/议程/等待中”等）。(Omni Group Support)
- 以 Review 保持系统可信度（周周有人审，月月有复盘；必要时批量设 reviewInterval）。(Omni Automation)


## L. 7 天落地计划（不啰嗦，按表执行）

- Day 1：升级到 OF 4.7（如需迁移数据库，按向导走），创建互斥标签组（Priority、Energy、Time‑of‑Day）。(Omni Group Support)
- Day 2：建立上文所有自定义视图；开启 Forecast 显示 Planned，勾上角标。(Omni Group Support)
- Day 3：把 5 个关键项目导入 TaskPaper 模板；为本周每项打 Planned（Forecast 拖拽）。(Learn OmniFocus)
- Day 4：装好 3 条快捷指令（收集、TaskPaper、今日清单→NotePlan）；测试 x‑callback。(Omni Group Support)
- Day 5：开启 Mail Drop；把 3 封关键邮件转入并澄清。(Omni Group Support)
- Day 6：做一次完整 Weekly Review（45–60m）。(Omni Group Support)
- Day 7：把健康/英语/亲子/现金流重复任务的重复限制/自动跳过配置完毕。(The Omni Group)


## M. 常见误区与修正

- 误区：把“想做日”设成 Due，导致红字焦虑。
修正：用 Planned 表达“计划做”，Due 仅硬死线。(The Omni Group)
- 误区：标签越多越好。
修正：对“优先/精力/时段”用互斥标签，其余保持稀疏，避免选择疲劳。(The Omni Group)
- 误区：错过重复任务就堆积。
修正：启用 Automatic Catch Up 或限制重复次数。(The Omni Group)


## N. 进阶：Omni Automation 两段实用脚本（Mac/iPad 均可）

1. 为“事业运营”文件夹下所有项目设 Review=每周

```plaintext
(() => {
  const target = flattenedFolders.byName("事业运营");
  if (!target) return;
  target.projects.forEach(p => {
    const ri = p.reviewInterval || new Project.ReviewInterval();
    ri.unit = "weeks"; ri.amount = 1;
    p.reviewInterval = ri;
  });
})();
```

（`Project.reviewInterval` 为官方属性，支持读写；亦可设置 `nextReviewDate`。）([Omni Automation](https%3A%2F%2Fomni-automation.com%2Fomnifocus%2Fproject.html%3Futm_source%3Dchatgpt.com))

1. 把当前选中任务批量加“P1/AM/高精力”三标签（示例）

```plaintext
(() => {
  const t1 = flattenedTags.byName("P1");
  const t2 = flattenedTags.byName("AM");
  const t3 = flattenedTags.byName("Energy-高");
  selection.tasks.forEach(t => { t.addTag(t1); t.addTag(t2); t.addTag(t3); });
})();
```


## O. 你的个性化绑定（贴合你现状）

- 健康与减脂：三餐/打卡已设重复；用 Shortcuts 从 Health 取体重/HRV 写入 Note 字段，周日总览。(Intervals.icu Forum)
- 英语：每日 500 词与 15 分钟口语，作为自动跳过的重复任务，错过不会堆积。(The Omni Group)
- 事业运营三件套（AI 客服、备件模式、口碑）：均为并行/周回顾；Agenda‑Boss/Anthony 串联会议推进；Forecast 每周拖拽 Planned，用 P1/P2 分层推进。(Learn OmniFocus)
- 现金流目标：以“研究‑决策‑执行‑复盘”四个 Action Group 建模板；月末回顾 KR。


### 一句话工作法（今天就用）

- 早上 3 步：清空 Inbox → 选 P1×3 → 在 Forecast 把 3 件事 拖到今天（Planned）。(Learn OmniFocus)
- 中午 1 步：把“≤10m”堆在一个 30m 时间盒里批处理。
- 晚上 2 步：把没做完的改 Planned或Defer；健康/英语打卡（自动化记录）。(The Omni Group)


如果你愿意，我可以**直接把你现有数据库**按以上互斥标签与视图标准**重排的 TaskPaper**（含 4.7 升级后的“计划驱动”日/周操作清单）一次性生成给你；也可以把“今日清单→NotePlan”的**快捷指令蓝图**写成逐步操作卡。
 需要我**先落地哪 3 个项目**（比如：AI 客服｜备件模式｜健康/英语），我就立即把对应 TaskPaper 与 Shortcuts 步骤给你。