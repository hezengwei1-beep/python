# 🌳 Git工作流指南 - 大师级实践

## 📌 重组项目时的Git策略

### 方式一：保留完整历史（推荐）

使用 `git mv` 保留文件历史：

```bash
# 1. 确保工作区干净
git status

# 2. 创建新分支（安全起见）
git checkout -b refactor/reorganize-workspace

# 3. 使用git mv移动文件
git mv PPT 01-core/automation/ppt_tools
git mv projects 02-projects/active
git mv 股市研究 04-research/financial/stock_research

# 4. 提交（保留历史）
git commit -m "refactor: reorganize workspace structure

- Move PPT tools to 01-core/automation/ppt_tools
- Move projects to 02-projects/active
- Move stock research to 04-research/financial
- Improve naming conventions and hierarchy"

# 5. 合并到主分支
git checkout main
git merge refactor/reorganize-workspace
```

### 方式二：全新开始

如果历史不重要，可以重新初始化：

```bash
# 1. 备份.git目录
cp -r .git .git_backup

# 2. 执行重组（使用脚本或手动）
python3 reorganize_workspace.py

# 3. 重新初始化Git
rm -rf .git
git init
git add .
git commit -m "feat: initialize reorganized workspace"

# 4. 如果需要，添加远程仓库
git remote add origin <your-repo-url>
git push -u origin main --force  # 注意：会覆盖远程历史
```

## 🎯 提交规范（Conventional Commits）

### 提交消息格式

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Type类型

```bash
feat:     # 新功能
fix:      # 修复bug
refactor: # 重构（不改变功能）
docs:     # 文档更新
style:    # 代码格式（不影响功能）
test:     # 添加测试
chore:    # 构建/工具变动
perf:     # 性能优化
```

### 示例

```bash
# 功能添加
git commit -m "feat(ppt): add batch processing capability"

# Bug修复
git commit -m "fix(audio): resolve transcription encoding issue"

# 重构
git commit -m "refactor: reorganize project structure

- Create 8-tier directory hierarchy
- Move files to appropriate categories
- Update naming conventions
- Add README files for each module"

# 文档
git commit -m "docs: add quick start guide and reorganization plan"
```

## 🔧 .gitignore 最佳实践

```bash
# 更新.gitignore
mv .gitignore.new .gitignore

# 清理已追踪但应该忽略的文件
git rm -r --cached .
git add .
git commit -m "chore: update gitignore and clean tracked files"
```

## 📦 Git LFS使用（大文件管理）

### 安装和配置

```bash
# 安装Git LFS
brew install git-lfs
git lfs install

# 追踪大文件类型
git lfs track "*.m4a"
git lfs track "*.mp4"
git lfs track "*.wav"
git lfs track "*.pptx"
git lfs track "*.xlsx"

# 查看追踪规则
cat .gitattributes

# 提交
git add .gitattributes
git commit -m "chore: configure git lfs for media files"
```

### 迁移已有大文件到LFS

```bash
# 查找大文件（>50MB）
find . -type f -size +50M

# 迁移到LFS
git lfs migrate import --include="*.m4a,*.mp4" --everything

# 推送LFS对象
git lfs push --all origin main
```

## 🌿 分支管理策略

### 功能分支流程

```bash
# 1. 从main创建功能分支
git checkout main
git pull
git checkout -b feature/audio-transcription

# 2. 开发并提交
git add .
git commit -m "feat(audio): implement whisper integration"

# 3. 保持更新
git checkout main
git pull
git checkout feature/audio-transcription
git rebase main

# 4. 完成后合并
git checkout main
git merge --no-ff feature/audio-transcription
git push

# 5. 删除分支
git branch -d feature/audio-transcription
```

## 🏷️ 标签管理

```bash
# 创建版本标签
git tag -a v1.0.0 -m "Release version 1.0.0 - Major reorganization"

# 推送标签
git push origin v1.0.0

# 查看所有标签
git tag -l

# 切换到特定版本
git checkout v1.0.0
```

## 📊 查看文件历史

```bash
# 查看文件移动历史
git log --follow --oneline -- 01-core/automation/ppt_tools/generate_ppt.py

# 查看重命名历史
git log --follow --find-renames=40% -- <file>

# 查看目录变更
git log --oneline -- 01-core/

# 可视化历史
git log --graph --oneline --all
```

## 🔄 撤销操作

```bash
# 撤销工作区修改
git checkout -- <file>

# 撤销暂存
git reset HEAD <file>

# 撤销上次提交（保留修改）
git reset --soft HEAD~1

# 撤销上次提交（丢弃修改）
git reset --hard HEAD~1

# 恢复到重组前（如果有备份分支）
git checkout backup-branch
git checkout -b main-restored
```

## 🚀 一键重组Git命令

创建脚本 `git_reorganize.sh`：

```bash
#!/bin/bash
# Git安全重组脚本

set -e  # 遇到错误立即退出

echo "🔄 开始Git重组流程..."

# 1. 检查状态
if ! git diff-index --quiet HEAD --; then
    echo "❌ 工作区有未提交的修改，请先提交或暂存"
    exit 1
fi

# 2. 创建备份分支
git branch backup-$(date +%Y%m%d-%H%M%S)
echo "✅ 已创建备份分支"

# 3. 创建重组分支
git checkout -b refactor/reorganize-workspace
echo "✅ 已创建重组分支"

# 4. 执行重组
python3 reorganize_workspace.py

# 5. Git添加和提交
git add .
git commit -m "refactor: reorganize workspace with master-level structure

- Implement 8-tier directory hierarchy (00-docs to 08-tests)
- Standardize naming conventions (English, lowercase, underscores)
- Separate large media files to 06-data/media
- Add comprehensive README files
- Update .gitignore for better file management
- Organize by functionality rather than file type"

echo "✅ 提交完成"

# 6. 合并回main
git checkout main
git merge --no-ff refactor/reorganize-workspace
echo "✅ 已合并到main分支"

# 7. 清理临时文件
find . -name ".DS_Store" -delete
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true

git add .
git commit -m "chore: clean up temporary files" 2>/dev/null || true

echo "🎉 重组完成！"
echo "📌 备份分支: backup-*"
echo "📌 如需回滚: git checkout backup-*"
```

## 📋 重组后检查清单

```bash
# 1. 验证文件都被追踪
git status

# 2. 检查大文件
git ls-files | xargs ls -lh | awk '$5 > 10000000'

# 3. 验证.gitignore
git check-ignore -v <file>

# 4. 检查提交历史
git log --oneline -10

# 5. 验证远程同步
git remote -v
git fetch
git status
```

## 🆘 常见问题

### Q: 误删了文件怎么恢复？

```bash
# 从上次提交恢复
git checkout HEAD -- <file>

# 从特定提交恢复
git checkout <commit-hash> -- <file>

# 恢复整个目录
git checkout HEAD -- <directory>
```

### Q: 如何查看重组前后的差异？

```bash
# 比较分支
git diff backup-branch..main --stat

# 查看文件移动
git diff backup-branch..main --name-status

# 详细对比
git diff backup-branch..main
```

### Q: 远程仓库怎么处理？

```bash
# 如果想保留历史
git push origin main

# 如果想强制覆盖（慎用！）
git push --force origin main

# 如果是新仓库
git remote add origin <url>
git push -u origin main
```

---

**记住：在任何破坏性操作前，先创建备份分支！** 🛡️
