# Claude Code × ChatGPT 个人管理系统（PGS）v2.0

> **Feishu（系统记录）+ Obsidian（知识主库）+ NotePlan（执行中枢）** 事件驱动一体化系统

## 🎯 系统架构

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   飞书多维表格   │    │   Obsidian      │    │   NotePlan      │
│   (Bitable)     │◄──►│   (知识主库)     │◄──►│   (执行中枢)     │
│   System of     │    │   System of     │    │   System of     │
│   Record        │    │   Knowledge     │    │   Execution     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐
                    │   Python 脚本   │
                    │   (编排引擎)     │
                    └─────────────────┘
```

## 📁 目录结构

```
claude 个人管理体系/
├── README.md                 # 项目说明
├── requirements.txt          # Python 依赖
├── .env.example             # 环境变量模板
├── scripts/                 # 核心脚本
│   ├── bitable_client.py    # 飞书 Bitable SDK
│   ├── noteplan_bridge.py   # NotePlan URL 封装
│   ├── obsidian_yaml.py     # Obsidian Front-matter 处理
│   ├── today_sync.py        # Today 同步脚本
│   ├── sync_back_done.py    # 回写脚本
│   └── health_weekly.py     # 健康周报生成
├── templates/               # 模板文件
│   ├── obsidian/           # Obsidian 模板
│   ├── noteplan/           # NotePlan 模板
│   └── feishu/             # 飞书卡片模板
├── docs/                   # 文档
│   ├── setup.md            # 安装配置指南
│   ├── api.md              # API 文档
│   └── troubleshooting.md  # 故障排除
└── .github/                # GitHub Actions
    └── workflows/
        └── daily_sync.yml   # 定时同步任务
```

## 🚀 快速开始

### 1. 环境准备
```bash
# 克隆项目
git clone <your-repo>
cd claude\ 个人管理体系

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填入你的飞书 API 密钥
```

### 2. 飞书配置
1. 创建飞书多维表格（Bitable）
2. 配置 4 张核心表：Projects、Tasks、KPI、Health
3. 设置视图和自动化规则

### 3. 运行脚本
```bash
# 同步今日任务到 NotePlan
python scripts/today_sync.py

# 回写完成状态
python scripts/sync_back_done.py

# 生成健康周报
python scripts/health_weekly.py
```

## 📊 核心功能

### A. 飞书多维表格（Bitable）
- **Projects 表**：项目管理，包含状态、风险等级、KPI 关联
- **Tasks 表**：任务管理，支持 RICE 评分、优先级、到期提醒
- **KPI 表**：关键指标跟踪，支持周/月/季度维度
- **Health 表**：健康数据记录，包含体重、训练、睡眠等

### B. NotePlan 执行中枢
- 自动注入今日重点任务
- 时间块规划
- 完成状态回写

### C. Obsidian 知识主库
- One-Pager 模板
- 决策卡片
- 周报/月报归档
- 双向链接管理

## 🔧 自动化流程

### 每日流程
1. **07:30** - 自动推送今日任务到飞书群
2. **全天** - 在 NotePlan 中执行任务
3. **22:30** - 回写完成状态到 Bitable
4. **23:00** - 生成明日计划

### 每周流程
1. **周六 10:00** - 自动生成周报草稿
2. **周日** - 健康数据汇总

## 📈 质量指标

- **Today 准点率**：≥ 95%（07:30 ± 5 分钟）
- **数据一致性**：NotePlan ↔ Bitable 差异 = 0
- **知识沉淀**：每周 ≥ 2 张 One-Pager
- **KPI 可视**：关键指标周报/月报稳定产出

## 🛠️ 故障处理

### 常见问题
1. **Bitable 公式受限** → 使用 ETL 脚本计算
2. **NotePlan URL 被限制** → 使用 Apple Shortcuts 中转
3. **Webhook 被拦截** → 迁移到租户级应用

### 应急流程
1. 手工从 Bitable Today 复制到 NotePlan（5 分钟）
2. 检查 `PGS_Logs` 表最近任务状态
3. 刷新 token 或重跑 GitHub Actions

## 📚 文档

- [安装配置指南](docs/setup.md)
- [API 文档](docs/api.md)
- [故障排除](docs/troubleshooting.md)

## 🤝 贡献

欢迎提交 Issue 和 Pull Request 来改进这个系统！

## 📄 许可证

MIT License
