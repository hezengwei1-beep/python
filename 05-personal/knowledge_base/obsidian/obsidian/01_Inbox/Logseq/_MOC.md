---
feishu_doc_id: AGJAdDHjjogo2xxaEVdcNhlNnec
feishu_node_token: MNBUwLzXMielPwk47ipcA8Iunaf
feishu_path: 0 Inbox（临时收集）/Logseq.md
tags:
- inbox
- Logseq
type: moc
---
根据 Architecture.md、Schema.md 和 Knowledge-Lifecycle.md，以下是知识图谱的详细架构：


## 三层架构总览

```plaintext
┌─────────────────────────────────────────────────────────────┐
│                    SYS 层（系统层）                          │
│    Home / Inbox / Schema / Templates / Review / Archive     │
│    职责：流程规范 + 任务管理 + 知识生命周期                   │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                    OBJ 层（对象层）                          │
│    Areas（领域） / Projects（项目） / Clients（客户）         │
│    职责：业务实体 + 责任边界 + KPI追踪                       │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                    KB 层（知识库）                           │
│    Concept → Principle → Playbook → SOP → Script            │
│    → Case → Decision                                         │
│    职责：可复用资产 + 知识沉淀 + 经验萃取                    │
└─────────────────────────────────────────────────────────────┘
```


## KB层：知识资产金字塔

```plaintext
                Decision（决策记录）
                     ↗ ↖
               Case     Script（话术）
                ↖ ↗
              SOP ← Playbook（打法）
                ↖ ↗
          Principle   Concept（概念）
```


## 知识生命周期（4阶段）

```plaintext
Draft 草稿 → Active 活跃 → Stable 稳定 → Archive 归档
                ↑_______________复活_______________|
```


## 核心字段规范

```plaintext
# 通用必填
type:: [concept/principle/playbook/sop/script/case/decision]
ctx:: [[OBJ/Area/xxx]] / [[OBJ/Client/xxx]] / [[OBJ/Project/xxx]]
use-case:: 一句话说清何时用

# 生命周期
maturity:: [draft/active/stable/archived]
owner:: [[People/xxx]]
review:: <YYYY-MM-DD>

# Case专属
case/problem:: 核心问题
case/action:: 关键动作
case/result:: 结果

# Decision专属
decision/options:: 选项A/B/C
decision/rationale:: 选择逻辑
decision/outcome:: 结果验证
```


## 命名空间结构

```plaintext
SYS/           → 系统控制页
OBJ/
├─ Area/       → 业务领域（财务、海外业务、健康...）
├─ Client/     → 客户
└─ Project/    → 项目
KB/
├─ Case/       → 案例
├─ Decisions/  → 决策
├─ Reference/  → 参考资料
├─ Scripts/    → 话术
└─ SOP-*.md    → SOP文件
模板/          → 模板库
```


## 工作流闭环

```plaintext
输入: 碎片 → SYS/Inbox → 分类处理
                ↓
沉淀: 创建资产 → 补全字段 → 关联现有资产 → 更新索引
                ↓
复用: 遇场景 → 找MOC → 调SOP/Script → 执行 → 复盘 → 新Case
```

## Contents

- [[Logseq 专家级与大师级用法方案]]
- [[Logseq 模板 + HTTP API + Claude MCP]]
