---
feishu_doc_id: C71hdcbOnoOuY7xnMfGcKPLUn4f
feishu_node_token: MhGJwykbviI3AikKClmcFKL6nsb
synced_at: '2026-02-10 00:27:02'
title: WPS作为工具整理财务表格
feishu_path: 3. Resources 资源库/灵感池（好问题系列）/我要：进行我的财务分析/WPS作为工具整理财务表格.md
tags:
- resources
- 灵感池 好问题系列
- 我要：进行我的财务分析
---

下面把同样的「三通路账单 → 清洗 → 合并 → 透视分析」流程，**完全用 WPS 表格（Windows/Mac 桌面版 v13+）** 重新走一遍。WPS 没有 Power Query，但自带 **“合并计算”“数据透视表”**、宏录制等功能，照样能做出自动化程度很高的账本。整套方案分 4 段 15 个动作，你只要循序点击即可。


## 0 准备工作


## 1 导入 & 标准化三张 Raw 表

### 1-A 打开第一张 CSV（以微信为例）

### 1-B & 1-C 对支付宝、信用卡重复操作

1. 文件 → 新建 → 从文件打开 2025-04-alipay.csv
1. 列头改同样的英文名，channel 填 "alipay"，公式不变
1. 保存 为 alipay_raw.xlsx → Sheet 名改 AliPay_raw
1. 键盘 Alt + Tab 回到微信文件，把 AliPay_raw 工作表拖进来（形成同一工作簿）
1. 对信用卡 CSV 完成同样步骤，Sheet 名 CC_raw，channel 填 "credit"

最终，你有一个名叫 **Finance_raw.xlsx**（或任意名）的工作簿，里面三张结构一致的 Raw 表。


## 2 合并三张表为「Ledger」总账

### 方法 1│数据 → 合并工作表（图形界面，零公式）

1. 新建工作表 → 重命名 Ledger
1. 选中 A1 → 数据 → 合并工作表
1. 合并方式选 追加（不是对齐合并）
1. 点击 添加范围，依次选择 WeChat_raw!$A$1:$F$1048576、AliPay_raw!$A$1:$F$1048576、CC_raw!…
1. 勾选 首行含标题 → 确定

### 方法 2│公式堆叠（更灵活，可增删通路）

在 `Ledger` A1 写公式：

```plaintext
=INDEX(WeChat_raw!A:F,ROW(A1),)
```

- 复制整行 → 下拉直到出现空白
- 在空白行下面接着写

```plaintext
=INDEX(AliPay_raw!A:F,ROW(A1)-ROWS(WeChat_raw!A:A),)
```

- 同理再接信用卡


## 3 消费分类映射

1. 新建 Sheet → Mapping
1. 回到 Ledger，在 G1 填 category，G2 输入公式：

```plaintext
=IFERROR(
  INDEX(Mapping!$B:$B,
        MATCH(TRUE,ISNUMBER(SEARCH(Mapping!$A:$A,$B2)),0)
  ),
  "未分类")
```


## 4 生成数据透视表 & 图表

1. 插入 → 数据透视表 → 数据源选 Ledger!$A:$G → 新工作表
1. 字段布置
1. 点确定即可得到月度支出矩阵
1. 插入 → 图表 → 选折线/堆积柱状，看趋势及结构
1. 若要计算储蓄率等指标，可在 Ledger 旁边加汇总行，或在透视表里用 值汇总方式 → 以列总计的百分比。


## 5 每月更新仅 3 步（≈2 分钟）


## 6 进阶自动化与安全


### 常见报错速查


## 小结

- WPS 的关键按钮：文件→打开 CSV、数据→合并工作表、插入→数据透视表。
- 核心公式：IF 处理正负号、SEARCH+INDEX 做分类。
- 自动化：录制宏 + 合并刷新 = 2 分钟月度更新。

照着以上 15 个动作操作一次，你就能在 WPS 中搭建和 Excel/Numbers 同等效果的个人现金流仪表板。如果某一步 UI 名称与你版本不符，截屏给我，我帮你定位新版菜单。祝你整理顺利、早日精准掌握自己的现金流！