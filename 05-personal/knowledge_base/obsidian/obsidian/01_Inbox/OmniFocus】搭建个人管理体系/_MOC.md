---
feishu_doc_id: LWiTdHuG7onrKSxQWIicGP8VnXe
feishu_node_token: N0uywoBJniSUxyktADlcuswVnHc
feishu_path: 0 Inbox（临时收集）/【OmniFocus】搭建个人管理体系.md
tags:
- inbox
- OmniFocus】搭建个人管理体系
type: moc
---
下面这套方案，把你的全部个人管理搭在 **OmniFocus** 上，并结合 **ChatGPT** 做“捕捉→澄清→组织→回顾→执行”的闭环。
 风格：直奔主题、分类分点；关键英文术语给中英对照（首现标注）。


# 0、总目标与方法论映射

- 三大年度目标 → 映射为三条“结果线”（Outcomes Line）
- 方法论组合：


# 一、OmniFocus 结构设计（一次搭好）

## 1.1 文件夹（Folders）

- 事业运营（Business Ops）
- 项目制（Projects Portfolio）
- 个人成长（Personal Growth）
- 健康与减脂（Health）
- 家庭与财务（Family & Finance）
- 待定/也许（Someday/Maybe）

## 1.2 项目类型（Projects）

- 串行（Sequential）：有明确顺序的项目（如“AI 客服上线”）
- 并行（Parallel）：可并行推进（如“英语学习”）
- 单行动清单（Single Actions List）：日常零散事项（如“差旅报销”）

## 1.3 标签体系（Tags）

- 优先级（Priority）：P1/本周必做、P2/重要、P3/可延后
- 时间（Time）：≤5m、10m、25m、50m、90m
- 能量（Energy）：高/中/低
- 场景（Context）：电脑(Mac/iPad/iPhone)、出差、在家、现场
- 人物议程（Agenda-People）：Boss、Anthony、Brittany、供应商A/甲方GM 等
- 等待中（Waiting For）
- 地区（Region）：中国、北美、仓库-无锡/广州/北京/成都
- 角色（Role）：经理/产品/运营/项目经理
- KR 追踪（KR-Health/KR-Finance/KR-Family）——用于对齐OKR

## 1.4 视图（Perspectives，Pro 版）

- Today Focus 3（今日三件事）：可用(Available)+P1+到期今天/已延期，按“截止(Due)”排序
- Deep Work 90：可用+时间=90m+能量=高，按“项目(Project)”分组
- Quick Wins（快赢）：可用+≤10m
- Calls（电话）：可用+Context=电话/手机
- Agenda-Boss / Agenda-Anthony / …：可用+标签=对应人物
- Waiting：标签=Waiting For
- Health Daily：文件夹=健康+可用
- Learn/AI/English：文件夹=个人成长+可用
- Ops Control（运营控制）：文件夹=事业运营+可用，按“到期(Due)”排序
- Review（回顾）：按“下一次复查(Review)”排序
- Someday：文件夹=Someday/Maybe


# 二、使用规范（解决“任务爆炸”的关键）

- 只给真实硬死线设 Due（截止日期/Due）；其他用 Defer（开始/可用日期/Defer） 管控可见性。
- 每条任务 一个动词 + 一个结果，例如：“制定AI客服SLA草案v1”。
- P1 ≤ 3 条/天；WIP 限制：Deep Work 同时进行 ≤ 1 个。
- 每周清空 Inbox；每日日终清空“Today Focus 3”。
- 项目设置 Review 间隔：


# 三、捕捉与输入（Capture）

## 3.1 系统内捕捉

- iPhone 快速录入（+ 小组件/Widget、长按 App 图标、共享菜单 Share Sheet）
- Siri 语音（Siri Dictation）
- Mail Drop（邮件转任务）
- 网页/邮件 → “共享至 OmniFocus”

## 3.2 跨工具链接

- 在任务备注（Note）中加入资料链接：


# 四、ChatGPT 高级应用（把你变成“自动澄清器/模板机”）

## 4.1 任务提取器（Task Extractor）

**用途**：把会议纪要/语音转文字，提炼成可直接粘贴 OmniFocus 的 TaskPaper。
**Prompt**（复制即用）：

## 4.2 项目生成器（Project Builder）

**用途**：把目标/OKR 转为可执行项目。
**Prompt**：

## 4.3 周回顾协同（Weekly Review Copilot）

**Prompt**：

## 4.4 健康/英语/财务日常模板器

**Prompt**：


# 五、例行清单（Checklists）

## 5.1 日常（AM/PM）

- AM（15m）：收件箱清空→生成 Today Focus 3→日程/会议核对→健康打卡
- PM（10m）：回收“未完成”→更新 Defer→写 3 行复盘（金句+1）

## 5.2 周回顾（Weekly Review，45–60m）

- 清空 Inbox、Waiting、Agenda
- 检查所有“到期≤14天”
- 关键项目状态更新（每个 1 句：进展/阻碍/下一步）
- 生成下周 Today Focus 3 候选
- 归档已完成、Someday 修剪

## 5.3 月/季

- 月：目标达成率、现金流入/KR、健康指标（体重、围度、训练次数）
- 季：项目组合再平衡、资源再分配、OKR 换挡


# 六、初始化：90 分钟落地步骤

1. 安装与偏好：开启通知、使用 Defer 默认时间；“Due 仅用于硬死线”。
1. 创建文件夹/项目/标签：按第1节架构。
1. 粘贴模板（见第8节 TaskPaper） 到“项目”视图（Mac 直接粘贴；iOS 可在项目列表粘贴或用“从剪贴板创建项目”的快捷指令）
1. 建立自定义视图（Today/Deep Work/Agenda…）。
1. 设置 Review 频率（关键项目=每周；运维=双周；Someday=季度）。
1. 构建 2 个快捷指令（Shortcuts）：
1. 接入 Mail Drop：把专属地址加入常用邮箱通讯录。
1. 立刻执行 首次 Weekly Review（按5.2）。


# 七、关键项目示例（给你现有工作量身定制）

## 7.1 AI 智能客服上线（Sequential）

- 需求确认 → SLA 定义 → 话术语料库 → 计费与风控（按点击/按消息） → 试运行 → 复盘优化 → 正式上线
- 标签：P1、Deep Work 90、Agenda-Boss、KR-Finance
- Review：每周

## 7.2 备件供应模式切换（Parallel）

- 资金拨付机制设计（甲→乙）
- 折旧率表与备件池规模
- 采购与账务串接
- 质量与索赔流程重构（良/不良判定一致性）
- 仓网布局与SLA
- Review：每周

## 7.3 客诉与口碑提升（Parallel）

- 二返（2nd-return）分析体系
- 批次/机型聚集判据（7–14天）
- FMEA/替代BOM/固件回归
- 训练Anthony/Brittany SOP
- Review：每周

## 7.4 健康/英语（Parallel，重复）

- 早/午/晚三餐计划（工作日 8/12/18；周末 10/12/18）
- 每日 30–45m 英语（口语+500词阅读）
- 每周体重/围度/HRV记录
- Review：每周


# 八、直接可用的 TaskPaper 模板（复制→粘贴到 OmniFocus）

```plaintext
# 事业运营:
- AI智能客服上线 @parallel @review-weekly
    - 定义SLA与KPI(响应时延、一次解答率) @P1 @Deep-Work-90 @Defer(2025-09-14)
    - 计费与风控方案(按点击/按消息) @P1 @Defer(2025-09-15)
    - 话术语料库组装(高频FAQ/负评场景) @P2
    - 小流量试运行&监控看板搭建 @P1 @Defer(2025-09-20)
    - 复盘：成本/满意度/召回率 @P1
- 备件供应模式切换 @parallel @review-weekly
    - 折旧率与资金拨付机制确认(甲→乙) @P1 @Agenda-Boss
    - 采购与账务流程对齐(ERP/对账) @P1
    - 良/不良判定统一(现场=点亮? 漏光/亮线标准) @P1 @Agenda-Anthony
    - 仓网与SLA(无锡/广州/北京/成都) @P2
- 客诉与口碑提升 @parallel @review-weekly
    - 二返聚集分析(同机型+同部件+7–14天) @P1
    - FMEA复核 & 替代BOM验证 @P1
    - 团队训练：SOP再训(Anthony→Brittany) @P1 @Agenda-Anthony

# 个人成长:
- 英语学习体系 @parallel @review-weekly
    - 每日500词精读 @repeat(1d) @Defer(08:00)
    - 口语15m(跟读+录音复听) @repeat(1d) @Defer(20:30)
- AI技巧精进 @parallel @review-weekly
    - 每日Prompt练习(1条) @repeat(1d) @Defer(21:00)

# 健康与减脂:
- 每日健康打卡 @single-action @review-weekly
    - 早餐(工作日08:00/周末10:00) @repeat(1d) @Defer(08:00)
    - 午餐(12:00) @repeat(1d) @Defer(12:00)
    - 晚餐(18:00) @repeat(1d) @Defer(18:00)
    - 体重/HRV记录 @repeat(1d) @Defer(22:30)
- 训练计划 @parallel
    - 力量训练 @repeat(2d)
    - 有氧/动感单车 @repeat(2d)

# 家庭与财务:
- 家庭沟通&亲子 @parallel @review-weekly
    - 每晚亲子阅读15m @repeat(1d) @Defer(21:30)
- 现金流项目 @parallel @review-weekly
    - 开通港股融资账户/券商选择对比 @P1
    - NVDA/IBIT研究与建仓计划 @P2

# 运营横向清单:
- Agenda-Boss @single-action
- Agenda-Anthony @single-action
- Waiting For @single-action
- Someday/Maybe @single-action @review-quarterly
```


1. 与日程/时间盒的协同
- 用 Defer 时间 让任务在你可执行的时间段“出现”，并在日历上做 90m 深度工作块。
- 规则：


1. 快捷指令（Shortcuts）两条必做
1. 快速收集到收件箱
1. 从剪贴板创建项目


1. Review 配置建议（频率与重点）
- AI客服上线：每周五 16:30（看 SLA/成本/满意度三指标）
- 备件模式切换：每周三 11:00（风控/账务/良品判定一致性）
- 客诉与口碑：每周一 09:30（NPS/二返率/7–14天聚集）
- 健康与英语：每周日 19:00（体重、HRV、英语时长）


1. 行为守则（执行面）
- “今天只做三件真正重要的事”（Today Focus 3）
- 所有“未完成”要么延期（Defer）要么删掉/进入 Someday
- 不在 OmniFocus 里写长文档：长内容放 Obsidian/飞书；在任务备注贴链接
- 会议只产出三类动作：我做/别人做（Waiting）/一起聊（Agenda-某人）


1. 可选进阶（有 Mac 更香）
- Omni Automation（内置JavaScript）：批量改标签、批量设 Review 间隔
- TextExpander/系统文本替换：输入 ;mtg 自动展开“会议→任务”模板
- Keyboard Maestro：一键把当前选中文本→TaskPaper→OmniFocus


## 附：ChatGPT 三段式例用（示例）

1. 我贴一段会议逐字稿 → 你用「任务提取器」Prompt → 输出 TaskPaper
1. 我复制到剪贴板 → iOS 快捷指令「从剪贴板创建项目」→ 进 OmniFocus
1. 每周你再用「周回顾协同」问我 6 个问题 → 产出下周计划 TaskPaper


如果你愿意，我可以**立刻**把你的近期关键项目（AI 客服、备件模式、口碑、健康/英语、现金流）按上面模板**具体化到 TaskPaper**，并再给你两条 **Shortcuts** 的详细搭建步骤图文说明。你只需要告诉我：是否**先从哪3个项目**落地开始。

## Contents

- [[Logseq x OmniFocus]]
- [[进阶提问-PRO模型]]
