# 设置指南

本目录包含用于配置 Cursor Codex 和 Logseq 的脚本和说明。

## 📚 目录内容

- **Cursor Codex 设置** - 配置 Cursor 的技能系统
- **Logseq 大师级设置** - 完整的 Logseq 高级配置方案

---

# Cursor Codex 设置指南

本目录包含用于配置 Cursor Codex 的脚本和说明。

## 什么是 Codex？

Codex 是 Cursor 的技能系统，允许你安装和管理各种代码技能，扩展 AI 助手的能力。

## 快速开始

### 1. 运行设置脚本

```bash
chmod +x setup_codex.sh
./setup_codex.sh
```

### 2. 重新加载 shell 配置

根据你使用的 shell，运行以下命令之一：

**Bash:**
```bash
source ~/.bashrc
# 或
source ~/.bash_profile
```

**Zsh:**
```bash
source ~/.zshrc
```

**Fish:**
```bash
source ~/.config/fish/config.fish
```

### 3. 验证设置

```bash
echo $CODEX_HOME
```

应该输出：`/Users/mac/.codex`（或你设置的其他路径）

## 目录结构

设置完成后，Codex 的目录结构如下：

```
~/.codex/
├── skills/          # 技能目录
│   └── .system/     # 系统技能
└── config/          # 配置文件
    └── codex.json   # Codex 配置
```

## 安装技能

技能可以安装到 `$CODEX_HOME/skills` 目录中。每个技能通常是一个包含 `SKILL.md` 文件的目录。

### 示例：安装技能

```bash
# 从 GitHub 仓库安装
git clone https://github.com/username/skill-name.git $CODEX_HOME/skills/skill-name

# 或手动复制技能文件
cp -r /path/to/skill $CODEX_HOME/skills/
```

## 可用的技能类型

根据你的工作空间配置，以下技能类型可用：

- **refactor**: 代码重构助手
- **debug**: Bug 诊断和修复
- **review**: 代码审查
- **document**: 技术文档生成
- **commit**: Git 提交信息生成
- **skill**: 创建新技能

## 环境变量

- `CODEX_HOME`: Codex 的主目录（默认: `~/.codex`）

## 配置文件

配置文件位于 `$CODEX_HOME/config/codex.json`，包含以下选项：

- `version`: Codex 版本
- `skills_directory`: 技能目录路径
- `auto_load`: 是否自动加载技能
- `log_level`: 日志级别

## 故障排除

### 问题：环境变量未设置

**解决方案：**
1. 确保运行了设置脚本
2. 重新加载 shell 配置
3. 检查 shell 配置文件是否正确更新

### 问题：技能未加载

**解决方案：**
1. 检查技能是否在 `$CODEX_HOME/skills` 目录中
2. 确保技能目录包含有效的 `SKILL.md` 文件
3. 检查 `codex.json` 配置文件

### 问题：权限错误

**解决方案：**
```bash
chmod +x setup_codex.sh
chmod -R 755 $CODEX_HOME
```

## 更多信息

- Codex 技能文档：查看 `$CODEX_HOME/skills` 中的技能 README
- Cursor 文档：https://cursor.sh/docs

## 支持

如有问题，请检查：
1. Cursor 是否已更新到最新版本
2. 环境变量是否正确设置
3. 技能文件格式是否正确

---

# Logseq 大师级设置指南

## 🚀 快速开始

### 运行设置脚本

```bash
chmod +x setup_logseq_master.sh
./setup_logseq_master.sh
```

### 功能特性

大师级 Logseq 设置包含以下高级功能：

1. **🤖 AI 增强 (RAG)** - 基于笔记库的智能问答系统
2. **☁️ 高级同步** - Git + 云盘多端同步方案
3. **📚 Zotero 集成** - 文献管理和标注同步
4. **🔍 高级查询** - Datalog 查询模板和优化
5. **⚡ 性能优化** - 自动清理和性能调优脚本
6. **🎨 自定义样式** - 专业级 UI 定制
7. **🔌 插件推荐** - 精选插件列表和配置指南

### 详细文档

查看完整文档：**[LOGSEQ_MASTER_SETUP.md](./LOGSEQ_MASTER_SETUP.md)**

### 主要脚本

- `setup_logseq_master.sh` - 主设置脚本
- `~/.logseq-scripts/optimize.sh` - 性能优化脚本
- `~/.logseq-scripts/sync/sync.sh` - 同步脚本
- `~/.logseq-scripts/rag/index_notes.py` - RAG 向量化脚本

### 环境变量

设置完成后，以下环境变量将被配置：

- `LOGSEQ_HOME`: Logseq 笔记库目录（默认: `~/Documents/logseq`）
- `LOGSEQ_CONFIG`: Logseq 配置目录（默认: `~/Library/Application Support/logseq`）

### 快速验证

```bash
echo $LOGSEQ_HOME
echo $LOGSEQ_CONFIG
```

### 启动 Logseq

```bash
~/.logseq-scripts/quick-start.sh
```

---

## 📖 更多资源

- [Logseq 官方文档](https://logseq.com/docs)
- [Logseq 社区论坛](https://discuss.logseq.com)
- [Cursor 文档](https://cursor.sh/docs)
