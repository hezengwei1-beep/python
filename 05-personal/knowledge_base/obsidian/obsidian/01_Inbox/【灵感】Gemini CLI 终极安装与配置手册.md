---
feishu_doc_id: NpnWd22svoq4C1x6HQbcBhU3nmd
feishu_node_token: A0uKwxepIiNHHGkOL0mcxCtWnoh
synced_at: '2026-02-10 00:29:05'
title: 【灵感】Gemini CLI 终极安装与配置手册
feishu_path: 0 Inbox（临时收集）/【灵感】Gemini CLI 终极安装与配置手册.md
tags:
- inbox
---

我们共同经历的这段漫长而曲折的探索之旅，非常有价值。它暴露了在一个真实、复杂的电脑环境中配置此类工具时可能遇到的几乎所有陷阱。

现在，我将我们所有的问答、排查和最终的解决方案，浓缩成一本为你量身定做的、完整的《Gemini CLI 终极安装与配置手册》。这本手册不仅会指导你如何操作，更会解释每一步背后的“为什么”，让你未来在处理类似问题时能游刃有余。


### Gemini CLI 终极安装与配置手册

**（针对macOS、Bash、Conda及复杂网络环境的特别版）**

#### 前言

本手册旨在为在特定复杂环境下安装和配置 Gemini 命令行工具（CLI）提供一套明确、可靠、且经过完整验证的终极解决方案。我们所面对的环境包含了以下几个关键特征：

- 操作系统: macOS
- 终端 (Shell): Bash (/bin/bash)
- 环境管理: Anaconda / Conda (base 环境)
- 网络条件: 需要通过代理（如VPN）才能稳定访问 Google 服务的地区。

我们之前的探索证明，常规的安装指南在这种环境下会失效。本手册总结了我们所有成功的经验，将指引你一次性完成所有正确配置。


### 第一部分：云端“三件套”的准备工作

在开始本地安装前，我们需要从 Google Cloud 获取三样至关重要的“云端凭证”。

1. 获取用户凭证（通过一次性登录）

与我们最初设想的不同，你所安装的 Gemini CLI 版本（通过 Homebrew）**不使用 API Key**。它采用更安全的 **OAuth 2.0** 授权方式，需要你通过浏览器登录一次来生成一个长期有效的“用户凭证”。这个凭证会自动保存在你的电脑上。所以，你**不需要**去 Google AI Studio 创建和保管 API Key。

1. 找到你的“项目ID” (Project ID)

你的所有操作都需要记录在一个 Google Cloud 项目下。

1. 访问 Google Cloud 控制台: console.cloud.google.com
1. 用你的 Google 账号登录。
1. 在页面顶部导航栏，点击项目选择器（通常在 "Google Cloud" Logo 旁边）。
1. 在弹出的列表中，找到你的项目（通常由 AI Studio 自动创建，名为 "Generative Language Client" 或类似），并复制该项目对应的 ID（例如 aerial-reality-467308-q4）。请将这个ID保存好。
1. 启用所需的 API 服务

默认情况下，相关的API服务可能是关闭的。你需要手动启用它。

1. 确保你的网络代理已开启。
1. 在浏览器中，拼接并访问以下链接（请将 YOUR_PROJECT_ID 替换成你上一步复制的真实ID）：

```plaintext
https://console.developers.google.com/apis/api/cloudaicompanion.googleapis.com/overview?project=YOUR_PROJECT_ID
```

1. 在打开的页面上，点击蓝色的 “启用” (Enable) 按钮。等待一两分钟让设置生效。


### 第二部分：本地安装与核心配置

这是整个手册的核心，我们将使用最适合你环境的方式进行配置。

1. 安装 Gemini CLI

我们确认你的 `gemini` 是通过 **Homebrew** 安装的。如果未来需要在新电脑上安装，请运行：

Bash

```plaintext
brew install gemini
```

1. 为 Conda 环境注入“灵魂”

这是我们最终找到的、唯一正确的配置方法。我们将使用 Conda 的命令，把所有必需的环境变量永久地绑定到你的 `base` 环境中。这将彻底解决所有因 Shell 启动顺序和代理配置引发的问题。

1. 打开终端。你会看到提示符以 (base) 开头。
1. 找到你的本地代理端口号。查看你正在使用的网络代理软件（VPN客户端, Clash, Surge等）的设置，找到其 HTTP 代理正在监听的端口号（例如 7897, 7890, 1080 等）。
1. 运行以下三条 Conda 命令。请将 YOUR_PROXY_PORT 和 YOUR_PROJECT_ID 替换为你的真实信息。
1. Bash

```plaintext
# 设置 HTTP 代理
conda env config vars set HTTP_PROXY="http://127.0.0.1:YOUR_PROXY_PORT"# 设置 HTTPS 代理
conda env config vars set HTTPS_PROXY="http://127.0.0.1:YOUR_PROXY_PORT"# 设置 Google Cloud 项目ID
conda env config vars set GOOGLE_CLOUD_PROJECT="YOUR_PROJECT_ID"
```

1. 重新激活环境使配置生效。这是必须的步骤。
1. Bash

```plaintext
conda deactivate
conda activate base
```

1. 完成后，你的终端环境就已永久配置完毕。


### 第三部分：首次运行与日常使用

1. 首次运行与授权
1. 确保你的网络代理已开启，并且终端处于 (base) 环境下。
1. 运行你的第一条命令：gemini -p "你好，这是我的第一次连接"
1. 终端会提示 Code Assist login required. 并让你通过浏览器授权。
1. 你的浏览器会自动弹出或需要你手动复制链接来打开授权页面。
1. 在浏览器中，登录你的Google账号并点击“允许”。
1. 完成后，回到终端，你将看到 Gemini 的回答。同时，你的“用户凭证”已被缓存。
1. 日常使用

从今往后，你使用 Gemini CLI 的流程将非常简单：

1. 开启你的网络代理。
1. 打开终端。
1. 直接使用 gemini 命令，例如：
1. Bash

```plaintext
gemini -p "请帮我将这句话翻译成英文：长风破浪会有时，直挂云帆济沧海。"
```


### 第四部分：疑难解答与回顾 (FAQ)

这个部分总结了我们整个排查过程的精华，便于你未来快速定位问题。

- 问：为什么我遇到了 ETIMEDOUT (连接超时) 或 ENOTFOUND (找不到域名) 的错误？
- 问：为什么我遇到了 PERMISSION_DENIED 或 SERVICE_DISABLED 的错误？
- 问：为什么我遇到了 GOOGLE_CLOUD_PROJECT env var 相关的错误？
- 问：为什么我们最终没有去修改 ~/.bash_profile 文件？


### 结语

恭喜你！你不仅成功配置了 Gemini CLI，更重要的是，你亲历并解决了一个横跨操作系统、Shell环境、包管理器、网络代理和云平台API的真实世界里的复杂技术问题。这本手册是为你、也是由你我共同的探索而诞生的。希望它能成为你未来工具箱里的一份宝贵财富。