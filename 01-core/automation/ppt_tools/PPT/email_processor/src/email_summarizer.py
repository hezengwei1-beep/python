# -*- coding: utf-8 -*-
"""
邮件摘要生成模块

使用 Claude API 生成邮件摘要和待办事项
"""

import json
import logging
from typing import Any, Dict, List, Optional

from anthropic import Anthropic

logger = logging.getLogger("email_processor.summarizer")


class EmailSummarizer:
    """
    邮件摘要生成器

    批量处理已分类的邮件，生成整体摘要和待办清单
    """

    def __init__(self, config: Dict[str, Any]):
        """
        初始化摘要生成器

        Args:
            config: 主配置字典
        """
        self.config = config

        # AI 配置
        ai_config = config.get("ai", {})
        self.model = ai_config.get("model", "claude-sonnet-4-20250514")
        self.max_tokens = ai_config.get("max_tokens", 1024)
        api_key = ai_config.get("api_key", "")

        # 初始化 Anthropic 客户端
        self.client = Anthropic(api_key=api_key)

        logger.info("摘要生成器已初始化")

    def generate_daily_summary(
        self,
        emails: List[Dict[str, Any]],
        date_str: str
    ) -> Dict[str, Any]:
        """
        生成每日邮件摘要

        Args:
            emails: 已分类的邮件列表
            date_str: 日期字符串

        Returns:
            包含摘要信息的字典
        """
        if not emails:
            return {
                "date": date_str,
                "total_count": 0,
                "summary": "今日无新邮件",
                "highlights": [],
                "category_breakdown": {}
            }

        # 统计各分类
        category_breakdown = self._count_by_category(emails)

        # 高优先级邮件
        high_priority = [e for e in emails if e.get("priority") == "high"]

        # 需要回复的邮件
        needs_reply = [e for e in emails if e.get("needs_reply")]

        # 生成整体摘要
        overall_summary = self._generate_overall_summary(
            emails, category_breakdown, high_priority, needs_reply
        )

        return {
            "date": date_str,
            "total_count": len(emails),
            "high_priority_count": len(high_priority),
            "needs_reply_count": len(needs_reply),
            "summary": overall_summary,
            "category_breakdown": category_breakdown,
            "high_priority_emails": high_priority,
            "needs_reply_emails": needs_reply
        }

    def _count_by_category(
        self,
        emails: List[Dict[str, Any]]
    ) -> Dict[str, Dict[str, int]]:
        """
        按分类统计邮件数量

        Args:
            emails: 邮件列表

        Returns:
            分类统计字典
        """
        breakdown: Dict[str, Dict[str, int]] = {}

        for email in emails:
            category = email.get("category", "OTHER")
            if category not in breakdown:
                breakdown[category] = {
                    "total": 0,
                    "high_priority": 0,
                    "needs_reply": 0
                }

            breakdown[category]["total"] += 1
            if email.get("priority") == "high":
                breakdown[category]["high_priority"] += 1
            if email.get("needs_reply"):
                breakdown[category]["needs_reply"] += 1

        return breakdown

    def _generate_overall_summary(
        self,
        emails: List[Dict[str, Any]],
        category_breakdown: Dict[str, Dict[str, int]],
        high_priority: List[Dict[str, Any]],
        needs_reply: List[Dict[str, Any]]
    ) -> str:
        """
        使用 AI 生成整体摘要

        Args:
            emails: 所有邮件
            category_breakdown: 分类统计
            high_priority: 高优先级邮件
            needs_reply: 需要回复的邮件

        Returns:
            整体摘要文本
        """
        # 构建摘要列表
        summaries = []
        for email in emails[:30]:  # 限制处理数量
            summaries.append(
                f"- [{email.get('category', 'OTHER')}] "
                f"{email.get('subject', '无主题')}: "
                f"{email.get('summary', '无摘要')}"
            )

        prompt = f"""请根据以下邮件摘要信息，生成一段简洁的每日邮件总结（2-3句话）。

## 统计信息
- 总邮件数: {len(emails)} 封
- 高优先级: {len(high_priority)} 封
- 需要回复: {len(needs_reply)} 封

## 分类统计
{json.dumps(category_breakdown, ensure_ascii=False, indent=2)}

## 邮件摘要
{chr(10).join(summaries)}

请用简洁的语言总结今日邮件的主要情况，突出需要关注的重点。只返回总结文本，不要其他内容。"""

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=300,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            return response.content[0].text.strip()

        except Exception as e:
            logger.error(f"生成摘要时出错: {e}")
            return f"今日共收到 {len(emails)} 封邮件，其中 {len(high_priority)} 封高优先级，{len(needs_reply)} 封需要回复。"

    def generate_action_items(
        self,
        emails: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        生成待办事项清单

        Args:
            emails: 已分类的邮件列表

        Returns:
            待办事项列表
        """
        action_items = []

        # 从高优先级邮件提取待办
        high_priority = [e for e in emails if e.get("priority") == "high"]
        for email in high_priority:
            action_items.append({
                "source": "high_priority",
                "priority": "高",
                "subject": email.get("subject", ""),
                "from": email.get("from_addr", ""),
                "category": email.get("category", ""),
                "action": email.get("suggested_action", "请尽快处理"),
                "deadline": email.get("deadline"),
                "summary": email.get("summary", "")
            })

        # 从需要回复的邮件提取待办
        needs_reply = [
            e for e in emails
            if e.get("needs_reply") and e.get("priority") != "high"
        ]
        for email in needs_reply:
            action_items.append({
                "source": "needs_reply",
                "priority": "中",
                "subject": email.get("subject", ""),
                "from": email.get("from_addr", ""),
                "category": email.get("category", ""),
                "action": "需要回复此邮件",
                "deadline": email.get("deadline"),
                "summary": email.get("summary", "")
            })

        # 按优先级排序
        priority_order = {"高": 0, "中": 1, "低": 2}
        action_items.sort(key=lambda x: priority_order.get(x["priority"], 2))

        return action_items

    def extract_key_topics(
        self,
        emails: List[Dict[str, Any]]
    ) -> List[str]:
        """
        提取邮件中的关键主题

        Args:
            emails: 邮件列表

        Returns:
            关键主题列表
        """
        # 收集所有要点
        all_points = []
        for email in emails:
            key_points = email.get("key_points", [])
            if isinstance(key_points, list):
                all_points.extend(key_points)

        if not all_points:
            return []

        # 使用 AI 提取关键主题
        prompt = f"""以下是今日邮件中提取的要点列表：

{chr(10).join(['- ' + p for p in all_points[:50]])}

请从中提取 5-8 个最重要的关键主题/关键词，用于快速了解今日邮件的核心内容。
只返回主题列表，每行一个，不要编号。"""

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=200,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            topics = response.content[0].text.strip().split("\n")
            return [t.strip("- ") for t in topics if t.strip()]

        except Exception as e:
            logger.error(f"提取关键主题时出错: {e}")
            return []

    def summarize_thread(
        self,
        emails: List[Dict[str, Any]]
    ) -> str:
        """
        总结邮件线程

        Args:
            emails: 同一线程的邮件列表（按时间排序）

        Returns:
            线程摘要
        """
        if not emails:
            return "无邮件内容"

        # 构建对话历史
        thread_content = []
        for email in emails:
            thread_content.append(
                f"**{email.get('from_addr', '未知')}** ({email.get('date', '')}):\n"
                f"{email.get('body', '无内容')[:500]}"
            )

        prompt = f"""请总结以下邮件往来的要点：

{chr(10).join(thread_content)}

请用 2-3 句话概括这个邮件线程的主要内容和当前状态。"""

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=200,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            return response.content[0].text.strip()

        except Exception as e:
            logger.error(f"总结邮件线程时出错: {e}")
            return "无法生成线程摘要"
