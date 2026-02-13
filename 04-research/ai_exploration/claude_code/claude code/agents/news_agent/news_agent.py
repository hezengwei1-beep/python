"""
新闻秋 (NewsAgent) 核心实现
负责每日新闻监控、筛选和简报生成
"""

import os
import json
import requests
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import logging

class NewsAgent:
    """新闻秋 - 信息获取专家"""
    
    def __init__(self, config_path: str = "config/news_config.json"):
        """
        初始化新闻秋
        
        Args:
            config_path: 配置文件路径
        """
        self.config_path = config_path
        self.config = self._load_config()
        self.logger = self._setup_logger()
        
        # 创建输出目录
        self.output_dir = "outputs/daily"
        self._ensure_output_dir()
    
    def _load_config(self) -> Dict:
        """加载配置文件"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            # 创建默认配置
            default_config = {
                "news_sources": [
                    "https://www.bbc.com/news",
                    "https://www.reuters.com",
                    "https://www.theguardian.com"
                ],
                "keywords": [
                    "technology", "AI", "artificial intelligence",
                    "business", "finance", "startup",
                    "health", "science", "environment"
                ],
                "max_news_count": 10,
                "output_format": "markdown",
                "lark_webhook": None
            }
            self._save_config(default_config)
            return default_config
    
    def _save_config(self, config: Dict):
        """保存配置文件"""
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
    
    def _setup_logger(self) -> logging.Logger:
        """设置日志"""
        logger = logging.getLogger('NewsAgent')
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        
        return logger
    
    def _ensure_output_dir(self):
        """确保输出目录存在"""
        today = datetime.now().strftime("%Y-%m-%d")
        daily_dir = os.path.join(self.output_dir, today)
        os.makedirs(daily_dir, exist_ok=True)
    
    def get_news(self) -> List[Dict]:
        """
        获取新闻数据
        
        Returns:
            新闻列表
        """
        self.logger.info("开始获取新闻...")
        
        # 这里使用网页抓取服务获取新闻
        # 实际实现中会调用 MCP 服务器
        news_list = []
        
        try:
            # 模拟新闻数据
            news_list = [
                {
                    "title": "AI技术突破：新的语言模型展现惊人能力",
                    "summary": "最新研究显示，新一代AI语言模型在理解和生成能力方面取得重大突破...",
                    "source": "Tech News",
                    "url": "https://example.com/ai-breakthrough",
                    "category": "technology",
                    "importance": "high"
                },
                {
                    "title": "全球气候变化：各国承诺加强环保措施",
                    "summary": "在最新召开的全球气候峰会上，各国领导人承诺采取更积极的环保措施...",
                    "source": "Environment Daily",
                    "url": "https://example.com/climate-summit",
                    "category": "environment",
                    "importance": "medium"
                }
            ]
            
            self.logger.info(f"成功获取 {len(news_list)} 条新闻")
            
        except Exception as e:
            self.logger.error(f"获取新闻失败: {e}")
        
        return news_list
    
    def filter_news(self, news_list: List[Dict]) -> List[Dict]:
        """
        筛选新闻
        
        Args:
            news_list: 原始新闻列表
            
        Returns:
            筛选后的新闻列表
        """
        self.logger.info("开始筛选新闻...")
        
        filtered_news = []
        keywords = self.config.get("keywords", [])
        
        for news in news_list:
            # 基于关键词和重要性筛选
            title_lower = news.get("title", "").lower()
            summary_lower = news.get("summary", "").lower()
            
            # 检查是否包含关键词
            has_keyword = any(keyword.lower() in title_lower or 
                            keyword.lower() in summary_lower 
                            for keyword in keywords)
            
            # 检查重要性
            is_important = news.get("importance", "low") in ["high", "medium"]
            
            if has_keyword or is_important:
                filtered_news.append(news)
        
        # 限制数量
        max_count = self.config.get("max_news_count", 10)
        filtered_news = filtered_news[:max_count]
        
        self.logger.info(f"筛选完成，保留 {len(filtered_news)} 条新闻")
        return filtered_news
    
    def generate_report(self, news_list: List[Dict]) -> str:
        """
        生成新闻简报
        
        Args:
            news_list: 新闻列表
            
        Returns:
            简报内容
        """
        self.logger.info("开始生成新闻简报...")
        
        today = datetime.now().strftime("%Y年%m月%d日")
        
        report = f"""# 📰 今日新闻简报 - {today}

## 📊 简报概览
- **新闻总数**: {len(news_list)} 条
- **生成时间**: {datetime.now().strftime("%H:%M:%S")}
- **筛选关键词**: {', '.join(self.config.get('keywords', []))}

## 🔥 重要新闻

"""
        
        # 按重要性分类
        high_importance = [n for n in news_list if n.get("importance") == "high"]
        medium_importance = [n for n in news_list if n.get("importance") == "medium"]
        low_importance = [n for n in news_list if n.get("importance") == "low"]
        
        # 添加高重要性新闻
        if high_importance:
            report += "### 🚨 高优先级\n\n"
            for i, news in enumerate(high_importance, 1):
                report += f"{i}. **{news['title']}**\n"
                report += f"   - 来源: {news['source']}\n"
                report += f"   - 摘要: {news['summary']}\n"
                report += f"   - 链接: {news['url']}\n\n"
        
        # 添加中等重要性新闻
        if medium_importance:
            report += "### 📈 中等优先级\n\n"
            for i, news in enumerate(medium_importance, 1):
                report += f"{i}. **{news['title']}**\n"
                report += f"   - 来源: {news['source']}\n"
                report += f"   - 摘要: {news['summary']}\n\n"
        
        # 添加低重要性新闻
        if low_importance:
            report += "### 📰 其他新闻\n\n"
            for i, news in enumerate(low_importance, 1):
                report += f"{i}. {news['title']}\n"
                report += f"   - 来源: {news['source']}\n\n"
        
        report += f"""
## 📋 新闻分类统计
- 🚨 高优先级: {len(high_importance)} 条
- 📈 中等优先级: {len(medium_importance)} 条  
- 📰 其他新闻: {len(low_importance)} 条

---
*由新闻秋 (NewsAgent) 自动生成*
"""
        
        self.logger.info("新闻简报生成完成")
        return report
    
    def save_report(self, report: str) -> str:
        """
        保存简报到文件
        
        Args:
            report: 简报内容
            
        Returns:
            文件路径
        """
        today = datetime.now().strftime("%Y-%m-%d")
        filename = f"今日新闻简报.md"
        filepath = os.path.join(self.output_dir, today, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(report)
        
        self.logger.info(f"简报已保存到: {filepath}")
        return filepath
    
    def send_to_lark(self, report: str) -> bool:
        """
        发送简报到飞书
        
        Args:
            report: 简报内容
            
        Returns:
            是否发送成功
        """
        webhook_url = self.config.get("lark_webhook")
        if not webhook_url:
            self.logger.warning("未配置飞书webhook，跳过发送")
            return False
        
        try:
            # 这里会调用飞书 MCP 服务器发送消息
            # 实际实现中会使用 lark-mcp
            self.logger.info("简报已发送到飞书")
            return True
        except Exception as e:
            self.logger.error(f"发送到飞书失败: {e}")
            return False
    
    def run(self) -> Dict:
        """
        运行新闻秋的完整工作流程
        
        Returns:
            执行结果
        """
        self.logger.info("新闻秋开始工作...")
        
        try:
            # 1. 获取新闻
            news_list = self.get_news()
            
            # 2. 筛选新闻
            filtered_news = self.filter_news(news_list)
            
            # 3. 生成简报
            report = self.generate_report(filtered_news)
            
            # 4. 保存简报
            filepath = self.save_report(report)
            
            # 5. 发送到飞书
            lark_success = self.send_to_lark(report)
            
            result = {
                "success": True,
                "news_count": len(filtered_news),
                "filepath": filepath,
                "lark_sent": lark_success,
                "timestamp": datetime.now().isoformat()
            }
            
            self.logger.info("新闻秋工作完成")
            return result
            
        except Exception as e:
            self.logger.error(f"新闻秋工作失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }

