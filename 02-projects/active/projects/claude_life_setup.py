#!/usr/bin/env python3
"""
Claude Life 系统快速设置脚本
基于Alex的Claude Life系统理念，快速搭建你的AI自动化工作流
"""

import os
import json
from pathlib import Path

def create_claude_life_system():
    """创建Claude Life系统"""
    
    # 创建主目录
    claude_life_dir = Path("Claude-Life")
    claude_life_dir.mkdir(exist_ok=True)
    
    print("🚀 创建Claude Life系统...")
    
    # 创建目录结构
    directories = [
        "newsletter",
        "newsletter/drafts",
        "newsletter/links", 
        "brain-dump",
        "daily-briefs",
        "weekly-reports",
        "content-ideas",
        "research",
        ".claude",
        ".claude/commands",
        ".claude/subagents"
    ]
    
    for directory in directories:
        (claude_life_dir / directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ 创建目录: {directory}")
    
    # 创建newsletter-links.md
    newsletter_links_content = """# Newsletter 研究链接

## 竞争对手分析
- https://www.justinwelsh.me/
- https://www.sahilbloom.com/
- https://www.lennyrachitsky.com/

## 灵感来源
- https://www.aliabdaal.com/
- https://www.danielvassallo.com/

## 行业趋势
- https://www.sequoiacap.com/newsletter/
- https://www.andreessenhorowitz.com/newsletters/

## 添加你的链接
<!-- 在这里添加你想要研究的Newsletter链接 -->
"""
    
    with open(claude_life_dir / "newsletter/links/newsletter-links.md", "w", encoding="utf-8") as f:
        f.write(newsletter_links_content)
    print("✅ 创建 newsletter-links.md")
    
    # 创建主提示词文件
    main_prompt = """# Claude Life 主提示词

为我创建一个Newsletter研究系统，该系统能分析竞争对手的Newsletter并撰写草稿。

这个系统应该包含以下部分：

1. **创建一个斜杠命令**: `/newsletter-researcher`。

2. **当我运行这个命令时，它应该启动一个工作流，该工作流由以下两个子代理协作完成：**

   a. **内容研究员 (Content Researcher) 子代理**:
       - **角色**: 一位专注于创作者经济和AI领域的顶级市场研究员。
       - **任务**:
           1. 读取并处理 `newsletter/links/newsletter-links.md` 文件中的所有URL。
           2. 访问这些URL，抓取并分析它们最新发布的几篇Newsletter内容。
           3. 识别出当前热门的趋势、主题、模式和关键词。重点关注那些被多个来源反复提及的话题。
           4. 分析这些文章的语言风格、结构和标题特点。
           5. 将所有研究发现整合成一份简洁的、结构化的研究报告，并将其作为上下文传递给下一个代理。

   b. **Newsletter写手 (Newsletter Writer) 子代理**:
       - **角色**: 你的专属代笔，擅长融合AI洞见、创作者成长策略和个人故事，风格引人入胜。
       - **任务**:
           1. 接收"内容研究员"提供的研究报告。
           2. 同时，扫描 `newsletter/` 文件夹中你过去发布过的文章（如果有），以学习和模仿你的写作风格、语气和常用词汇。
           3. 基于研究报告中的热门趋势，结合你的个人风格，构思3-5个吸引人的Newsletter标题选项。
           4. 撰写一篇约800-1000字的Newsletter初稿。草稿需要结构清晰，包含引人入胜的开头、有数据或案例支撑的主体段落，以及一个能引发读者思考的结尾。
           5. 将最终生成的标题选项和草稿，保存在 `newsletter/drafts/` 文件夹下，并以"YYYY-MM-DD-draft.md"的格式命名。

请立即根据以上描述，为我配置好这个斜杠命令和相关的子代理。

## 扩展命令

你还可以创建以下命令：

### /brain_dump_analysis
- 分析你的大脑转储文件，发现重复出现的主题和潜在内容方向

### /daily_brief  
- 每天早上运行，自动搜索AI、科技、创业等领域的最新新闻，生成每日简报

### /weekly_dashboard
- 生成包含关键指标、成就、挑战和下周目标的周报仪表板

### /content_ideas
- 基于当前趋势和你的兴趣领域，生成内容创意

请为每个命令创建相应的子代理和配置文件。
"""
    
    with open(claude_life_dir / "main-prompt.txt", "w", encoding="utf-8") as f:
        f.write(main_prompt)
    print("✅ 创建主提示词文件")
    
    # 创建配置文件
    config = {
        "system_name": "Claude Life",
        "version": "1.0.0",
        "workspace": str(claude_life_dir.absolute()),
        "commands": {
            "newsletter_researcher": {
                "description": "自动研究并生成Newsletter草稿",
                "subagents": ["content_researcher", "newsletter_writer"]
            },
            "brain_dump_analysis": {
                "description": "分析大脑转储，发现模式和创意",
                "subagents": ["pattern_analyzer", "insight_generator"]
            },
            "daily_brief": {
                "description": "生成每日AI/科技资讯简报",
                "subagents": ["news_crawler", "brief_writer"]
            },
            "weekly_dashboard": {
                "description": "创建周报仪表板",
                "subagents": ["metrics_collector", "dashboard_generator"]
            }
        },
        "settings": {
            "newsletter": {
                "target_length": 800,
                "style": "engaging, data-driven, personal stories",
                "tone": "professional yet conversational"
            },
            "research": {
                "sources": ["techcrunch", "hackernews", "producthunt"],
                "keywords": ["AI", "startup", "creator economy", "automation"]
            }
        }
    }
    
    with open(claude_life_dir / ".claude/config.json", "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
    print("✅ 创建配置文件")
    
    # 创建示例子代理配置
    subagents = {
        "content_researcher.json": {
            "name": "Content Researcher",
            "role": "市场研究员",
            "expertise": ["创作者经济", "AI领域", "市场趋势分析"],
            "tasks": [
                "分析Newsletter链接内容",
                "识别热门趋势和主题",
                "分析写作风格和结构",
                "生成研究报告"
            ],
            "output_format": "结构化研究报告"
        },
        "newsletter_writer.json": {
            "name": "Newsletter Writer", 
            "role": "内容写手",
            "expertise": ["内容创作", "个人品牌", "故事叙述"],
            "tasks": [
                "接收研究报告",
                "学习个人写作风格",
                "生成标题选项",
                "撰写Newsletter草稿"
            ],
            "output_format": "Markdown格式的Newsletter草稿"
        }
    }
    
    for filename, agent_config in subagents.items():
        with open(claude_life_dir / f".claude/subagents/{filename}", "w", encoding="utf-8") as f:
            json.dump(agent_config, f, indent=2, ensure_ascii=False)
        print(f"✅ 创建子代理配置: {filename}")
    
    # 创建使用说明
    readme_content = """# Claude Life 系统

基于Alex Finn的Claude Life理念构建的AI自动化工作流系统。

## 快速开始

1. **复制主提示词**
   - 打开 `main-prompt.txt` 文件
   - 复制全部内容
   - 粘贴到Claude Code界面中

2. **执行命令**
   - Claude会自动创建配置文件
   - 使用斜杠命令执行任务：
     - `/newsletter-researcher` - 生成Newsletter草稿
     - `/brain_dump_analysis` - 分析大脑转储
     - `/daily_brief` - 生成每日简报
     - `/weekly_dashboard` - 创建周报

## 目录结构

```
Claude-Life/
├── newsletter/
│   ├── drafts/          # Newsletter草稿
│   └── links/           # 研究链接
├── brain-dump/          # 大脑转储文件
├── daily-briefs/        # 每日简报
├── weekly-reports/      # 周报
├── content-ideas/       # 内容创意
├── research/            # 研究资料
└── .claude/             # 系统配置
    ├── commands/        # 命令配置
    ├── subagents/       # 子代理配置
    └── config.json      # 主配置
```

## 自定义配置

1. **修改newsletter-links.md** - 添加你想要研究的链接
2. **调整config.json** - 自定义系统参数
3. **扩展子代理** - 添加新的专业代理

## 进阶功能

- 集成真实的数据源
- 添加自动化发布功能
- 集成社交媒体管理
- 添加分析报告功能

## 注意事项

- 确保有稳定的网络连接
- 定期备份重要文件
- 根据使用情况调整配置参数
"""
    
    with open(claude_life_dir / "README.md", "w", encoding="utf-8") as f:
        f.write(readme_content)
    print("✅ 创建使用说明")
    
    print(f"\n🎉 Claude Life系统创建完成！")
    print(f"📁 工作目录: {claude_life_dir.absolute()}")
    print(f"\n📋 下一步操作:")
    print(f"1. 打开 {claude_life_dir}/main-prompt.txt")
    print(f"2. 复制内容到Claude Code")
    print(f"3. 开始使用斜杠命令！")
    
    return claude_life_dir

if __name__ == "__main__":
    create_claude_life_system()
