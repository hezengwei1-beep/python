---
feishu_doc_id: VMfrdCAeNovPaWxW1fNcf4PInPd
feishu_node_token: A70awrBr7itqpZkkgt6cNG58nXb
synced_at: '2026-02-10 00:29:23'
title: 我的Noteplan调整
feishu_path: 0 Inbox（临时收集）/【灵感】Noteplan使用技巧/我的Noteplan调整.md
tags:
- inbox
- Noteplan使用技巧
---

以下内容专为 **NotePlan 3** 设计，可直接在 macOS／iOS 端复制使用。
 分 **4 部分 16 条要点**，帮助你：

1. 调整侧边栏结构（符合 PARA+OKR）
1. 搭建纵向「目标 → 行动」体系
1. 配置 6 个高频模板（自动插入字段）
1. 用 Smart Folder & Filter 做自动化


## 一、侧边栏结构微调（一次性设置，5 min 完成）


## 二、纵向目标体系（6 层递进）

```plaintext
使命 Mission        （5+ 年）→ 5‑Meta/使命宣言.md
愿景 Vision         （3 年） → 5‑Meta/三年愿景.md
年度主题 Annual     （1 年） → 2‑OKRs/2025 年度主题.md
季度 OKR            （13 周）→ 2‑OKRs/2025‑Q3 OKR.md
月度目标 Monthly    （4‑5 周）→ Calendar Notes/Monthly
周计划 Weekly Plan  （7 天） → Calendar Notes/Weekly
每日 MIT Daily Tasks（24 h）→ Calendar Notes/Daily
```

1. 年度主题：一句话，如“以运营系统化为核心，实现 1×→2×”。
1. 季度 OKR 文件名：2025‑Q3 OKR，采用模板 OKR‑Template（见下）。
1. 月度目标：在 Monthly 日记顶部插入 {{template:Monthly‑Plan}}。
1. Weekly Plan 由自动化（Smart Folder）聚合本周所有带 #ThisWeek 的任务。
1. 每日 MIT：在 Daily Note 插入 {{template:Daily‑MIT}}；勾选即可同步到系统提醒。


## 三、6 个高频模板（复制到 NotePlan 的 “Templates” 目录）

### 1. OKR‑Template

```plaintext
# {{title}}  ({{date:YYYY}}年第{{date:Q}}季度)

## Objective 目标
- O1：<关键目标一句话>

## Key Results 关键结果
- KR1：<量化指标>（基线 → 目标）
- KR2：
- KR3：

## 进度跟踪 Progress
| KR | 本周 | 累计 | 备注 |
|----|------|------|------|
| KR1 | % | % | |
| KR2 | % | % | |
| KR3 | % | % | |

## 下周 3 重点
- [ ] 1
- [ ] 2
- [ ] 3
```


### 2. Project‑Brief

```plaintext
# {{title}}

- **负责人 Owner**：@我  
- **开始‑结束**：{{date}} →  
- **目标 Outcome**：  
- **成功标准 Success Metric**：  
- **资源 Resources**：[[链接]]  
- **相关 Area**：#Area/供应链管理  
- **下一步 Next Action**：
  - [ ] <动词开头动作> ⏳ YYYY‑MM‑DD
```


### 3. Daily‑MIT

```plaintext
## 今日三件最重要的事 MIT
1. [ ] {{time}}‑ 
2. [ ]  
3. [ ]  

## Log
- 09:00 {{time}} 写作 25′
- …

## Day‑End Review
| 维度 | 得分 |
|----|----|
| 工作 |  |
| 学习 |  |
| 健康 |  |
| 生活 |  |
> **亮点**：  
> **改进**：  
```


### 4. Weekly‑Review

```plaintext
# Weekly Review {{date:gggg‑Www}}

## 本周成就 Wins
- …

## 数据 & KPI
| 指标 | 本周 | 对比上周 |
|------|------|---------|
| 体脂率 | | |
| 净现金流 | | |

## 待办回顾
- [ ] 打开 Smart Folder **未完成#ThisWeek** —→ 清空

## 下周三大目标
1.  
2.  
3.  
```


### 5. Meeting‑5W

```plaintext
### {{title}} {{date}} {{time}}

- **Who** 参与：  
- **What** 主题：  
- **Why** 目的：  
- **When** 时间 & 地点：  
- **Next Step**
  - [ ] 动作 — 负责人 ⏳ 日期
```


### 6. Monthly‑Plan

```plaintext
# {{date:YYYY‑MM}} 月度规划

## 本月主题
- …

## 关键指标
| KPI | 目标 | 结果 |
|-----|-----|------|
| 现金流入(万元) |  |  |
| 体重(kg) | 80 |  |

## 本月项目里程碑
- [ ] …

## 学习 & 阅读
- 📚  

## 健康 & 关系
- 🏋️  
- 👪  
```


## 四、自动化与 Smart Folder（让模板活起来）


### 结束语

立即把以上 6 个模板加入 Templates 文件夹，再花 10 分钟按步骤创建 Dashboard & OKR，今晚写 Daily‑MIT；一周后，你就能看到整套体系高效运转！