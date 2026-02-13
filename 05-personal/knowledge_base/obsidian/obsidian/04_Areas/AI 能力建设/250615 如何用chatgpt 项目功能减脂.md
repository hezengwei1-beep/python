---
feishu_doc_id: ZUcZdFbMIohUGExFO57cYm16nOc
feishu_node_token: NYKowlQjDir3uWkCb8Qcf0Shnhc
synced_at: '2026-02-10 00:25:33'
title: 250615 如何用chatgpt 项目功能减脂
feishu_path: 2. Areas 持续领域/AI 能力建设/250615 如何用chatgpt 项目功能减脂.md
tags:
- areas
- AI 能力建设
---

# O3-PRO版本

下面把“**ChatGPT × 健康管理（90 → 80 kg）**”再拆成极细颗粒度的 **「指尖脚本」**。
 凡是需要你在 ChatGPT 或其它工具里 **点击、输入、上传、下载、复制** 的动作，都逐条列出；并解释 *背后目的* 与 *完成判定*。跟着操作即可复现。


## 目录

1. 环境与权限准备
1. 项目创建与文件体系“手工搭棚”
1. Deep Research：三大课题的完整工作流
1. Playbooks：吃‑练‑睡‑补“四大手册”制作细节
1. Dashboards：数据源、代码模板、自动刷新
1. Automations：全部提醒 & 执行脚本参数表
1. 每日循环（晨测‑喂数‑反馈‑执行‑夜复盘）
1. 周、月、季度复盘的脚本与输出示例
1. 常见故障‑诊断‑修复对照表


1. 环境与权限准备（≈15 min）


1. 创建项目 & 文件体系（≈20 min）

### 2‑1 建立容器

1. 侧栏 Projects → “＋New Project”；
1. 输入 Name：Health‑Lean80，选择一个绿色图标；
1. 点 Create → 自动进入空白 Project 聊天。

### 2‑2 建 5 个顶层“聊天文件”（相当于一级目录）

### 2‑3 生成 OKR & 甘特

在 `[Strategy]…` 聊天继续输入👇

```plaintext
请基于 90→80 kg、体脂 23→17%、腰围 95→85 cm 目标，
输出：
① 12 周 OKR（O1 减脂、O2 维肌、O3 习惯）
② 周级甘特，用 Markdown 表＋mermaid 代码块绘图
③ 关键评估指标公式
```

ChatGPT 会返回：

- okr_table.md（表格）
- gantt.mmd（mermaid 源码）

再下指令：

```plaintext
把刚才的 OKR 表另存为 Strategy/OKR.md；
把 mermaid 代码渲染并导出为 Strategy/gantt.png
```

完成判定：Files 面板出现 **OKR.md & gantt.png**。


1. Deep Research（Week 1‑2，用三条平行聊天）

### 3‑1 课题 R1：热量缺口

1. 新建聊天：改名 [R1] 热量缺口证据；
1. 输入 全量 Prompt：

```plaintext
Deep-search 模式：
主题：45-50 岁男性减脂保持肌肉的最佳热量缺口
时间：2020‑2025
Evidence Need：≥3 篇 Sports Med / JAMA 顶刊论文 + ≥2 份 WHO/ACSM 指南；需列 DOI / PubMed 链接
Scope：排除糖尿病 / 病理性肥胖研究
Context：我 90 kg、力量训练 3×/w、TDEE 约 2600 kcal
输出：
① Key Takeaways（≤150 字/条）
② 研究证据表（作者‑年份‑样本‑结论）
③ 适用我的公式：热量缺口 _kcal = ? × TDEE
④ 风险与注意
```

1. GPT 返回后 ↘️ 输入：

```plaintext
保存全文到 ResearchHub/R1.md
并在 [ResearchHub] Index 聊天列目录：R1 – 热量缺口
```

### 3‑2 课题 R2、R3 同理（更换主题即可）


1. Playbooks 细节制作

### 4‑1 Meal‑Plan V1（示例）

1. 在 [Playbooks] Index 创建子聊天并改名
Meal‑Plan V1 – 2100 kcal
1. 输入：

```plaintext
根据 ResearchHub/R1 的公式 & 我三餐时段，
生成 2100 kcal 餐单：
- P≥160 g, F≈25‑30 %, C 剩余
- 每餐列：食材 | 生食重量 | 做法 | 估算热量 | P/F/C 克
- 食材限：超市常见，预算¥50/天
```

1. GPT 返回表格后，再输入：

```plaintext
把表格存为 Playbooks/Meal‑Plan_V1.csv
并生成 Meal‑Plan_V1_QR.png 用于手机查看
```

### 4‑2 Training‑SOP V1

同理使用 R1 + 个人训练史，要求：

```plaintext
a) 周日历表
b) 每动作组数/负重%1RM
c) RPE 控制
d) 每 4 周 deload
```

存为 `Playbooks/Training_SOP_V1.md`

### 4‑3 Sleep‑Protocol & Supplement‑Guide

直接引用 R2、R3 生成；产出 `Sleep_Protocol.md`、`Supp_Guide.md`


1. Dashboards：代码与自动刷新

### 5‑1 CSV 模板

在 `[Dashboards] Index` 输入：

```plaintext
创建 Dashboards/health_log.csv，字段：
Date (YYYY‑MM‑DD), Weight, BodyFat, Waist,
kcal_in, Protein_g, Steps, Sleep_h,
WO_type (REST|STR|HIIT), WO_RPE
```

### 5‑2 导入历史数据

把两周 Excel 转 CSV 命名 `import_2025‑06‑01‑14.csv` → 上传 → 指令：

```plaintext
python_user_visible:
import pandas as pd, glob, os, datetime as dt
df = pd.read_csv('import_2025‑06‑01‑14.csv')
main = pd.read_csv('health_log.csv')
pd.concat([main, df]).drop_duplicates('Date').to_csv('health_log.csv', index=False)
```

（仅模板，不执行）

### 5‑3 首张图

```plaintext
python_user_visible 画体重折线：
读取 health_log.csv，
x=Date, y=Weight，7 日移动平均
```

生成 `Weight_curve.png` 并回显。

### 5‑4 每日自动刷新脚本（放 Automations）

```plaintext
id: refresh_dashboard
schedule: "22:30"
run: |
  python:
    import pandas as pd, matplotlib.pyplot as plt, datetime
    df = pd.read_csv('Dashboards/health_log.csv')
    # 画 3 张图…
    plt.savefig('Dashboards/Weight_curve.png')
notify: "Dashboard updated ✅"
```

在 `[Automations] Log` 记录 `refresh_dashboard – daily 22:30 – active`


1. Automations 汇总表


1. 每日循环脚本（示例指令全放手机快捷短语）

### 07 : 00 称重 + 输入

```plaintext
记录：Weight 87.9kg, BodyFat 21.6%, Waist 93cm,
Sleep 7.2h, kcal_in 0, Protein 0, Steps 0,
WO_type REST, WO_RPE 0
```

```plaintext
📊 7日均重 88.4 kg ↘ –0.3
📉 Fat% 21.9 ↘ –0.1
今日剩余热量 2100 kcal
蛋白目标 160 g
```

### 08 / 12 / 18 点 进餐提醒

GPT 展示 `Meal‑Plan_V1.csv` 中对应餐品 + “打勾✅”按钮（点击 = 附带摄入数据行）。

### 训练日 18 点

推送当天动作清单，带视频示范链接。

### 21 : 30 复盘 Prompt

```plaintext
今日复盘：
1) 列热量收支、蛋白完成率、Steps
2) 给评级 ABC
3) 如评级 <B 给 1 条可操作改进
格式：markdown 4 点
```


1. 周 / 月 / 季复盘示例

### 8‑1 周报脚本

```plaintext
生成 Week‑06 健康复盘：
调用 health_log.csv 本周行，
图：体重 & 7MA、热量缺口条形、训练完成率饼图
列：最佳餐单链接、最大问题日、下周风险预警
```

GPT 输出并自动 @ 自己的邮箱或 Telegram。

### 8‑2 30‑Day Assessment

```plaintext
生成「30‑Day Lean80 Assessment」：
1. 三指标折线
2. 线性回归：热量缺口 vs 体重下降
3. 若斜率 < 理论 0.9 → 建议调缺口
4. 睡眠分位 & 恢复分析
```


1. 故障排查对照（最常见 6 项）


### ⏱️ 现在就能做的 5 步（强烈建议边看边实操）

1. 完成 2‑1 ~ 2‑3：建 Project + OKR + 甘特 PNG。
1. 拖 3 份基础文件 进 Files 区。
1. 跑 R1 Deep‑search，存入 ResearchHub/R1.md。
1. 一键生成 Meal‑Plan V1，导出 CSV + QR。
1. 开 Morning‑Ping Automation（07:00），明早称重 & 首次数据录入。

只要这 5 步落地，整个飞轮就“转起来”了：

后续任何问题，直接问：「GPT，按 *故障排查对照表* 第 *X* 项修复」。
 祝你科学、稳健地迈到 80 kg ⚡️！