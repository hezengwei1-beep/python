---
created: 2024-12-19
tags: [cursor, 工具配置, 开发环境]
aliases: [Cursor设置, Cursor配置]
---

# Cursor 专家设置指南

## 概述

Cursor 是一个基于 AI 的代码编辑器，结合了 VS Code 的强大功能和 AI 辅助编程能力。本文档介绍如何配置 Cursor 以获得最佳的使用体验。

## 核心设置

### 1. AI 模型配置

#### 访问设置
- 快捷键：`Cmd + ,` (Mac) 或 `Ctrl + ,` (Windows/Linux)
- 菜单：`Cursor` > `Settings` > `Features` > `AI`

#### 推荐配置
- **默认模型**：选择最适合你需求的模型（Claude、GPT-4 等）
- **上下文窗口**：根据项目大小调整（建议 8K-32K）
- **温度设置**：代码生成建议 0.2-0.4，创意内容可调高

### 2. 代码补全设置

#### 自动补全
- **启用内联补全**：`Settings` > `Features` > `Inline Completion`
- **触发延迟**：建议 100-300ms
- **最大补全长度**：根据需求设置（建议 100-200 字符）

#### 代码建议
- **启用 Tab 补全**：自动接受建议
- **多行补全**：启用以获得更好的代码块建议

### 3. Chat 功能设置

#### Chat 面板
- **快捷键**：`Cmd + L` (Mac) 或 `Ctrl + L` (Windows/Linux)
- **上下文模式**：
  - `@code` - 引用代码
  - `@files` - 引用文件
  - `@docs` - 引用文档
  - `@web` - 网络搜索

#### Chat 行为
- **自动附加上下文**：启用以自动包含相关代码
- **代码引用**：启用以在回复中显示代码位置

### 4. 编辑器设置

#### 外观
- **主题**：选择适合的主题（Dark+、Light+ 等）
- **字体**：推荐使用等宽字体（Fira Code、JetBrains Mono）
- **字体大小**：根据屏幕调整（建议 12-14px）

#### 编辑器行为
- **自动保存**：启用 `files.autoSave`
- **格式化保存**：启用 `editor.formatOnSave`
- **代码折叠**：启用 `editor.folding`

### 5. 快捷键设置

#### 常用快捷键
- `Cmd/Ctrl + K` - 快速命令
- `Cmd/Ctrl + L` - 打开 Chat
- `Cmd/Ctrl + Shift + L` - 代码解释
- `Cmd/Ctrl + I` - 内联编辑
- `Tab` - 接受 AI 建议
- `Esc` - 取消建议

#### 自定义快捷键
1. `Cmd/Ctrl + K, Cmd/Ctrl + S` 打开快捷键设置
2. 搜索功能名称
3. 设置自定义快捷键

### 6. 扩展推荐

#### 必装扩展
- **GitLens** - Git 增强功能
- **Prettier** - 代码格式化
- **ESLint** - 代码检查
- **Error Lens** - 内联错误显示
- **Path Intellisense** - 路径自动补全

#### 语言特定扩展
- **Python**：Pylance, Python
- **JavaScript/TypeScript**：TypeScript and JavaScript Language Features
- **Rust**：rust-analyzer
- **Go**：Go

### 7. 工作区设置

#### 项目配置
创建 `.vscode/settings.json` 文件：

```json
{
  "editor.formatOnSave": true,
  "editor.defaultFormatter": "esbenp.prettier-vscode",
  "editor.codeActionsOnSave": {
    "source.fixAll.eslint": true
  },
  "files.exclude": {
    "**/.git": true,
    "**/node_modules": true
  },
  "search.exclude": {
    "**/node_modules": true,
    "**/dist": true
  }
}
```

### 8. AI 提示词优化

#### 有效提示词技巧
- **明确具体**：描述清楚你想要的结果
- **提供上下文**：使用 `@code` 引用相关代码
- **分步请求**：复杂任务分解为多个步骤
- **指定格式**：明确输出格式要求

#### 示例提示词
```
重构以下函数，使其：
1. 使用 async/await 替代 Promise
2. 添加错误处理
3. 添加 JSDoc 注释

@code function fetchData() { ... }
```

### 9. 性能优化

#### 内存和性能
- **禁用不必要的扩展**：减少内存占用
- **限制文件监听**：使用 `files.watcherExclude`
- **优化搜索**：配置 `search.exclude`

#### 网络设置
- **代理配置**：如需要，配置代理服务器
- **API 超时**：调整 AI 请求超时时间

### 10. 隐私和安全

#### 数据隐私
- **代码上传**：了解哪些代码会发送到 AI 服务
- **敏感信息**：避免在代码中包含 API 密钥等敏感信息
- **使用 `.cursorignore`**：排除不需要 AI 分析的文件

#### `.cursorignore` 示例
```
node_modules/
.env
*.key
secrets/
dist/
build/
```

## 高级技巧

### 1. 多文件编辑
- 使用 `@files` 在 Chat 中引用多个文件
- 使用 `Cmd/Ctrl + K` 进行批量操作

### 2. 代码审查
- 使用 Chat 进行代码审查
- 请求 AI 检查代码质量和潜在问题

### 3. 文档生成
- 使用 AI 自动生成函数文档
- 生成 README 和 API 文档

### 4. 测试生成
- 请求 AI 为代码生成单元测试
- 使用 `@code` 引用要测试的函数

## 常见问题

### Q: AI 补全不工作？
A: 检查网络连接、API 密钥设置，确保已启用内联补全。

### Q: Chat 响应慢？
A: 尝试切换到更快的模型，或减少上下文窗口大小。

### Q: 如何重置设置？
A: 打开命令面板 (`Cmd/Ctrl + Shift + P`)，搜索 "Preferences: Open Settings (JSON)"。

## 相关链接
- [Cursor 官方文档](https://cursor.sh/docs)
- [[00_HOME/Index|返回主页]]

## 参考资料
- Cursor 官方设置文档
- VS Code 设置参考（Cursor 基于 VS Code）

---
*创建于: 2024-12-19*
*最后更新: 2024-12-19*
