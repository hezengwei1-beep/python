# Claude Code 使用说明书

## 概述
Claude Code 是一个强大的 AI 编程助手，可以直接在您的终端中运行。它能够理解您的代码库、编辑文件、运行命令，并与您的开发工具无缝集成。

**重要提醒：** 始终审查 Claude 的响应，特别是在运行代码时。Claude 可以读取当前目录中的文件，并在您的许可下运行命令和编辑文件。

## 安装与启动

### 系统要求
- Node.js 18+ 
- macOS、Linux 或 Windows

### 安装步骤
```bash
npm install -g @anthropic-ai/claude-code
```

### 启动方式
```bash
# 交互式会话
claude

# 非交互式问答
claude -p "您的问题"
```

## 使用模式

### 1. REPL 模式（推荐）
启动交互式会话，可以与 Claude 进行持续对话：
```bash
claude
```

### 2. 非交互式模式
直接提问并获取答案：
```bash
claude -p "如何修复这个错误？"
```

## 常用任务

### 代码库问答
```
如何理解 foo.py 的工作原理？
```

### 文件编辑
```
更新 bar.ts 文件，添加新的功能...
```

### 错误修复
```
cargo build
```

### 运行命令
```
/help
```

### 执行 Bash 命令
```
!ls
```

## 交互模式命令详解

### 基础命令
- `/help` - 显示帮助和可用命令
- `/exit` - 退出 REPL
- `/clear` - 清除对话历史并释放上下文
- `/compact` - 清除对话历史但保留上下文摘要
- `/status` - 显示 Claude Code 状态（版本、模型、账户、API 连接等）

### 配置管理
- `/config` - 打开配置面板
- `/model` - 设置 AI 模型
- `/login` - 使用您的 Anthropic 账户登录
- `/logout` - 从您的 Anthropic 账户登出
- `/upgrade` - 升级到 Max 以获得更高的速率限制和更多 Opus 访问

### 上下文管理
- `/context` - 以彩色网格可视化当前上下文使用情况
- `/add-dir` - 添加新的工作目录
- `/memory` - 编辑 Claude 记忆文件
- `/resume` - 恢复对话

### 文件与项目
- `/init` - 初始化新的 CLAUDE.md 文件，包含代码库文档
- `/export` - 将当前对话导出到文件或剪贴板
- `/output-style` - 设置输出样式
- `/output-style:new` - 创建自定义输出样式

### 开发工具集成
- `/ide` - 管理 IDE 集成并显示状态
- `/terminal-setup` - 安装 Shift+Enter 键绑定用于换行
- `/vim` - 在 Vim 和普通编辑模式之间切换
- `/statusline` - 设置 Claude Code 的状态行 UI

### 版本控制与协作
- `/review` - 审查拉取请求
- `/pr-comments` - 从 GitHub 拉取请求获取评论
- `/security-review` - 完成当前分支上待处理更改的安全审查
- `/install-github-app` - 为仓库设置 Claude GitHub Actions

### 高级功能
- `/agents` - 管理代理配置
- `/bashes` - 列出和管理后台 bash shell
- `/hooks` - 管理工具事件的钩子配置
- `/mcp` - 管理 MCP 服务器
- `/permissions` - 管理允许和拒绝工具权限规则

### 诊断与反馈
- `/doctor` - 诊断和验证您的 Claude Code 安装和设置
- `/bug` - 提交关于 Claude Code 的反馈
- `/cost` - 显示当前会话的总成本和持续时间
- `/release-notes` - 查看发布说明

## 最佳实践

### 1. 明确表达需求
像与工程师交流一样具体地描述您的需求：
```
❌ "修复这个错误"
✅ "修复 foo.py 第 23 行的 TypeError，错误信息是..."
```

### 2. 利用上下文
- 使用 `/context` 查看上下文使用情况
- 使用 `/clear` 在需要时释放上下文空间

### 3. 安全使用
- 始终审查 Claude 的建议，特别是代码更改
- 使用 `/permissions` 管理工具权限
- 只在与您信任的代码库中工作

### 4. 高效工作流程
- 使用 `/init` 为项目创建文档
- 利用 `/export` 保存重要对话
- 使用 `/compact` 保持对话简洁

## 快捷键

### 终端集成
- `Shift+Enter` - 换行（需要运行 `/terminal-setup`）

### IDE 集成
- `Cmd+Esc` - 快速启动
- `Cmd+Option+K` - 在输入中引用文件或行

## 故障排除

### 常见问题
1. **命令未找到**：确保已正确安装并添加到 PATH
2. **登录失败**：检查网络连接和账户凭据
3. **权限错误**：使用 `/permissions` 检查工具权限设置

### 诊断命令
```bash
/doctor  # 诊断安装问题
/status  # 检查系统状态
```

## 学习资源

- 官方文档：https://docs.anthropic.com/s/claude-code
- 安全信息：https://docs.anthropic.com/s/claude-code-security

## 版本信息
当前版本：v1.0.88

---

**开始使用：** 运行 `claude` 命令开始您的 AI 编程之旅！
