# 🚀 快速开始指南

## 📌 第一步：了解现状

你当前的文件结构存在以下问题：
- ❌ 中英文混合命名
- ❌ 文件扁平化，缺乏层次
- ❌ 大文件（15GB）占用主目录
- ❌ 功能分散，难以查找

## 🎯 整理目标

打造一个：
- ✅ 清晰的功能分类
- ✅ 统一的命名规范
- ✅ 易于扩展的结构
- ✅ 专业的项目管理

## 🔧 使用整理工具

### 方式一：自动化脚本（推荐）

```bash
# 进入目录
cd /Users/mac/Documents/python

# 运行整理脚本
python3 reorganize_workspace.py
```

**推荐操作顺序：**
1. 先选择 `2` - 预览迁移（Dry Run）查看效果
2. 确认无误后，选择 `3` - 执行完整迁移
3. 检查结果，运行 `4` - 清理临时文件

### 方式二：手动整理

如果你想更精细的控制，可以手动执行：

```bash
# 1. 创建备份
cp -r /Users/mac/Documents/python /Users/mac/Documents/python_backup_$(date +%Y%m%d)

# 2. 创建新结构
mkdir -p 00-docs 01-core 02-projects 03-learning 04-research 05-personal 06-data 07-config 08-tests

# 3. 手动移动文件（示例）
mv PPT 01-core/automation/ppt_tools
mv projects 02-projects/active
mv 股市研究 04-research/financial/stock_research

# 4. 清理
find . -name ".DS_Store" -delete
find . -type d -name "__pycache__" -exec rm -rf {} +
```

## 📂 新结构速查表

| 编号 | 目录 | 用途 | 示例 |
|------|------|------|------|
| 00 | docs | 文档 | README、指南、规范 |
| 01 | core | 核心工具 | PPT工具、音频处理 |
| 02 | projects | 项目 | 进行中/已完成项目 |
| 03 | learning | 学习 | 练习题、教程 |
| 04 | research | 研究 | AI探索、学术研究 |
| 05 | personal | 个人 | 知识库、归档 |
| 06 | data | 数据 | 原始/处理/媒体文件 |
| 07 | config | 配置 | 环境变量、设置 |
| 08 | tests | 测试 | 单元/集成测试 |

## 🎨 命名规范

### 文件夹命名
```
✅ audio_transcription  # 小写+下划线
❌ AudioTranscription   # 驼峰式
❌ 音频转文字            # 中文
```

### 文件命名
```
✅ batch_processor.py   # 功能描述
✅ test_audio_utils.py  # 测试文件
❌ new.py               # 无意义命名
❌ 处理器.py             # 中文命名
```

## 💡 最佳实践

### 1. 每个主目录都有README
```markdown
# 01-core/README.md

核心工具库，包含：
- automation/ - 自动化工具
- media_processing/ - 媒体处理
- data_analysis/ - 数据分析
```

### 2. 使用.gitkeep保持空目录
```bash
touch 06-data/raw/.gitkeep
git add 06-data/raw/.gitkeep
```

### 3. 大文件使用Git LFS
```bash
# 安装Git LFS
brew install git-lfs
git lfs install

# 追踪大文件
git lfs track "*.m4a"
git lfs track "*.mp4"
git lfs track "*.pptx"

# 提交.gitattributes
git add .gitattributes
git commit -m "feat: add git lfs support"
```

### 4. 依赖管理
```bash
# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 导出依赖
pip freeze > requirements.txt

# 或使用poetry（推荐）
poetry init
poetry add requests pandas
```

## 🔍 常见问题

### Q: 大文件怎么处理？
A: 有三个方案：
1. 移到 `06-data/media/` 并加入 `.gitignore`
2. 使用 Git LFS 管理
3. 移到外部存储，使用软链接

### Q: Git历史会丢失吗？
A: 使用 `git mv` 而不是普通 `mv`：
```bash
git mv old_path new_path
git commit -m "refactor: reorganize structure"
```

### Q: 项目太多，如何归档？
A: 使用三级分类：
```
02-projects/
├── active/        # 正在开发
├── completed/     # 已完成
└── archived/      # 归档（6个月未动）
```

### Q: 如何快速查找文件？
A: 使用工具：
```bash
# 按名称查找
find . -name "*ppt*"

# 按内容查找
grep -r "function_name" .

# 使用fd（更快）
fd ppt

# 使用ripgrep（更快）
rg "function_name"
```

## 📊 效果对比

### 整理前
```
python/
├── PPT/
├── R分析/
├── claude code/
├── 办公能力/
├── 录音和视频转文本/  (15GB!)
└── ... 混乱的文件
```

### 整理后
```
python-workspace/
├── 00-docs/           # 清晰的文档
├── 01-core/           # 可复用工具
├── 02-projects/       # 项目管理
├── 06-data/           # 大文件隔离
└── ... 井然有序
```

## 🎯 下一步行动

1. ✅ 阅读 `FILE_REORGANIZATION_PLAN.md` 了解完整方案
2. ✅ 运行 `python3 reorganize_workspace.py` 执行整理
3. ✅ 更新 `.gitignore` → `mv .gitignore.new .gitignore`
4. ✅ 提交到Git：`git add -A && git commit -m "refactor: reorganize workspace"`
5. ✅ 定期维护（每月Review一次）

## 🆘 需要帮助？

如果遇到问题：
1. 查看 `reorganization_log.txt` 日志
2. 检查备份目录 `_backup_*`
3. 使用Git撤销：`git reset --hard`

---

**准备好了吗？开始整理你的工作区，迈向大师级文件管理！** 🚀
