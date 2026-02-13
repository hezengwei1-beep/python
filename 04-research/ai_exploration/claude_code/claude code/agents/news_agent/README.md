# 新闻秋 (NewsAgent) 使用说明

## 概述

新闻秋是您的个人AI助理团队中的信息获取专家，负责每日新闻监控、筛选和简报生成。

## 功能特性

- 📰 **新闻获取**: 从多个新闻源获取最新信息
- 🔍 **智能筛选**: 基于关键词和重要性筛选新闻
- 📊 **简报生成**: 自动生成结构化的新闻简报
- 💾 **文件保存**: 自动保存到日期文件夹
- 📤 **飞书集成**: 自动发送到飞书群组

## 快速开始

### 1. 运行新闻秋

```bash
# 正常运行
python agents/news_agent/main.py

# 测试模式
python agents/news_agent/main.py --test

# 使用自定义配置
python agents/news_agent/main.py --config path/to/config.json
```

### 2. 查看输出

新闻秋会在 `outputs/daily/YYYY-MM-DD/` 目录下生成：
- `今日新闻简报.md` - 完整的新闻简报

## 配置说明

### 配置文件位置
`config/news_config.json`

### 主要配置项

```json
{
  "news_sources": [
    "https://www.bbc.com/news",
    "https://www.reuters.com"
  ],
  "keywords": [
    "technology", "AI", "business"
  ],
  "max_news_count": 15,
  "lark_webhook": "your_webhook_url"
}
```

### 配置项说明

- **news_sources**: 新闻源列表
- **keywords**: 筛选关键词
- **max_news_count**: 最大新闻数量
- **lark_webhook**: 飞书webhook地址

## 工作流程

1. **获取新闻** → 从配置的新闻源获取最新信息
2. **筛选新闻** → 基于关键词和重要性筛选
3. **生成简报** → 创建结构化的Markdown简报
4. **保存文件** → 保存到日期文件夹
5. **发送飞书** → 自动发送到飞书群组

## 输出格式

### 简报结构
```
# 📰 今日新闻简报 - 2025年8月22日

## 📊 简报概览
- 新闻总数: 15 条
- 生成时间: 08:30:00
- 筛选关键词: technology, AI, business

## 🔥 重要新闻
### 🚨 高优先级
1. **AI技术突破：新的语言模型展现惊人能力**
   - 来源: Tech News
   - 摘要: 最新研究显示...
   - 链接: https://example.com/ai-breakthrough

## 📋 新闻分类统计
- 🚨 高优先级: 3 条
- 📈 中等优先级: 8 条
- 📰 其他新闻: 4 条
```

## 故障排除

### 常见问题

1. **配置文件不存在**
   - 解决方案: 程序会自动创建默认配置

2. **网络连接失败**
   - 解决方案: 检查网络连接和新闻源可访问性

3. **飞书发送失败**
   - 解决方案: 检查webhook配置是否正确

### 日志查看

新闻秋会输出详细的日志信息，包括：
- 新闻获取状态
- 筛选结果
- 文件保存位置
- 错误信息

## 扩展功能

### 添加新的新闻源
在配置文件的 `news_sources` 中添加新的URL

### 自定义关键词
在配置文件的 `keywords` 中添加您感兴趣的关键词

### 调整筛选规则
修改 `filter_settings` 中的参数

## 技术支持

如有问题，请查看：
- 日志输出
- 配置文件
- 网络连接状态

---

*由新闻秋 (NewsAgent) 自动生成*

