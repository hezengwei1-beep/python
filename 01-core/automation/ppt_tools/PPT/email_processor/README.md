# 📧 本地邮件处理系统

一个基于 Claude AI 的智能邮件处理系统，专为机械革命品牌售后服务团队设计。自动获取、分类、分析邮件并生成每日报告。

## ✨ 功能特点

- **智能分类**：使用 Claude AI 自动将邮件分类到 5 个业务类别
- **优先级识别**：自动识别紧急邮件和需要立即处理的事项
- **摘要生成**：为每封邮件生成简洁的摘要和要点
- **每日报告**：生成 Markdown 格式的每日邮件摘要报告
- **待办清单**：自动提取需要处理的事项，生成待办清单
- **本地存储**：使用 SQLite 数据库存储处理记录，避免重复处理

## 📁 项目结构

```
email_processor/
├── config/
│   ├── config.yaml           # 主配置文件
│   └── categories.yaml       # 分类规则配置
├── src/
│   ├── __init__.py
│   ├── email_fetcher.py      # 邮件获取模块
│   ├── email_classifier.py   # AI 分类模块
│   ├── email_summarizer.py   # 摘要生成模块
│   ├── report_generator.py   # 报告生成模块
│   ├── database.py           # 数据库操作
│   └── utils.py              # 工具函数
├── data/                     # 数据库和日志目录
├── output/
│   ├── daily_reports/        # 每日报告
│   └── action_items/         # 待办清单
├── tests/                    # 单元测试
├── main.py                   # 主程序入口
├── requirements.txt          # 依赖清单
├── .env.example              # 环境变量示例
└── README.md
```

## 🚀 快速开始

### 1. 安装依赖

```bash
# 进入项目目录
cd email_processor

# 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Linux/macOS
# 或 venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
# 复制环境变量示例文件
cp .env.example .env

# 编辑 .env 文件，填入真实配置
```

需要配置的变量：
- `EMAIL_USERNAME`: 邮箱地址
- `EMAIL_PASSWORD`: 邮箱密码或授权码
- `ANTHROPIC_API_KEY`: Claude API 密钥

### 3. 配置邮箱服务器

编辑 `config/config.yaml`，设置 IMAP 服务器信息：

```yaml
email:
  imap_server: "imap.163.com"  # 根据你的邮箱修改
  imap_port: 993
  use_ssl: true
```

### 4. 运行程序

```bash
# 测试运行（不实际处理）
python main.py --dry-run

# 处理最近 3 天的邮件
python main.py --days 3

# 显示详细日志
python main.py --verbose

# 查看所有选项
python main.py --help
```

## 📋 命令行选项

| 选项 | 说明 |
|------|------|
| `--days, -d` | 获取最近多少天的邮件（默认：7） |
| `--config, -c` | 指定配置文件路径 |
| `--output, -o` | 指定输出目录 |
| `--dry-run` | 干运行模式，只显示邮件数量 |
| `--verbose, -v` | 显示详细日志 |
| `--skip-fetch` | 跳过邮件获取，只处理已有数据 |
| `--list-folders` | 列出邮箱中的所有文件夹 |
| `--stats-only` | 只生成统计报告 |

## 📊 输出示例

### 每日报告

```markdown
# 📧 每日邮件摘要报告
> 生成时间：2025-01-31 09:00
> 邮件总数：45 封

## 📊 今日概览

今日共收到 45 封邮件，其中 3 封为高优先级，需要立即处理...

## 🔴 需要立即处理 (3 封)

- 🔴 **北美仓库缺货预警**
  - 发件人：warehouse@example.com
  - 要点：SKU-12345 库存告急；预计3天内断货
  - 建议：立即联系供应商补货
  - ⏰ 截止：2025-02-02

## 📬 待回复邮件 (5 封)
...

## 📁 按业务分类

### 🌎 北美业务 (12 封)
- 🔴 高优先级: 2 封
- 📬 需回复: 3 封
...
```

### 待办清单

```markdown
# 📝 待办事项清单

## 🔴 高优先级

| 状态 | 主题 | 发件人 | 分类 | 操作建议 | 截止日期 |
|:---:|:---|:---|:---|:---|:---|
| ⬜ | 北美仓库缺货预警 | warehouse@... | 海外仓 | 联系供应商补货 | 2025-02-02 |
```

## 🏷️ 邮件分类

系统支持 5 个业务分类：

| 分类代码 | 名称 | 说明 |
|---------|------|------|
| NA_BIZ | 北美业务 | 北美地区销售、客户服务 |
| SERVICE_CENTER | 自营服务中心 | 维修站运营管理 |
| PARTS | 零配件业务 | 配件采购、库存管理 |
| FINANCE | 财务相关 | 财务报表、付款发票 |
| OVERSEAS_WH | 海外仓 | 海外仓储物流 |

可在 `config/categories.yaml` 中自定义分类规则和关键词。

## 📧 常见邮箱配置

### 网易 163 邮箱
```yaml
email:
  imap_server: "imap.163.com"
  imap_port: 993
```
需要在邮箱设置中开启 IMAP 服务并获取授权码。

### QQ 邮箱
```yaml
email:
  imap_server: "imap.qq.com"
  imap_port: 993
```
需要在邮箱设置中开启 IMAP 服务并获取授权码。

### Gmail
```yaml
email:
  imap_server: "imap.gmail.com"
  imap_port: 993
```
需要开启"允许不太安全的应用"或使用应用专用密码。

## 💡 使用建议

1. **首次运行**：使用 `--dry-run` 模式确认邮件数量
2. **控制成本**：使用 `--days 1` 只处理当天邮件
3. **定期运行**：可配合 cron 设置每日自动运行
4. **自定义分类**：根据业务需求调整 `categories.yaml`

## 🔧 故障排除

### IMAP 连接失败
- 检查邮箱是否开启了 IMAP 服务
- 确认使用的是授权码而非登录密码
- 检查网络连接和防火墙设置

### API 调用失败
- 确认 ANTHROPIC_API_KEY 配置正确
- 检查 API 额度是否充足
- 查看日志文件获取详细错误信息

### 中文乱码
- 确保终端支持 UTF-8 编码
- 检查邮件原始编码是否正确

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！
