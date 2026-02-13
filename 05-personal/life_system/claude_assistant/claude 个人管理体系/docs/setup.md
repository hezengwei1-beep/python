# PGS 系统安装配置指南

## 1. 环境准备

### 1.1 Python 环境
```bash
# 确保 Python 3.8+ 已安装
python --version

# 创建虚拟环境
python -m venv .venv

# 激活虚拟环境
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 1.2 飞书开放平台配置

1. **创建应用**
   - 登录 [飞书开放平台](https://open.feishu.cn/)
   - 创建企业自建应用
   - 获取 `App ID` 和 `App Secret`

2. **配置权限**
   - 申请以下权限：
     - `bitable:app` (多维表格应用权限)
     - `bitable:app:readonly` (多维表格只读权限)
     - `bitable:app:write` (多维表格写入权限)
     - `im:message` (发送消息权限)

3. **发布应用**
   - 在应用管理页面发布应用
   - 获取 `App Token`

### 1.3 创建飞书多维表格

1. **创建 Bitable 应用**
   - 在飞书中创建新的多维表格
   - 记录 `App Token`

2. **创建核心表格**

#### Projects 表
| 字段名 | 类型 | 说明 |
|--------|------|------|
| ProjectID | 文本 | 项目ID |
| Name | 文本 | 项目名称 |
| Owner | 用户 | 项目负责人 |
| Status | 单选 | Idea/Pipeline/Doing/Blocked/Done |
| Start | 日期 | 开始日期 |
| Due | 日期 | 结束日期 |
| KPIs | 关联 | 关联KPI表 |
| RiskLevel | 单选 | Low/Med/High |
| Links | 超链接 | 相关链接 |

#### Tasks 表
| 字段名 | 类型 | 说明 |
|--------|------|------|
| TaskID | 文本 | 任务ID |
| Project | 关联 | 关联Projects表 |
| Title | 文本 | 任务标题 |
| Priority | 单选 | P0/P1/P2/P3 |
| Effort | 数字 | 预估工时(小时) |
| Due | 日期 | 到期日期 |
| Status | 单选 | Inbox/Next/Doing/Waiting/Blocked/Done |
| Assignee | 用户 | 负责人 |
| Source | 单选 | Feishu/Email/Chat/Obsidian/NotePlan |
| Reach | 数字 | 影响范围 |
| Impact | 数字 | 影响程度(0.25/0.5/1/2/3) |
| Confidence | 百分比 | 信心度(0-100%) |
| RICE_Score | 公式 | RICE评分 |
| DaysToDue | 公式 | 距离到期天数 |
| Overdue | 勾选 | 是否逾期 |
| TodayFlag | 勾选 | 今日标志 |
| NotePlanLink | 超链接 | NotePlan链接 |
| ObsidianRef | 文本 | Obsidian引用 |

#### KPI 表
| 字段名 | 类型 | 说明 |
|--------|------|------|
| KPIID | 文本 | KPI ID |
| Name | 文本 | KPI名称 |
| Period | 单选 | W/M/Q |
| Target | 数字 | 目标值 |
| Actual | 数字 | 实际值 |
| Variance | 公式 | 偏差(Actual-Target) |
| Owner | 用户 | 负责人 |
| LinkedProject | 关联 | 关联Projects表 |

#### Health 表
| 字段名 | 类型 | 说明 |
|--------|------|------|
| Date | 日期 | 记录日期 |
| Weight | 数字 | 体重(kg) |
| BodyFat | 数字 | 体脂率(%) |
| Protein | 数字 | 蛋白质(g) |
| Fat | 数字 | 脂肪(g) |
| Carb | 数字 | 碳水(g) |
| Training | 数字 | 训练消耗(kcal) |
| Sleep | 时间 | 睡眠时长(hh:mm) |
| HRV | 数字 | 心率变异性(ms) |
| Notes | 多行文本 | 备注 |

#### PGS_Logs 表
| 字段名 | 类型 | 说明 |
|--------|------|------|
| Job | 文本 | 任务名称 |
| Start | 日期时间 | 开始时间 |
| End | 日期时间 | 结束时间 |
| Status | 单选 | SUCCESS/FAILED/WARNING/ERROR |
| Records | 数字 | 处理记录数 |
| Error | 多行文本 | 错误信息 |

3. **创建视图**
   - **Today**: 筛选 `(Status in Inbox/Next/Doing) AND (TodayFlag=✓ OR DaysToDue<=1)`
   - **Weekly Plan**: 未来7天到期，按项目分组
   - **Blocked**: `Status in {Blocked, Waiting}`
   - **Review**: 本周完成 + KPI摘要

4. **记录表格和视图ID**
   - 在表格URL中获取 `table_id`
   - 在视图URL中获取 `view_id`

### 1.4 NotePlan 配置

1. **安装 NotePlan**
   - iOS: App Store 下载
   - macOS: Mac App Store 下载

2. **配置同步**
   - 启用 iCloud 同步
   - 配置日历同步

3. **设置模板**
   - 将 `templates/noteplan/` 下的模板复制到 NotePlan 模板目录

### 1.5 Obsidian 配置

1. **安装 Obsidian**
   - 从官网下载安装

2. **安装插件**
   - Templater
   - Dataview
   - Periodic Notes
   - QuickAdd
   - Obsidian Git

3. **配置模板**
   - 将 `templates/obsidian/` 下的模板复制到 Obsidian 模板目录

4. **创建目录结构**
```
vault/
├── 00_HOME/          # 首页和导航
├── 10_SOP/           # 标准操作程序
├── 20_PROJECTS/      # 项目文档
├── 30_DR_POOL/       # 决策池
├── 40_LOGS/          # 日志和笔记
├── 50_ASSETS/        # 资源文件
└── 60_REPORTS/       # 报告和总结
```

## 2. 环境变量配置

1. **复制环境变量模板**
```bash
cp env.example .env
```

2. **编辑 .env 文件**
```bash
# 飞书 API 配置
FEISHU_APP_ID=your_app_id_here
FEISHU_APP_SECRET=your_app_secret_here
BITABLE_APP_TOKEN=your_bitable_app_token_here

# 表格 ID 配置
TABLE_PROJECTS=your_projects_table_id
TABLE_TASKS=your_tasks_table_id
TABLE_KPI=your_kpi_table_id
TABLE_HEALTH=your_health_table_id
TABLE_LOGS=your_logs_table_id

# 视图 ID 配置
VIEW_TODAY=your_today_view_id
VIEW_WEEKLY=your_weekly_view_id
VIEW_BLOCKED=your_blocked_view_id
VIEW_REVIEW=your_review_view_id

# 路径配置
NOTEPLAN_VAULT_PATH=/path/to/your/noteplan/vault
OBSIDIAN_VAULT_PATH=/path/to/your/obsidian/vault
```

## 3. 测试配置

### 3.1 测试飞书连接
```bash
python scripts/bitable_client.py
```

### 3.2 测试今日同步
```bash
python scripts/today_sync.py
```

### 3.3 测试回写功能
```bash
python scripts/sync_back_done.py
```

### 3.4 测试健康周报
```bash
python scripts/health_weekly.py
```

## 4. 自动化配置

### 4.1 本地定时任务 (cron)
```bash
# 编辑 crontab
crontab -e

# 添加以下任务
# 每日 07:30 同步今日任务
30 7 * * * cd /path/to/pgs && python scripts/today_sync.py

# 每日 22:30 回写完成状态
30 22 * * * cd /path/to/pgs && python scripts/sync_back_done.py

# 每周六 10:00 生成健康周报
0 10 * * 6 cd /path/to/pgs && python scripts/health_weekly.py
```

### 4.2 GitHub Actions (推荐)
1. 创建 GitHub 仓库
2. 在仓库设置中添加 Secrets
3. 创建 `.github/workflows/daily_sync.yml`

## 5. 故障排除

### 5.1 常见问题

1. **飞书 API 权限不足**
   - 检查应用权限配置
   - 确认应用已发布

2. **表格 ID 错误**
   - 检查表格 URL 中的 ID
   - 确认表格已正确创建

3. **NotePlan URL Scheme 不工作**
   - 检查 NotePlan 是否已安装
   - 尝试手动打开 URL

4. **Obsidian 路径错误**
   - 检查 vault 路径配置
   - 确认目录结构正确

### 5.2 日志查看
```bash
# 查看今日同步日志
tail -f logs/today_sync.log

# 查看回写日志
tail -f logs/sync_back_done.log

# 查看健康周报日志
tail -f logs/health_weekly.log
```

## 6. 下一步

配置完成后，你可以：

1. **开始使用**：运行 `python scripts/today_sync.py` 测试系统
2. **自定义模板**：根据需要修改模板文件
3. **扩展功能**：添加新的脚本和功能
4. **监控运行**：定期检查日志和运行状态

如有问题，请查看 [故障排除文档](troubleshooting.md) 或提交 Issue。
