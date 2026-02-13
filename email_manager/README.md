# 网易邮箱大师邮件管理工具

一个用于管理本地网易邮箱大师邮件的Python项目，提供邮件查看、文件夹管理、邮件搜索和批量操作等功能。

## 功能特性

- 📧 邮件管理：查看、搜索、分类邮件
- 📁 文件夹管理：创建、重命名、删除邮件文件夹
- 🔍 高级搜索：按多种条件筛选邮件
- 📊 邮件统计：统计邮件数量、大小分布
- 🔄 批量操作：批量移动、删除、标记邮件
- 📤 导出功能：导出邮件到不同格式

## 项目结构

```
email_manager/
├── README.md                 # 项目说明文档
├── requirements.txt          # Python依赖
├── config.yaml              # 配置文件
├── main.py                  # 主程序入口
├── src/
│   ├── __init__.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── email_client.py      # 邮件客户端
│   │   ├── folder_manager.py    # 文件夹管理
│   │   └── email_search.py      # 邮件搜索
│   ├── models/
│   │   ├── __init__.py
│   │   ├── email.py             # 邮件模型
│   │   └── folder.py            # 文件夹模型
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── config.py            # 配置工具
│   │   ├── logger.py            # 日志工具
│   │   └── helpers.py           # 辅助函数
│   └── ui/
│       ├── __init__.py
│       ├── console_ui.py        # 控制台界面
│       └── gui.py               # GUI界面（可选）
├── tests/
│   ├── __init__.py
│   ├── test_email.py
│   ├── test_folder.py
│   └── test_search.py
├── data/                      # 数据存储目录
│   ├── emails/                # 邮件缓存
│   └── folders/               # 文件夹结构
└── logs/                      # 日志目录
```

## 快速开始

### 环境要求

- Python 3.8+
- 操作系统：Windows/macOS/Linux

### 安装步骤

1. 克隆或下载项目
```bash
git clone <repository-url>
cd email_manager
```

2. 创建虚拟环境（推荐）
```bash
python -m venv venv
source venv/bin/activate  # Linux/macOS
# 或
venv\Scripts\activate  # Windows
```

3. 安装依赖
```bash
pip install -r requirements.txt
```

4. 配置项目
编辑 `config.yaml` 文件，设置网易邮箱大师的数据目录路径。

5. 运行程序
```bash
python main.py
```

## 配置说明

在 `config.yaml` 文件中进行配置：

```yaml
# 网易邮箱大师数据目录
email_client:
  data_directory: "~/Library/Application Support/MailMaster"
  cache_enabled: true
  cache_directory: "./data/emails"

# 文件夹设置
folders:
  default_folder: "inbox"
  auto_sync: true
  sync_interval: 300  # 秒

# 搜索设置
search:
  max_results: 1000
  default_page_size: 50

# 日志设置
logging:
  level: "INFO"
  file: "./logs/email_manager.log"
```

## 使用说明

### 命令行操作

启动程序后，可以使用以下命令：

- `list folders` - 列出所有文件夹
- `list emails [folder_name]` - 列出指定文件夹的邮件
- `search <keyword>` - 搜索邮件
- `show <email_id>` - 显示邮件详情
- `move <email_id> <target_folder>` - 移动邮件到目标文件夹
- `delete <email_id>` - 删除邮件
- `stats` - 显示邮件统计信息
- `help` - 显示帮助信息
- `exit` - 退出程序

### 示例

```bash
# 列出收件箱邮件
list emails inbox

# 搜索包含"项目"的邮件
search 项目

# 查看邮件详情
show 12345

# 将邮件移动到"工作"文件夹
move 12345 工作

# 删除邮件
delete 12345

# 查看统计信息
stats
```

## API参考

### EmailManager

主邮件管理类，提供所有核心功能。

```python
from src.core.email_client import EmailManager

manager = EmailManager()

# 获取所有文件夹
folders = manager.get_folders()

# 获取邮件列表
emails = manager.get_emails(folder_name="inbox", page=1, page_size=50)

# 搜索邮件
results = manager.search_emails(keyword="项目", folder=None)

# 移动邮件
manager.move_email(email_id, target_folder)

# 删除邮件
manager.delete_email(email_id)
```

### FolderManager

文件夹管理类，处理文件夹的创建、删除、重命名等操作。

```python
from src.core.folder_manager import FolderManager

folder_mgr = FolderManager()

# 创建文件夹
folder_mgr.create_folder("新文件夹")

# 重命名文件夹
folder_mgr.rename_folder("旧名称", "新名称")

# 删除文件夹
folder_mgr.delete_folder("文件夹名")
```

## 扩展功能

### 自定义搜索过滤器

可以创建自定义搜索过滤器来增强搜索功能：

```python
from src.core.email_search import EmailSearch

search = EmailSearch()

# 添加自定义过滤器
search.add_filter('sender_domain', lambda x: x.endswith('@company.com'))
results = search.execute(keyword="重要", filters=['sender_domain'])
```

### 数据导出

导出邮件到不同格式：

```python
from src.core.email_client import EmailManager

manager = EmailManager()

# 导出到CSV
manager.export_emails(folder="inbox", format="csv", output="inbox.csv")

# 导出到JSON
manager.export_emails(folder="inbox", format="json", output="inbox.json")
```

## 开发指南

### 添加新功能

1. 在 `src/core/` 目录下创建新的模块
2. 在 `src/models/` 中添加相应的数据模型
3. 更新 `src/ui/` 中的用户界面
4. 编写对应的测试用例

### 运行测试

```bash
pytest tests/
```

### 代码风格

遵循 PEP 8 代码规范，使用 ruff 进行代码检查：

```bash
ruff check src/
```

## 常见问题

### Q: 程序无法读取邮件数据
A: 请检查 `config.yaml` 中的 `data_directory` 路径是否正确，确保网易邮箱大师已关闭。

### Q: 搜索结果不完整
A: 检查搜索设置中的 `max_results` 参数，或分批进行搜索。

### Q: 如何备份数据？
A: 只需备份 `data/` 目录和 `config.yaml` 配置文件即可。

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

## 联系方式

如有问题，请通过以下方式联系：
- 提交 Issue
- 发送邮件至：[your-email@example.com]
