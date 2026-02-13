---
feishu_doc_id: CEVodwibaoYjMuxLfJycrOMmnvd
feishu_node_token: A8zkwZCwJiz6mqknMz7c7hcRnyh
synced_at: '2026-02-10 00:23:46'
title: Logseq 模板 + HTTP API + Claude MCP
feishu_path: 0 Inbox（临时收集）/Logseq/Logseq 模板 + HTTP API + Claude MCP.md
tags:
- inbox
- Logseq
---

下面我把**这条“Logseq 模板 + HTTP API + Claude MCP”专线的全部内容**，整理成一套可递归复用的「知识资产包」：**SOP + 排错树 + 标准卡片模板 + 递归闭环玩法**。你以后遇到同类问题，直接按这套跑，能“越用越强”。


## 这条专线的目标与边界

### 目标（Goal）

1. Logseq 模板系统跑通：Daily 日模板自动注入 Journal。
1. Logseq HTTP API Server跑通：本机 127.0.0.1:12315 能被安全访问。
1. Claude Code 通过 MCP 连接 Logseq：实现“读/写/自动整理”，为递归打地基。

### 边界（Constraints）

- localhost / 127.0.0.1 只指本机，所以 Logseq 和 Claude Code 要在同一台 Mac 上跑。
- 安全：token 一旦泄露就作废（你这条专线里 token 多次被贴出，这是典型踩坑点）。


## 模板系统：Daily 日模板（最终正确做法）

### 1.1 模板生效的必要条件（DoD）

-  模板是块模板：必须存在 template:: Daily（双冒号）
-  模板内容必须是 template:: Daily 的子块（缩进一层）
-  config.edn 必须是真配置文件（不是同名页面）
-  :default-templates {:journals "Daily"} 配置正确
-  只对新建的 Journal 页自动注入（旧页不会补）

### 1.2 Daily 模板结构（推荐最终版）

在页面 `50_TEMPLATES/Daily`：

```plaintext
- template:: Daily
  tags:: template, daily
  - 📌 今日三件事 (Top 3)
    - NOW
    - NOW
    - NOW
  - 📥 收件箱 (Inbox) #inbox
    - TODO
  - 🗣 会议/沟通 (Meetings)
    - 与谁::
    - 议题::
    - 结论::
    - 行动项::
      - TODO
  - 🎯 项目推进 (Projects)
    - [[10_PROJECTS]]
  - ✅ 复盘 (Review)
    - 今日关键产出::
    - 明日第一件事::
    - 卡点/风险::
```

### 1.3 自动注入 Journal（关键步骤）

- 必须打开 真正的 logseq/config.edn 文件（通过 Settings/Advanced 的编辑入口）
- 写入：

```plaintext
:default-templates
{:journals "Daily"}
```

- 完全重启 Logseq
- 用未来从未打开过的日期验证（例如明天/后天）

### 1.4 “历史无用模板”如何删除（规则）

- 只是不想在目录出现：删 50_TEMPLATES/Index 里的那条链接即可（页面还在）
- 要彻底删除页面：先清所有引用（Linked References）→ 再 Delete page，否则会“复活”
- 想归档但保留：Rename 到 90_ARCHIVE/Templates/...，从层级中移走


## HTTP API Server：从 0 到可用（Mac）

### 2.1 开启入口（你已找到）

Settings → 更多功能 → ✅ **HTTP APIs server**（开关打开）

### 2.2 启动并确认 URL（你已做到）

API 面板显示：

- http://127.0.0.1:12315
- 出现 Stop server（代表正在运行）

### 2.3 Authorization tokens 的真相（这条专线最大的坑）

这个页面不是“自动生成 token”，而是**白名单 token**：

- 你必须手动生成一串随机 token，填入 value，然后 Save。
- curl/Claude 请求头的 Authorization 必须完全等于这串 value（不能加尖括号、引号、Bearer 前缀等）。

✅ 正确：`Authorization: 253a...3dcc`
❌ 错误：`Authorization: <253a...>` / `Authorization: TOKEN` / `Authorization: Bearer xxx`


## API 自检 SOP（你现在进行到的阶段）

### 3.1 Token 传对了的标志

你从 `401 Unauthorized` 进化到 `MethodNotExist`，说明：

- ✅ 授权通过（token OK）
- ❌ method 名不对（你调用的 SDK 方法在当前版本/上下文不可用）

### 3.2 自检分两层（更稳）

**层 A：先确认授权**

- 你已经过了（不会再 401）

**层 B：确认可用 method**
你现在用的 `logseq.App.getInfo` 在你的服务端不存在，所以报错：`MethodNotExist: get_info`

#### 最稳办法：从你打开的“Logseq 服务器 API 文档页面”抄示例 method

那页明确写了示例：例如 `logseq.Editor.getCurrentBlock`
你就用它做第一条有效调用（更贴合你版本）。


## Claude MCP 连接：最终闭环（等 method 验证后）

### 4.1 参数（固定不变）

- LOGSEQ_API_URL=http://127.0.0.1:12315
- LOGSEQ_API_TOKEN=你在 Logseq 白名单里保存的那串 value

### 4.2 命令（模板）

```c
export LOGSEQ_API_URL="http://127.0.0.1:12315"
export LOGSEQ_API_TOKEN="YOUR_TOKEN"

claude mcp add mcp-logseq \
  --env LOGSEQ_API_TOKEN=$LOGSEQ_API_TOKEN \
  --env LOGSEQ_API_URL=$LOGSEQ_API_URL \
  -- uv run --with mcp-logseq mcp-logseq
```

### 4.3 常见依赖坑

- uv: command not found → brew install uv


## 这条专线的“递归资产化”方案（你真正要的）

你说“目的是做递归”，这里给你一套**可持续复利**的方法：把每次折腾都变成“更快的下次”。

### 5.1 递归闭环（Loop）

1. 触发 Trigger：遇到问题（模板不生效 / 401 / MethodNotExist…）
1. 最小实验 MVP Test：只做一个最小可验证步骤（例如：未来日记是否注入 / API 是否 401）
1. 记录证据 Evidence：截图 + 命令 + 输出（不含敏感 token）
1. 沉淀卡片 Knowledge Card：写成可复用 SOP/排错树
1. 固化模板 Template：把成功路径变成模板/脚本/清单
1. 下次复用 + 优化：遇到同类问题直接套用，迭代一小步

### 5.2 建议你在 Logseq 里建立的“专线索引页”

建页：`30_DR_POOL/Logseq-API-Claude-MCP`（或你自己的 DR_Pool）
里面放 4 类资产：

- ✅ SOP（成功路径）
- ✅ 排错树（失败路径）
- ✅ 命令片段库（可复制命令）
- ✅ 版本/环境记录（Logseq 版本、macOS、端口、依赖）

### 5.3 一张“排错树”模板（强烈建议保存）

建页：`50_TEMPLATES/Debug_Card`

```plaintext
- template:: Debug_Card
  - 问题一句话::
  - 期望结果::
  - 实际结果::
  - 环境信息::
    - OS::
    - Logseq版本::
    - URL/端口::
  - 我做过的动作（按时间）::
  - 最小复现命令/步骤::
  - 输出/截图证据::
  - 判断（落点）::
    - 授权问题 / 方法不存在 / 配置未生效 / 版本差异
  - 结论（本次解法）::
  - 可复用改进（写入SOP）::
```

### 5.4 你这条专线应沉淀的 7 张卡（建议）

1. Template 生效规则卡（双冒号 + 子块缩进 + 新日记才注入）
1. 真 config.edn vs 同名页面辨别卡
1. Token 白名单机制卡（Authorization tokens 不是自动生成）
1. curl 自检卡（401 vs MethodNotExist 的分层判断）
1. method 可用性清单卡（从文档抄示例，整理本机可用 method）
1. Claude MCP 配置卡（uv、env、list 验证）
1. 安全卡（token 永不发聊天、泄露即作废）


## 你现在下一步该干什么（最短递归推进）

你已经解决了授权层（不再 401），现在卡在 method。

### 下一步最短动作（1 件事）

在你那页 API 文档里，抄一个示例 method（例如 `logseq.Editor.getCurrentBlock`），用 curl 调用一次，把输出贴我（不要含 token）。
我会帮你把 **“你这台 Mac 上可用 method 清单”**整理出来——这是后续递归自动化的地基。


如果你认可，我可以直接帮你把以上内容转成你 Logseq 里的三份页面（你复制粘贴即可）：

1. 30_DR_POOL/Logseq-API-Claude-MCP（专线索引页）
1. 50_TEMPLATES/Debug_Card（排错卡模板）
1. 50_TEMPLATES/SOP_Card（SOP 固化模板）

你回复我一句：**“生成三页内容”** 我就把可直接粘贴的页面正文给你。