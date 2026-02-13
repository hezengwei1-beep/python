---
created: 2024-12-19
tags: [logseq, 自动整理, 知识管理, 自动化]
aliases: [Logseq整理, 自动归档, 内容整理]
---

# Logseq 自动整理指南

## 概述

本指南介绍如何自动整理 Logseq 中的内容，包括文件归档、标签整理、内容分类等功能，帮助你保持知识库的整洁和有序。

## 🎯 自动整理功能

### 1. 文件自动归档
- 自动将超过 90 天的项目文件移动到归档目录
- 根据创建日期和修改日期判断文件年龄
- 避免覆盖已存在的归档文件

### 2. 收件箱自动整理
- 根据标签自动将收件箱文件移动到对应目录
- 支持标签映射：`#project` → `03_Projects/`，`#area` → `04_Areas/` 等

### 3. 空文件清理
- 自动识别并清理空文件（少于 10 个字符）
- 保留有 frontmatter 的文件

### 4. 标签统计
- 自动收集所有标签并统计使用频率
- 更新索引页面的标签统计

## 📁 脚本文件说明

### Python 整理脚本

**位置**：`scripts/organize-logseq.py`

**功能**：
- 整理收件箱文件
- 归档旧文件
- 清理空文件
- 更新索引页面

**使用方法**：
```bash
# 直接运行
python3 scripts/organize-logseq.py

# 或使用可执行权限
./scripts/organize-logseq.py
```

### Shell 归档脚本

**位置**：`scripts/auto-archive.sh`

**功能**：
- 快速归档超过指定天数的项目文件
- 支持 macOS 和 Linux

**使用方法**：
```bash
# 运行归档脚本
./scripts/auto-archive.sh

# 或使用 bash
bash scripts/auto-archive.sh
```

## ⚙️ 配置自动整理

### 方法一：使用 Cron（Linux/macOS）

#### macOS 使用 launchd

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
    <key>StandardOutPath</key>
    <string>/tmp/logseq-organize.log</string>
    <key>StandardErrorPath</key>
    <string>/tmp/logseq-organize-error.log</string>
</dict>
</plist>
```

**加载定时任务**：
```bash
launchctl load ~/Library/LaunchAgents/com.logseq.organize.plist
```

**卸载定时任务**：
```bash
launchctl unload ~/Library/LaunchAgents/com.logseq.organize.plist
```

#### Linux 使用 Crontab

编辑 crontab：
```bash
crontab -e
```

添加以下行（每天凌晨 2 点运行）：
```cron
0 2 * * * /usr/bin/python3 /path/to/scripts/organize-logseq.py >> /tmp/logseq-organize.log 2>&1
```

### 方法二：使用 Logseq Git 插件

如果启用了 Git 自动提交，可以在 Git hooks 中添加整理脚本：

**位置**：`.git/hooks/pre-commit`

```bash
#!/bin/bash
# 在提交前自动整理
/path/to/scripts/organize-logseq.py
```

### 方法三：手动运行

创建快捷命令别名：

**在 `~/.zshrc` 或 `~/.bashrc` 中添加**：
```bash
alias logseq-organize='python3 /Users/mac/Documents/python/obsidian/scripts/organize-logseq.py'
alias logseq-archive='bash /Users/mac/Documents/python/obsidian/scripts/auto-archive.sh'
```

**使用**：
```bash
logseq-organize
logseq-archive
```

## 🔍 使用 Logseq 查询进行整理

### 查询模板

在 Logseq 中创建查询页面，使用以下查询模板：

#### 1. 查看收件箱待整理内容

在 Logseq 中输入：
```clojure
#+BEGIN_QUERY
{:title "📥 收件箱待整理"
 :query [:find (pull ?b [*])
         :where
         [?b :block/path ?p]
         [(contains? ?p "01_Inbox")]]
 :result-transform (fn [result]
                     (sort-by (fn [h]
                                (get h :block/created-at)) > result))
 :collapsed? false}
#+END_QUERY
```

#### 2. 查看待归档项目

```clojure
#+BEGIN_QUERY
{:title "📦 待归档项目"
 :query [:find (pull ?b [*])
         :where
         [?b :block/path ?p]
         [(contains? ?p "03_Projects")]
         [?b :block/created-at ?created]
         [(> (- (now) ?created) (* 90 86400000))]]
 :result-transform (fn [result]
                     (sort-by (fn [h]
                                (get h :block/created-at)) > result))
 :collapsed? false}
#+END_QUERY
```

#### 3. 查看孤立页面

```clojure
#+BEGIN_QUERY
{:title "🔗 孤立页面"
 :query [:find (pull ?p [*])
         :where
         [?p :block/page? true]
         (not-join [?p]
                   [?b :block/refs ?p])]
 :result-transform (fn [result]
                     (sort-by (fn [h]
                                (get h :block/name)) result))
 :collapsed? false}
#+END_QUERY
```

**使用方式**：
1. 在 Logseq 中创建新页面
2. 复制查询代码
3. 粘贴到页面中
4. Logseq 会自动执行查询并显示结果

## 📋 整理工作流

### 每日整理（5 分钟）

1. **检查收件箱**
   - 打开 `01_Inbox/` 目录
   - 快速浏览新文件
   - 添加标签：`#project`、`#area`、`#resource`
   - 运行整理脚本：`logseq-organize`

2. **更新待办事项**
   - 检查待办事项状态
   - 标记已完成的任务
   - 更新进行中的任务

### 每周整理（15 分钟）

1. **归档旧项目**
   - 运行归档脚本：`logseq-archive`
   - 检查归档结果
   - 更新项目索引

2. **清理孤立内容**
   - 使用查询查找孤立页面
   - 添加链接或归档

3. **标签整理**
   - 检查标签使用情况
   - 合并相似标签
   - 删除未使用的标签

### 每月整理（30 分钟）

1. **内容审查**
   - 回顾本月创建的笔记
   - 识别重复内容
   - 合并相关笔记

2. **知识图谱优化**
   - 检查知识连接
   - 添加缺失的链接
   - 优化块引用

3. **性能优化**
   - 清理大文件
   - 优化图片大小
   - 检查数据库大小

## 🎨 自定义整理规则

### 修改归档天数

编辑 `scripts/organize-logseq.py`：

```python
# 修改归档天数（默认 90 天）
self.archive_days = 60  # 改为 60 天
```

### 自定义标签映射

编辑 `scripts/organize-logseq.py`：

```python
tag_mapping = {
    'project': self.projects_dir,
    'area': self.areas_dir,
    'resource': self.resources_dir,
    'archive': self.archive_dir,
    'learning': self.resources_dir,  # 添加新映射
    'meeting': self.areas_dir,        # 添加新映射
}
```

### 自定义空文件判断

编辑 `scripts/organize-logseq.py`：

```python
def is_empty_file(self, file_path):
    """检查文件是否为空"""
    # 修改最小字符数（默认 10）
    min_chars = 20  # 改为 20 个字符
    # ...
```

## 🔧 故障排除

### 问题 1：脚本无法运行

**解决方案**：
```bash
# 检查 Python 版本
python3 --version

# 检查脚本权限
chmod +x scripts/organize-logseq.py

# 检查路径是否正确
cd /Users/mac/Documents/python/obsidian
python3 scripts/organize-logseq.py
```

### 问题 2：文件移动失败

**可能原因**：
- 文件正在被 Logseq 使用
- 权限不足
- 目标目录不存在

**解决方案**：
- 关闭 Logseq 后再运行脚本
- 检查目录权限
- 确保目标目录存在

### 问题 3：查询不显示结果

**解决方案**：
- 检查查询语法是否正确
- 确认 Logseq 已索引所有文件
- 重启 Logseq 重新索引

## 📊 整理效果监控

### 查看整理日志

```bash
# 查看整理输出
python3 scripts/organize-logseq.py

# 查看定时任务日志（macOS）
tail -f /tmp/logseq-organize.log

# 查看定时任务错误日志（macOS）
tail -f /tmp/logseq-organize-error.log
```

### 统计信息

整理脚本会输出以下统计：
- 收件箱整理文件数
- 归档文件数
- 清理空文件数
- 发现的标签数

## 🚀 高级功能

### 1. 自动标签建议

可以扩展脚本，根据内容自动建议标签：
- 分析文件内容关键词
- 匹配现有标签
- 提供标签建议

### 2. 重复内容检测

检测并标记重复内容：
- 使用文本相似度算法
- 识别重复块
- 提供合并建议

### 3. 知识图谱分析

分析知识连接：
- 识别关键节点
- 发现知识孤岛
- 建议连接

## 📖 相关资源

- [[05_Resources/Logseq专家设置指南|Logseq 专家设置指南]]
- [[00_Templates/Logseq自动整理查询|自动整理查询模板]]
- [[00_HOME/Index|返回主页]]

## 🔄 更新日志

- **2024-12-19**: 创建自动整理指南
  - 添加 Python 整理脚本
  - 添加 Shell 归档脚本
  - 添加查询模板
  - 添加定时任务配置

---
*创建于: 2024-12-19*  
*最后更新: 2024-12-19*
