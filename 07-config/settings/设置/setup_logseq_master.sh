#!/bin/bash

# Logseq 大师级设置脚本
# 用于配置 Logseq 的高级功能和优化设置

set -e  # 遇到错误立即退出

echo "🚀 开始设置 Logseq 大师级配置..."
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 检测操作系统
OS="$(uname -s)"
case "${OS}" in
    Linux*)     MACHINE=Linux;;
    Darwin*)    MACHINE=Mac;;
    CYGWIN*)    MACHINE=Windows;;
    MINGW*)     MACHINE=Windows;;
    *)          MACHINE="UNKNOWN:${OS}"
esac

echo -e "${BLUE}📱 检测到操作系统: ${MACHINE}${NC}"

# 设置 Logseq 目录
if [ "$MACHINE" = "Mac" ]; then
    LOGSEQ_HOME="${LOGSEQ_HOME:-$HOME/Documents/logseq}"
    LOGSEQ_CONFIG="${LOGSEQ_CONFIG:-$HOME/Library/Application Support/logseq}"
elif [ "$MACHINE" = "Linux" ]; then
    LOGSEQ_HOME="${LOGSEQ_HOME:-$HOME/Documents/logseq}"
    LOGSEQ_CONFIG="${LOGSEQ_CONFIG:-$HOME/.config/logseq}"
else
    LOGSEQ_HOME="${LOGSEQ_HOME:-$HOME/Documents/logseq}"
    LOGSEQ_CONFIG="${LOGSEQ_CONFIG:-$HOME/AppData/Roaming/logseq}"
fi

echo -e "${BLUE}📁 Logseq 笔记库目录: ${LOGSEQ_HOME}${NC}"
echo -e "${BLUE}📁 Logseq 配置目录: ${LOGSEQ_CONFIG}${NC}"

# 创建必要的目录结构
echo ""
echo -e "${YELLOW}📂 创建目录结构...${NC}"
mkdir -p "$LOGSEQ_HOME"
mkdir -p "$LOGSEQ_HOME/journals"
mkdir -p "$LOGSEQ_HOME/pages"
mkdir -p "$LOGSEQ_HOME/assets"
mkdir -p "$LOGSEQ_HOME/.git"  # 用于版本控制
mkdir -p "$LOGSEQ_CONFIG"
mkdir -p "$LOGSEQ_CONFIG/plugins"
mkdir -p "$LOGSEQ_CONFIG/custom.css"
mkdir -p "$HOME/.logseq-scripts"  # 自定义脚本目录

echo -e "${GREEN}✅ 目录结构已创建${NC}"

# 检测使用的 shell
SHELL_NAME=$(basename "$SHELL")
SHELL_CONFIG=""

case "$SHELL_NAME" in
    bash)
        SHELL_CONFIG="$HOME/.bashrc"
        if [ -f "$HOME/.bash_profile" ]; then
            SHELL_CONFIG="$HOME/.bash_profile"
        fi
        ;;
    zsh)
        SHELL_CONFIG="$HOME/.zshrc"
        ;;
    fish)
        SHELL_CONFIG="$HOME/.config/fish/config.fish"
        ;;
    *)
        echo -e "${YELLOW}⚠️  未识别的 shell: $SHELL_NAME${NC}"
        SHELL_CONFIG=""
        ;;
esac

# 设置环境变量
if [ -n "$SHELL_CONFIG" ]; then
    if grep -q "LOGSEQ_HOME" "$SHELL_CONFIG" 2>/dev/null; then
        echo -e "${YELLOW}ℹ️  LOGSEQ_HOME 已在 $SHELL_CONFIG 中设置${NC}"
    else
        echo "" >> "$SHELL_CONFIG"
        echo "# Logseq 大师级配置" >> "$SHELL_CONFIG"
        echo "export LOGSEQ_HOME=\"$LOGSEQ_HOME\"" >> "$SHELL_CONFIG"
        echo "export LOGSEQ_CONFIG=\"$LOGSEQ_CONFIG\"" >> "$SHELL_CONFIG"
        echo -e "${GREEN}✅ 已添加环境变量到 $SHELL_CONFIG${NC}"
    fi
fi

# 创建 Logseq 配置文件
echo ""
echo -e "${YELLOW}⚙️  创建配置文件...${NC}"

CONFIG_FILE="$LOGSEQ_CONFIG/config.edn"
if [ ! -f "$CONFIG_FILE" ]; then
    cat > "$CONFIG_FILE" <<'EOF'
;; Logseq 大师级配置文件
{
  ;; 编辑器设置
  :editor/command-trigger ">"
  :editor/auto-save? true
  :editor/preferred-format :markdown
  :editor/block-format :markdown
  
  ;; 页面设置
  :page/name-format :first-child
  :page/name-format-template ""
  
  ;; 功能开关
  :feature/enable-flashcards? true
  :feature/enable-journals? true
  :feature/enable-block-timestamps? true
  :feature/enable-timetracking? true
  :feature/enable-encryption? false
  
  ;; 同步设置（需要 Logseq Sync 订阅）
  :sync/enabled? false
  
  ;; 外观设置
  :ui/theme :light
  :ui/custom-css-theme ""
  :ui/wide-mode? true
  :ui/show-brackets? true
  :ui/date-format "yyyy-MM-dd"
  :ui/date-formatter "MMM do, yyyy"
  
  ;; 性能优化
  :performance/max-db-size 1000
  :performance/enable-graph-optimization? true
  
  ;; 搜索设置
  :search/default-filter ""
  :search/result-format :markdown
  
  ;; 导出设置
  :export/bullet-indentation :tab
  :export/keep-block-id? false
  
  ;; 插件设置
  :plugin/installed-plugins []
  :plugin/enabled-plugins []
}
EOF
    echo -e "${GREEN}✅ 已创建配置文件: $CONFIG_FILE${NC}"
else
    echo -e "${YELLOW}ℹ️  配置文件已存在: $CONFIG_FILE${NC}"
fi

# 创建自定义 CSS 文件
CUSTOM_CSS="$LOGSEQ_CONFIG/custom.css"
if [ ! -f "$CUSTOM_CSS" ]; then
    cat > "$CUSTOM_CSS" <<'EOF'
/* Logseq 大师级自定义样式 */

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

/* 优化任务列表 */
.task-list-item {
  margin: 4px 0;
}

.task-list-item.done {
  opacity: 0.6;
  text-decoration: line-through;
}

/* 优化页面标题 */
.page-title {
  font-weight: 600;
  font-size: 1.5em;
  margin-bottom: 16px;
}

/* 优化时间戳 */
.timestamp {
  color: #666;
  font-size: 0.85em;
}
EOF
    echo -e "${GREEN}✅ 已创建自定义样式文件: $CUSTOM_CSS${NC}"
else
    echo -e "${YELLOW}ℹ️  自定义样式文件已存在: $CUSTOM_CSS${NC}"
fi

# 创建高级查询模板
QUERIES_DIR="$LOGSEQ_HOME/pages/queries"
mkdir -p "$QUERIES_DIR"

cat > "$QUERIES_DIR/高级查询模板.md" <<'EOF'
# 高级查询模板

## 按标签查找所有任务
```clojure
{:title "待办任务"
 :query [:find (pull ?b [*])
         :where
         [?b :block/marker ?m]
         [(contains? #{"TODO" "DOING" "LATER"} ?m)]
         [?b :block/page ?p]
         [?p :block/name ?name]]}
```

## 查找最近 7 天的日记
```clojure
{:title "最近一周的日记"
 :query [:find (pull ?b [*])
         :where
         [?b :block/page ?p]
         [?p :block/journal? true]
         [?b :block/created-at ?created]
         [(> ?created #inst "2024-01-01")]]}
```

## 查找所有带特定标签的块
```clojure
{:title "标签查询"
 :query [:find (pull ?b [*])
         :where
         [?b :block/refs ?ref]
         [?ref :block/name "标签名"]]}
```

## 查找未完成的引用
```clojure
{:title "未完成的引用"
 :query [:find (pull ?b [*])
         :where
         [?b :block/refs ?ref]
         (not [?b :block/marker "DONE"])]}
```
EOF
echo -e "${GREEN}✅ 已创建高级查询模板${NC}"

# 创建 RAG 配置模板（需要手动配置）
RAG_DIR="$HOME/.logseq-scripts/rag"
mkdir -p "$RAG_DIR"

cat > "$RAG_DIR/README.md" <<'EOF'
# Logseq RAG 配置指南

## 概述
RAG (检索增强生成) 可以让 AI 基于你的 Logseq 笔记库进行智能问答。

## 前置要求
1. Supabase 账户（用于向量数据库）
2. OpenAI API Key 或本地 LLM
3. Python 3.8+

## 安装步骤

### 1. 安装依赖
```bash
pip install openai supabase langchain logseq
```

### 2. 配置 Supabase
- 在 Supabase 项目中启用 `pgvector` 扩展
- 创建用于存储文档和向量的表

### 3. 配置 API Keys
在 `.env` 文件中设置：
```
OPENAI_API_KEY=your_key_here
SUPABASE_URL=your_url_here
SUPABASE_KEY=your_key_here
```

### 4. 运行向量化脚本
```bash
python $HOME/.logseq-scripts/rag/index_notes.py
```

## 使用
通过 Logseq 插件或命令行与你的笔记库对话。
EOF

cat > "$RAG_DIR/index_notes.py" <<'PYTHON'
#!/usr/bin/env python3
"""
Logseq 笔记向量化脚本
将 Logseq 笔记转换为向量并存储到 Supabase
"""

import os
import json
from pathlib import Path
from dotenv import load_dotenv
from supabase import create_client, Client
from openai import OpenAI

load_dotenv()

# 配置
LOGSEQ_HOME = os.getenv("LOGSEQ_HOME", os.path.expanduser("~/Documents/logseq"))
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

def get_logseq_blocks():
    """读取 Logseq 笔记块"""
    blocks = []
    pages_dir = Path(LOGSEQ_HOME) / "pages"
    journals_dir = Path(LOGSEQ_HOME) / "journals"
    
    for md_file in list(pages_dir.glob("*.md")) + list(journals_dir.glob("*.md")):
        with open(md_file, 'r', encoding='utf-8') as f:
            content = f.read()
            blocks.append({
                "file": str(md_file),
                "content": content
            })
    
    return blocks

def get_embedding(text: str) -> list:
    """获取文本的向量嵌入"""
    client = OpenAI(api_key=OPENAI_API_KEY)
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=text
    )
    return response.data[0].embedding

def main():
    print("🚀 开始索引 Logseq 笔记...")
    
    # 初始化 Supabase
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    
    # 获取所有笔记块
    blocks = get_logseq_blocks()
    print(f"📝 找到 {len(blocks)} 个文件")
    
    # 处理每个块
    for i, block in enumerate(blocks):
        print(f"处理 {i+1}/{len(blocks)}: {block['file']}")
        
        # 获取向量
        embedding = get_embedding(block['content'])
        
        # 存储到 Supabase
        supabase.table('logseq_notes').insert({
            'file_path': block['file'],
            'content': block['content'],
            'embedding': embedding
        }).execute()
    
    print("✅ 索引完成！")

if __name__ == "__main__":
    main()
PYTHON

chmod +x "$RAG_DIR/index_notes.py"
echo -e "${GREEN}✅ 已创建 RAG 配置模板${NC}"

# 创建 Zotero 集成脚本
ZOTERO_DIR="$HOME/.logseq-scripts/zotero"
mkdir -p "$ZOTERO_DIR"

cat > "$ZOTERO_DIR/README.md" <<'EOF'
# Logseq-Zotero 集成指南

## 安装 logseq-zotero 插件

### 方法 1: 通过 Logseq 市场安装
1. 打开 Logseq
2. 进入 Settings > Plugins
3. 搜索 "Zotero"
4. 点击安装

### 方法 2: 手动安装
```bash
cd $LOGSEQ_CONFIG/plugins
git clone https://github.com/aljedaxi/logseq-zotero.git
```

## 配置
1. 在 Logseq 中打开插件设置
2. 配置 Zotero 数据目录路径
3. 设置同步选项

## 使用
- 在 Logseq 中使用 `{{zotero-import "citation-key"}}` 导入文献
- 自动同步 Zotero 标注到 Logseq
EOF
echo -e "${GREEN}✅ 已创建 Zotero 集成指南${NC}"

# 创建同步脚本
SYNC_DIR="$HOME/.logseq-scripts/sync"
mkdir -p "$SYNC_DIR"

cat > "$SYNC_DIR/sync.sh" <<'EOF'
#!/bin/bash
# Logseq 同步脚本（适用于 Google Drive 等云盘）

LOGSEQ_HOME="${LOGSEQ_HOME:-$HOME/Documents/logseq}"
BACKUP_DIR="${BACKUP_DIR:-$HOME/Documents/logseq-backup}"

echo "🔄 开始同步 Logseq..."

# 创建备份
mkdir -p "$BACKUP_DIR"
rsync -av --delete "$LOGSEQ_HOME/" "$BACKUP_DIR/"

# 如果使用 Git 进行版本控制
if [ -d "$LOGSEQ_HOME/.git" ]; then
    cd "$LOGSEQ_HOME"
    git add .
    git commit -m "Auto sync: $(date +%Y-%m-%d\ %H:%M:%S)" || true
    git push || echo "⚠️  Git push 失败，请检查远程仓库配置"
fi

echo "✅ 同步完成！"
EOF

chmod +x "$SYNC_DIR/sync.sh"
echo -e "${GREEN}✅ 已创建同步脚本${NC}"

# 创建 Git 初始化脚本（用于版本控制）
if [ ! -d "$LOGSEQ_HOME/.git" ]; then
    echo ""
    echo -e "${YELLOW}📦 初始化 Git 仓库（用于版本控制）...${NC}"
    cd "$LOGSEQ_HOME"
    git init
    cat > .gitignore <<'GITIGNORE'
# Logseq 忽略文件
.DS_Store
*.bak
logseq/bak/
logseq/.recycle/
logseq/metadata.edn
logseq/version-files/
GITIGNORE
    git add .gitignore
    git commit -m "Initial commit: Logseq notes"
    echo -e "${GREEN}✅ Git 仓库已初始化${NC}"
fi

# 创建性能优化脚本
cat > "$HOME/.logseq-scripts/optimize.sh" <<'EOF'
#!/bin/bash
# Logseq 性能优化脚本

LOGSEQ_HOME="${LOGSEQ_HOME:-$HOME/Documents/logseq}"
LOGSEQ_CONFIG="${LOGSEQ_CONFIG:-$HOME/Library/Application Support/logseq}"

echo "🔧 开始优化 Logseq 性能..."

# 清理备份文件
if [ -d "$LOGSEQ_HOME/logseq/bak" ]; then
    echo "🗑️  清理旧备份文件..."
    find "$LOGSEQ_HOME/logseq/bak" -type f -mtime +30 -delete
    echo "✅ 备份文件已清理"
fi

# 清理回收站
if [ -d "$LOGSEQ_HOME/logseq/.recycle" ]; then
    echo "🗑️  清理回收站..."
    find "$LOGSEQ_HOME/logseq/.recycle" -type f -mtime +7 -delete
    echo "✅ 回收站已清理"
fi

# 优化数据库
echo "💾 优化数据库..."
# 这里可以添加数据库优化命令

echo "✅ 优化完成！"
EOF

chmod +x "$HOME/.logseq-scripts/optimize.sh"
echo -e "${GREEN}✅ 已创建性能优化脚本${NC}"

# 创建快速启动脚本
cat > "$HOME/.logseq-scripts/quick-start.sh" <<'EOF'
#!/bin/bash
# Logseq 快速启动脚本

LOGSEQ_HOME="${LOGSEQ_HOME:-$HOME/Documents/logseq}"

# 检查 Logseq 是否已安装
if command -v logseq &> /dev/null; then
    logseq "$LOGSEQ_HOME"
elif [ -d "/Applications/Logseq.app" ]; then
    open -a Logseq "$LOGSEQ_HOME"
else
    echo "⚠️  未找到 Logseq，请先安装 Logseq"
    echo "下载地址: https://logseq.com"
fi
EOF

chmod +x "$HOME/.logseq-scripts/quick-start.sh"
echo -e "${GREEN}✅ 已创建快速启动脚本${NC}"

# 创建插件推荐列表
cat > "$LOGSEQ_HOME/pages/推荐插件.md" <<'EOF'
# Logseq 大师级推荐插件

## 核心插件

### 1. **logseq-zotero**
- **功能**: Zotero 文献管理集成
- **用途**: 自动同步文献和标注
- **安装**: 通过 Logseq 市场安装

### 2. **logseq-tags**
- **功能**: 增强标签管理
- **用途**: 更好的标签组织和搜索

### 3. **logseq-draw**
- **功能**: 绘图工具
- **用途**: 在笔记中绘制图表和草图

### 4. **logseq-kanban**
- **功能**: 看板视图
- **用途**: 项目管理可视化

### 5. **logseq-calendar**
- **功能**: 日历视图
- **用途**: 时间管理和日程规划

## AI 增强插件

### 6. **logseq-openai**
- **功能**: OpenAI 集成
- **用途**: AI 辅助写作和总结

### 7. **logseq-awesome-ui**
- **功能**: UI 增强
- **用途**: 美化界面和提升体验

## 开发工具

### 8. **logseq-dev-tools**
- **功能**: 开发者工具
- **用途**: 调试和开发自定义功能
EOF
echo -e "${GREEN}✅ 已创建插件推荐列表${NC}"

# 创建使用指南
cat > "$LOGSEQ_HOME/pages/使用指南.md" <<'EOF'
# Logseq 大师级使用指南

## 快速开始

### 1. 基本操作
- `[[页面名]]` - 创建页面链接
- `#标签` - 创建标签
- `{{renderer :blockref, 块ID}}` - 引用块
- `{{query 查询语句}}` - 高级查询

### 2. 块操作
- `Ctrl+Shift+Up/Down` - 移动块
- `Ctrl+Shift+Enter` - 创建同级块
- `Tab/Shift+Tab` - 缩进/取消缩进

### 3. 高级功能
- 使用 Datalog 查询进行复杂搜索
- 使用模板快速创建页面
- 使用插件扩展功能

## 工作流建议

### 每日工作流
1. 在日记中记录当天计划
2. 使用标签组织任务
3. 使用块引用连接相关想法
4. 定期回顾和整理

### 知识管理
1. 使用 MOC (Map of Content) 组织知识
2. 建立标签体系
3. 定期进行知识关联
4. 使用查询发现隐藏连接

## 性能优化
定期运行优化脚本：
```bash
~/.logseq-scripts/optimize.sh
```

## 同步方案
使用同步脚本保持多端同步：
```bash
~/.logseq-scripts/sync.sh
```
EOF
echo -e "${GREEN}✅ 已创建使用指南${NC}"

echo ""
echo -e "${GREEN}✨ Logseq 大师级设置完成！${NC}"
echo ""
echo -e "${BLUE}📝 下一步：${NC}"
echo ""
echo "1. 重新加载 shell 配置："
if [ -n "$SHELL_CONFIG" ]; then
    echo -e "   ${YELLOW}source $SHELL_CONFIG${NC}"
fi
echo ""
echo "2. 验证环境变量："
echo -e "   ${YELLOW}echo \$LOGSEQ_HOME${NC}"
echo ""
echo "3. 启动 Logseq："
echo -e "   ${YELLOW}~/.logseq-scripts/quick-start.sh${NC}"
echo ""
echo "4. 配置 RAG（可选）："
echo -e "   ${YELLOW}查看 ~/.logseq-scripts/rag/README.md${NC}"
echo ""
echo "5. 安装推荐插件："
echo -e "   ${YELLOW}在 Logseq 中打开 Settings > Plugins${NC}"
echo ""
echo -e "${BLUE}📚 更多信息请查看：${NC}"
echo "   - 使用指南: $LOGSEQ_HOME/pages/使用指南.md"
echo "   - 推荐插件: $LOGSEQ_HOME/pages/推荐插件.md"
echo "   - 高级查询: $LOGSEQ_HOME/pages/queries/高级查询模板.md"
echo ""