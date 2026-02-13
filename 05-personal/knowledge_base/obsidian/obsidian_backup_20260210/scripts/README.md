# Logseq 自动整理脚本

## 📋 脚本列表

### 1. `organize-logseq.py` - 完整整理脚本

**功能**：
- ✅ 整理收件箱文件（根据标签自动分类）
- ✅ 归档旧文件（超过 90 天）
- ✅ 清理空文件
- ✅ 更新索引页面标签统计

**使用方法**：
```bash
python3 scripts/organize-logseq.py
```

### 2. `auto-archive.sh` - 快速归档脚本

**功能**：
- ✅ 快速归档超过 90 天的项目文件

**使用方法**：
```bash
./scripts/auto-archive.sh
# 或
bash scripts/auto-archive.sh
```

### 3. `quick-organize.sh` - 一键整理脚本

**功能**：
- ✅ 执行所有整理操作

**使用方法**：
```bash
./scripts/quick-organize.sh
```

## 🚀 快速开始

### 方法一：手动运行

```bash
# 进入知识库目录
cd /Users/mac/Documents/python/obsidian

# 运行完整整理
python3 scripts/organize-logseq.py

# 或运行快速整理
./scripts/quick-organize.sh
```

### 方法二：设置别名

在 `~/.zshrc` 或 `~/.bashrc` 中添加：

```bash
alias logseq-organize='cd /Users/mac/Documents/python/obsidian && python3 scripts/organize-logseq.py'
alias logseq-archive='cd /Users/mac/Documents/python/obsidian && bash scripts/auto-archive.sh'
alias logseq-quick='cd /Users/mac/Documents/python/obsidian && bash scripts/quick-organize.sh'
```

然后使用：
```bash
logseq-organize
logseq-archive
logseq-quick
```

### 方法三：设置定时任务

#### macOS (launchd)

创建 `~/Library/LaunchAgents/com.logseq.organize.plist`：

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.logseq.organize</string>
    <key>ProgramArguments</key>
    <array>
        <string>/usr/bin/python3</string>
        <string>/Users/mac/Documents/python/obsidian/scripts/organize-logseq.py</string>
    </array>
    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>2</integer>
        <key>Minute</key>
        <integer>0</integer>
    </dict>
</dict>
</plist>
```

加载：
```bash
launchctl load ~/Library/LaunchAgents/com.logseq.organize.plist
```

#### Linux (crontab)

```bash
crontab -e
```

添加：
```
0 2 * * * /usr/bin/python3 /path/to/scripts/organize-logseq.py
```

## 📖 详细文档

查看完整指南：
- [[05_Resources/Logseq自动整理指南|Logseq 自动整理指南]]

## ⚙️ 自定义配置

### 修改归档天数

编辑 `organize-logseq.py`：
```python
self.archive_days = 60  # 改为 60 天
```

### 修改标签映射

编辑 `organize-logseq.py`：
```python
tag_mapping = {
    'project': self.projects_dir,
    'area': self.areas_dir,
    'resource': self.resources_dir,
    'archive': self.archive_dir,
    # 添加自定义映射
}
```

## 🔍 故障排除

### 脚本无法运行

1. 检查 Python 版本：`python3 --version`
2. 检查脚本权限：`chmod +x scripts/*.sh`
3. 检查路径是否正确

### 文件移动失败

1. 确保 Logseq 已关闭
2. 检查目录权限
3. 确保目标目录存在

## 📊 输出说明

脚本运行后会显示：
- 📥 收件箱整理：移动的文件数
- 📦 归档文件：归档的文件数
- 🧹 清理空文件：清理的文件数
- 📊 标签统计：发现的标签数
