# Logseq 大师级设置指南

本指南提供 Logseq 的完整大师级配置方案，包括 AI 增强、同步方案、文献管理和性能优化。

## 🚀 快速开始

### 1. 运行设置脚本

```bash
chmod +x setup_logseq_master.sh
./setup_logseq_master.sh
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
echo $LOGSEQ_HOME
echo $LOGSEQ_CONFIG
```

## 📁 目录结构

设置完成后，Logseq 的目录结构如下：

```
~/
├── Documents/
│   └── logseq/              # 笔记库主目录
│       ├── journals/         # 日记
│       ├── pages/            # 页面
│       │   ├── queries/      # 高级查询模板
│       │   ├── 使用指南.md
│       │   └── 推荐插件.md
│       ├── assets/           # 附件
│       └── .git/             # Git 版本控制
│
├── Library/Application Support/logseq/  # macOS 配置目录
│   ├── config.edn            # 主配置文件
│   ├── custom.css            # 自定义样式
│   └── plugins/              # 插件目录
│
└── .logseq-scripts/          # 自定义脚本
    ├── rag/                  # RAG 配置
    ├── zotero/               # Zotero 集成
    ├── sync/                 # 同步脚本
    ├── optimize.sh           # 性能优化
    └── quick-start.sh        # 快速启动
```

## 🎯 核心功能配置

### 1. AI 增强：RAG 知识助手

RAG (检索增强生成) 让 AI 能够基于你的笔记库进行智能问答。

#### 前置要求
- Supabase 账户（用于向量数据库）
- OpenAI API Key 或本地 LLM
- Python 3.8+

#### 安装步骤

1. **安装依赖**
```bash
pip install openai supabase langchain logseq python-dotenv
```

2. **配置 Supabase**
   - 在 Supabase 项目中启用 `pgvector` 扩展
   - 创建表用于存储文档和向量：
   ```sql
   CREATE TABLE logseq_notes (
     id SERIAL PRIMARY KEY,
     file_path TEXT,
     content TEXT,
     embedding vector(1536),
     created_at TIMESTAMP DEFAULT NOW()
   );
   ```

3. **配置环境变量**
   创建 `~/.logseq-scripts/rag/.env` 文件：
   ```
   OPENAI_API_KEY=your_key_here
   SUPABASE_URL=your_url_here
   SUPABASE_KEY=your_key_here
   LOGSEQ_HOME=~/Documents/logseq
   ```

4. **运行向量化脚本**
```bash
python ~/.logseq-scripts/rag/index_notes.py
```

#### 使用
通过 Logseq 插件或命令行与你的笔记库对话。

### 2. 高级同步方案

#### 方案 A: Git + 云盘（推荐）

1. **初始化 Git 仓库**（脚本已自动完成）
```bash
cd $LOGSEQ_HOME
git remote add origin your-repo-url
git push -u origin main
```

2. **设置自动同步**
```bash
# 添加到 crontab（每天自动同步）
crontab -e
# 添加以下行：
0 2 * * * ~/.logseq-scripts/sync/sync.sh
```

#### 方案 B: 云盘直接同步

1. **将笔记库放在云盘目录**
```bash
# 例如：Google Drive
mv $LOGSEQ_HOME ~/Google\ Drive/logseq
export LOGSEQ_HOME=~/Google\ Drive/logseq
```

2. **移动端同步（Android）**
   - 使用 Autosync 等应用
   - 配置自动同步规则

### 3. Zotero 文献管理集成

#### 安装 logseq-zotero 插件

**方法 1: 通过 Logseq 市场**
1. 打开 Logseq
2. 进入 Settings > Plugins
3. 搜索 "Zotero"
4. 点击安装

**方法 2: 手动安装**
```bash
cd $LOGSEQ_CONFIG/plugins
git clone https://github.com/aljedaxi/logseq-zotero.git
```

#### 配置
1. 在 Logseq 中打开插件设置
2. 配置 Zotero 数据目录路径（通常在 `~/Zotero`）
3. 设置同步选项

#### 使用
- 在 Logseq 中使用 `{{zotero-import "citation-key"}}` 导入文献
- 自动同步 Zotero 标注到 Logseq
- 在笔记中引用文献并自动生成引用列表

### 4. 高级查询与页面管理

#### Datalog 查询示例

**查找所有待办任务：**
```clojure
{:title "待办任务"
 :query [:find (pull ?b [*])
         :where
         [?b :block/marker ?m]
         [(contains? #{"TODO" "DOING" "LATER"} ?m)]]}
```

**查找最近 7 天的日记：**
```clojure
{:title "最近一周的日记"
 :query [:find (pull ?b [*])
         :where
         [?b :block/page ?p]
         [?p :block/journal? true]
         [?b :block/created-at ?created]
         [(> ?created #inst "2024-01-01")]]}
```

**查找所有带特定标签的块：**
```clojure
{:title "标签查询"
 :query [:find (pull ?b [*])
         :where
         [?b :block/refs ?ref]
         [?ref :block/name "标签名"]]}
```

#### 使用查询
在 Logseq 中使用 `{{query 查询语句}}` 来显示查询结果。

### 5. 性能优化

#### 定期清理
运行优化脚本：
```bash
~/.logseq-scripts/optimize.sh
```

#### 手动优化
1. **清理备份文件**
```bash
find $LOGSEQ_HOME/logseq/bak -type f -mtime +30 -delete
```

2. **清理回收站**
```bash
find $LOGSEQ_HOME/logseq/.recycle -type f -mtime +7 -delete
```

3. **优化大文件**
   - 避免在单个页面中放置过大的附件
   - 将大文件存储在外部，使用链接引用

## 🎨 自定义样式

编辑 `$LOGSEQ_CONFIG/custom.css` 来自定义 Logseq 外观。

### 示例样式

```css
/* 优化代码块显示 */
.code-editor {
  font-family: 'Fira Code', 'Consolas', monospace;
  font-size: 14px;
}

/* 优化引用块 */
.block-ref {
  border-left: 3px solid #4a9eff;
  padding-left: 8px;
  background-color: rgba(74, 158, 255, 0.05);
}

/* 优化标签显示 */
.tag {
  background-color: #e8f4f8;
  border-radius: 4px;
  padding: 2px 6px;
  font-size: 0.9em;
}
```

## 🔌 推荐插件

### 核心插件

1. **logseq-zotero** - Zotero 文献管理集成
2. **logseq-tags** - 增强标签管理
3. **logseq-draw** - 绘图工具
4. **logseq-kanban** - 看板视图
5. **logseq-calendar** - 日历视图

### AI 增强插件

6. **logseq-openai** - OpenAI 集成
7. **logseq-awesome-ui** - UI 增强

### 开发工具

8. **logseq-dev-tools** - 开发者工具

## 📖 使用技巧

### 基本操作

- `[[页面名]]` - 创建页面链接
- `#标签` - 创建标签
- `{{renderer :blockref, 块ID}}` - 引用块
- `{{query 查询语句}}` - 高级查询

### 块操作

- `Ctrl+Shift+Up/Down` - 移动块
- `Ctrl+Shift+Enter` - 创建同级块
- `Tab/Shift+Tab` - 缩进/取消缩进

### 工作流建议

#### 每日工作流
1. 在日记中记录当天计划
2. 使用标签组织任务
3. 使用块引用连接相关想法
4. 定期回顾和整理

#### 知识管理
1. 使用 MOC (Map of Content) 组织知识
2. 建立标签体系
3. 定期进行知识关联
4. 使用查询发现隐藏连接

## 🔧 故障排除

### 问题：Logseq 启动缓慢

**解决方案：**
1. 运行优化脚本清理旧文件
2. 检查是否有过大的附件文件
3. 减少启用的插件数量

### 问题：同步失败

**解决方案：**
1. 检查网络连接
2. 验证 Git 远程仓库配置
3. 检查文件权限

### 问题：插件无法加载

**解决方案：**
1. 检查插件目录权限
2. 查看 Logseq 控制台错误信息
3. 确保插件版本兼容

### 问题：RAG 功能不工作

**解决方案：**
1. 验证 API Keys 是否正确
2. 检查 Supabase 表结构
3. 确保已运行向量化脚本

## 📚 更多资源

- [Logseq 官方文档](https://logseq.com/docs)
- [Logseq 社区论坛](https://discuss.logseq.com)
- [Logseq 插件市场](https://github.com/logseq/logseq)
- [Datalog 查询文档](https://docs.logseq.com/#/page/advanced%20queries)

## 🎓 进阶学习

### 开发自定义插件

1. **环境搭建**
```bash
npm install -g pnpm
cd $LOGSEQ_CONFIG/plugins
logseq dev
```

2. **创建插件**
```bash
npx @logseq/cli create-plugin my-plugin
```

3. **开发模式**
在 Logseq 中启用开发者模式来加载本地插件。

### 自动化脚本

创建自定义脚本来自动化常见任务：

```bash
#!/bin/bash
# 示例：自动生成每日总结
# 保存为 ~/.logseq-scripts/daily-summary.sh
```

## 💡 最佳实践

1. **定期备份** - 使用 Git 或云盘同步
2. **组织标签** - 建立一致的标签体系
3. **使用模板** - 为常见页面类型创建模板
4. **定期回顾** - 每周回顾和整理笔记
5. **性能监控** - 定期运行优化脚本

## 📞 支持

如有问题，请检查：
1. Logseq 是否已更新到最新版本
2. 环境变量是否正确设置
3. 配置文件格式是否正确
4. 插件是否兼容当前版本

---

**享受你的 Logseq 大师级体验！** 🚀