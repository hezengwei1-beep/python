# Obsidian 专业配置指南

这是一个经过专业配置的 Obsidian 知识库，采用了最佳实践和高效的工作流程。

## 🚀 快速开始 - 详细操作步骤

### 第一步：选择文件夹作为知识库

#### 方法一：首次打开 Obsidian（推荐）

1. **打开 Obsidian 应用**
   - 如果还没有安装，请先下载安装 Obsidian：https://obsidian.md/download
   - macOS: 从应用程序文件夹打开 Obsidian
   - Windows: 从开始菜单或桌面快捷方式打开

2. **选择知识库文件夹**
   - 打开 Obsidian 后，会看到"打开知识库"界面
   - 点击 **"打开"** 或 **"Open"** 按钮
   - 在文件选择器中，导航到以下路径：
     ```
     /Users/mac/Documents/python/obsidian
     ```
   - **重要**：选择 `obsidian` 这个文件夹（不是它的父文件夹）
   - 点击 **"选择"** 或 **"Open"** 确认

3. **验证选择正确**
   - 选择后，Obsidian 会打开知识库
   - 左侧文件浏览器应该能看到以下文件夹：
     - `00_Assets`
     - `00_HOME`
     - `00_Templates`
     - `01_Inbox`
     - `02_Daily Notes`
     - 等等...

#### 方法二：已有 Obsidian 运行，添加新知识库

1. **打开知识库选择界面**
   - 点击 Obsidian 左上角的 **"知识库"** 或 **"Vault"** 菜单
   - 选择 **"打开另一个知识库"** 或 **"Open another vault"**

2. **选择文件夹**
   - 点击 **"打开文件夹作为知识库"** 或 **"Open folder as vault"**
   - 导航到：`/Users/mac/Documents/python/obsidian`
   - 选择 `obsidian` 文件夹并确认

#### 方法三：从文件管理器直接打开（macOS）

1. **在 Finder 中打开**
   - 打开 Finder
   - 导航到：`/Users/mac/Documents/python/obsidian`
   - 找到 `00_HOME/Index.md` 文件
   - 右键点击该文件
   - 选择 **"打开方式"** → **"Obsidian"**

### 第二步：验证配置是否正确

1. **检查主页**
   - 打开后应该自动显示 `00_HOME/Index.md` 文件
   - 如果没自动打开，在左侧文件浏览器中点击 `00_HOME/Index.md`

2. **检查设置**
   - 点击左下角 **⚙️ 设置** 图标（或按 `Ctrl + ,`）
   - 进入 **"文件与链接"** 设置
   - 确认：
     - ✅ "新笔记的默认位置" 显示为 `01_Inbox`
     - ✅ "附件默认路径" 显示为 `00_Assets/Attachments`

3. **检查模板**
   - 在设置中进入 **"核心插件"** → **"模板"**
   - 确认模板文件夹为 `00_Templates`
   - 在设置中进入 **"核心插件"** → **"每日笔记"**
   - 确认文件夹为 `02_Daily Notes`

### 第三步：安装推荐插件

1. **打开插件设置**
   - 点击左下角 **⚙️ 设置** 图标
   - 在左侧菜单中找到 **"第三方插件"** 或 **"Community plugins"**

2. **关闭安全模式**
   - 在"第三方插件"页面，找到 **"安全模式"** 开关
   - 将安全模式 **关闭**（关闭后 Obsidian 会重启）

3. **安装插件**
   - 点击 **"浏览"** 或 **"Browse"** 按钮
   - 在搜索框中输入插件名称，逐个安装：

   **必装插件（按优先级）：**
   
   a. **Templater** (templater-obsidian)
      - 搜索：`Templater`
      - 点击 **"安装"** → **"启用"**
   
   b. **Calendar**
      - 搜索：`Calendar`
      - 点击 **"安装"** → **"启用"**
   
   c. **Dataview**
      - 搜索：`Dataview`
      - 点击 **"安装"** → **"启用"**
   
   d. **Obsidian Git**
      - 搜索：`Obsidian Git`
      - 点击 **"安装"** → **"启用"**
      - ⚠️ 注意：如果使用 Git 备份，需要先配置 Git 仓库
   
   **可选插件：**
   
   e. **Kanban** (obsidian-kanban)
   f. **Excalidraw** (obsidian-excalidraw-plugin)
   g. **Mind Map** (obsidian-mind-map)
   h. **Tag Wrangler** (tag-wrangler)
   i. **Style Settings** (obsidian-style-settings)

### 第四步：启用 CSS 样式片段

1. **打开外观设置**
   - 进入设置 → **"外观"** 或 **"Appearance"**

2. **启用 CSS 片段**
   - 滚动到 **"CSS 代码片段"** 或 **"CSS snippets"** 部分
   - 找到 `custom-styles.css`
   - 将开关 **打开**（启用）

3. **验证样式生效**
   - 创建一个测试笔记
   - 添加一些代码块、表格、链接
   - 查看样式是否已应用

### 第五步：测试核心功能

1. **测试每日笔记**
   - 按 `Ctrl + D`（Mac: `Cmd + D`）
   - 应该自动创建今日的每日笔记
   - 检查是否使用了 `Daily Note Template.md` 模板

2. **测试模板系统**
   - 按 `Ctrl + T`（Mac: `Cmd + T`）
   - 应该弹出模板选择菜单
   - 选择一个模板，确认内容正确插入

3. **测试快速切换**
   - 按 `Ctrl + O`（Mac: `Cmd + O`）
   - 应该弹出快速切换窗口
   - 输入文件名进行搜索

4. **测试图谱视图**
   - 按 `Ctrl + G`（Mac: `Cmd + G`）
   - 应该打开图谱视图
   - 可以看到笔记之间的连接关系

5. **测试主页链接**
   - 在 `00_HOME/Index.md` 中
   - 点击任意链接（如 `[[01_Inbox|📥 收件箱]]`）
   - 确认可以正常跳转

### 第六步：配置 Git 备份（可选但推荐）

如果你安装了 Obsidian Git 插件，可以设置自动备份：

1. **初始化 Git 仓库**
   ```bash
   cd /Users/mac/Documents/python/obsidian
   git init
   git add .
   git commit -m "Initial commit"
   ```

2. **配置 Obsidian Git**
   - 进入设置 → **"第三方插件"** → **"Obsidian Git"**
   - 设置自动备份间隔（建议：每 5-10 分钟）
   - 配置提交信息格式

3. **连接到远程仓库（可选）**
   - 在 GitHub/GitLab 创建私有仓库
   - 添加远程仓库地址
   - 配置推送设置

### 常见问题排查

**问题1：打开后看不到配置的文件夹**
- ✅ 确认选择的是 `obsidian` 文件夹本身，不是父文件夹
- ✅ 检查 `.obsidian` 文件夹是否存在

**问题2：模板不工作**
- ✅ 确认已安装 Templater 插件并启用
- ✅ 检查模板文件夹路径是否正确（`00_Templates`）
- ✅ 确认模板文件格式正确（.md 文件）

**问题3：每日笔记不自动创建**
- ✅ 检查"每日笔记"核心插件是否启用
- ✅ 确认日期格式和文件夹路径正确

**问题4：快捷键不生效**
- ✅ Mac 用户：将 `Ctrl` 替换为 `Cmd`
- ✅ 检查快捷键是否被其他应用占用
- ✅ 在设置中查看并自定义快捷键

**问题5：CSS 样式不生效**
- ✅ 确认 CSS 片段已启用
- ✅ 检查文件路径：`.obsidian/snippets/custom-styles.css`
- ✅ 尝试重启 Obsidian

---

## 📁 文件夹结构

## 📁 文件夹结构

```
00_Assets/          # 资源文件（图片、附件等）
00_HOME/            # 主页和索引
00_Templates/       # 笔记模板
01_Inbox/           # 收件箱（临时笔记）
02_Daily Notes/     # 每日笔记
03_Projects/        # 项目相关
04_Areas/           # 持续关注的领域
05_Resources/       # 学习资源和参考
06_Archive/         # 归档内容
```

## ⚙️ 核心配置

### 应用设置
- ✅ 自动更新链接
- ✅ 显示行号
- ✅ 可读行长度
- ✅ 显示缩进指南
- ✅ 显示 Frontmatter
- ✅ 实时预览模式
- ✅ 拼写检查（中英文）

### 文件管理
- 新文件默认位置：`01_Inbox`
- 附件文件夹：`00_Assets/Attachments`
- 链接格式：最短路径

## 🔌 推荐插件

已配置以下社区插件（需要在 Obsidian 中手动安装）：

1. **obsidian-git** - 自动 Git 备份
2. **calendar** - 日历视图
3. **dataview** - 数据查询和视图
4. **templater-obsidian** - 高级模板系统
5. **obsidian-kanban** - 看板管理
6. **obsidian-excalidraw-plugin** - 手绘图表
7. **obsidian-mind-map** - 思维导图
8. **tag-wrangler** - 标签管理
9. **obsidian-style-settings** - 样式设置

## ⌨️ 快捷键

- `Ctrl + P` - 全局搜索/命令面板
- `Ctrl + O` - 快速切换
- `Ctrl + G` - 打开图谱视图
- `Ctrl + D` - 打开今日笔记
- `Ctrl + T` - 插入模板
- `Ctrl + S` - 保存工作区
- `Ctrl + L` - 加载工作区

## 📝 模板系统

已配置以下模板：

1. **Note Template** - 通用笔记模板
2. **Daily Note Template** - 每日笔记模板
3. **Meeting Template** - 会议记录模板
4. **Project Template** - 项目模板

使用方式：`Ctrl + T` 选择模板，或创建新文件时自动应用。

## 🎯 使用建议

### 工作流程
1. **收集** - 将临时想法和笔记放入 `01_Inbox`
2. **处理** - 定期整理收件箱，将内容分类到相应文件夹
3. **组织** - 使用标签和链接建立知识网络
4. **归档** - 完成的项目和不再活跃的内容移至 `06_Archive`

### 标签系统
- `#daily` - 每日笔记
- `#project` - 项目相关
- `#meeting` - 会议记录
- `#idea` - 想法和灵感
- `#learning` - 学习笔记

### 链接策略
- 使用 `[[双括号]]` 创建内部链接
- 建立笔记之间的关联
- 利用图谱视图查看知识网络

## 🔧 插件详细安装步骤

详见上方"快速开始"部分的"第三步：安装推荐插件"

## 📚 更多资源

- [Obsidian 官方文档](https://help.obsidian.md/)
- [Obsidian 社区论坛](https://forum.obsidian.md/)
- [Obsidian 插件市场](https://obsidian.md/plugins)

---

*配置完成时间：{{date:YYYY-MM-DD}}*
