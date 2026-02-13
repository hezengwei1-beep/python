# -*- coding: utf-8 -*-
"""
AI 邮件分类模块

使用 Claude API 对邮件进行智能分类和分析
"""

import json
import logging
from typing import Any, Dict, List, Optional

from anthropic import Anthropic

logger = logging.getLogger("email_processor.classifier")


class EmailClassifier:
    """
    邮件分类器

    使用 Claude API 对邮件进行分类、优先级判断和摘要提取
    """

    def __init__(self, config: Dict[str, Any], categories: Dict[str, Any]):
        """
        初始化分类器

        Args:
            config: 主配置字典
            categories: 分类规则配置
        """
        self.config = config
        self.categories = categories

        # AI 配置
        ai_config = config.get("ai", {})
        self.model = ai_config.get("model", "claude-sonnet-4-20250514")
        self.max_tokens = ai_config.get("max_tokens", 1024)
        self.temperature = ai_config.get("temperature", 0.3)
        api_key = ai_config.get("api_key", "")

        # 初始化 Anthropic 客户端
        self.client = Anthropic(api_key=api_key)

        # 构建分类提示
        self._build_category_prompt()

        logger.info(f"分类器已初始化，使用模型: {self.model}")

    def _build_category_prompt(self) -> None:
        """构建分类相关的提示信息"""
        # 获取分类列表
        cat_list = self.categories.get("categories", [])
        self.category_codes = [cat["code"] for cat in cat_list]

        # 构建分类描述
        cat_descriptions = []
        for cat in cat_list:
            keywords = ", ".join(cat.get("keywords", [])[:5])  # 只取前5个关键词
            cat_descriptions.append(
                f"- {cat['code']}: {cat['name']} - {cat.get('description', '')}\n"
                f"  关键词: {keywords}"
            )

        self.category_prompt = "\n".join(cat_descriptions)

        # 获取全局紧急关键词
        global_keywords = self.categories.get("global_priority_keywords", [])
        self.priority_keywords_prompt = ", ".join(global_keywords)

    def classify_email(self, email_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        对单封邮件进行分类分析

        Args:
            email_data: 邮件数据字典，包含 subject, from_addr, body 等

        Returns:
            分类结果字典，包含：
            - category: 分类代码
            - priority: 优先级 (high/medium/low)
            - summary: 摘要
            - key_points: 要点列表
            - suggested_action: 建议操作
            - needs_reply: 是否需要回复
            - deadline: 截止日期（如有）
        """
        subject = email_data.get("subject", "")
        from_addr = email_data.get("from_addr", "")
        body = email_data.get("body", "")

        # 构建分析提示
        prompt = self._build_analysis_prompt(subject, from_addr, body)

        try:
            # 调用 Claude API
            response = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            # 解析响应
            result_text = response.content[0].text
            result = self._parse_response(result_text)

            logger.debug(f"邮件分类完成: {subject[:30]}... -> {result.get('category')}")
            return result

        except Exception as e:
            logger.error(f"分类邮件时出错: {e}")
            return self._get_default_result()

    def classify_batch(
        self,
        emails: List[Dict[str, Any]],
        batch_size: int = 20
    ) -> List[Dict[str, Any]]:
        """
        批量分类邮件

        Args:
            emails: 邮件列表
            batch_size: 每批处理数量

        Returns:
            分类结果列表
        """
        results = []
        total = len(emails)

        for i, email_data in enumerate(emails):
            try:
                result = self.classify_email(email_data)
                # 合并原始邮件数据和分类结果
                combined = {**email_data, **result}
                results.append(combined)

                if (i + 1) % 10 == 0:
                    logger.info(f"已处理 {i + 1}/{total} 封邮件")

            except Exception as e:
                logger.error(f"处理邮件 {i + 1} 时出错: {e}")
                # 添加默认结果
                combined = {**email_data, **self._get_default_result()}
                results.append(combined)

        return results

    def _build_analysis_prompt(
        self,
        subject: str,
        from_addr: str,
        body: str
    ) -> str:
        """
        构建分析提示

        Args:
            subject: 邮件主题
            from_addr: 发件人
            body: 邮件正文

        Returns:
            完整的分析提示
        """
        return f"""你是一个专业的邮件分析助手，负责帮助机械革命品牌售后服务负责人处理邮件。

请分析以下邮件，并提供分类和摘要信息。

## 可用分类
{self.category_prompt}

## 紧急关键词
包含以下关键词视为高优先级: {self.priority_keywords_prompt}

## 邮件内容
**发件人**: {from_addr}
**主题**: {subject}
**正文**:
{body}

## 请按以下 JSON 格式返回分析结果（只返回 JSON，不要其他内容）：
```json
{{
    "category": "分类代码（从上面的分类中选择，如 NA_BIZ、SERVICE_CENTER 等，如果都不匹配则使用 OTHER）",
    "priority": "优先级（high/medium/low）",
    "summary": "一句话摘要（不超过50字）",
    "key_points": ["要点1", "要点2", "要点3"],
    "suggested_action": "建议的处理方式",
    "needs_reply": true或false,
    "deadline": "截止日期（如有，格式 YYYY-MM-DD，如无则为 null）"
}}
```

注意：
1. 根据邮件内容判断分类，优先匹配关键词
2. 包含紧急关键词或涉及投诉、库存告急等情况标记为高优先级
3. 需要回复的邮件（如询问、请求等）标记 needs_reply 为 true
4. 摘要要简洁明了，突出核心信息
5. 只返回 JSON，不要任何解释或额外文字"""

    def _parse_response(self, response_text: str) -> Dict[str, Any]:
        """
        解析 Claude 响应

        Args:
            response_text: API 响应文本

        Returns:
            解析后的结果字典
        """
        try:
            # 尝试提取 JSON
            text = response_text.strip()

            # 处理 markdown 代码块
            if "```json" in text:
                start = text.find("```json") + 7
                end = text.find("```", start)
                text = text[start:end].strip()
            elif "```" in text:
                start = text.find("```") + 3
                end = text.find("```", start)
                text = text[start:end].strip()

            # 解析 JSON
            result = json.loads(text)

            # 验证必要字段
            required_fields = ["category", "priority", "summary"]
            for field in required_fields:
                if field not in result:
                    result[field] = self._get_default_result()[field]

            # 验证分类代码
            if result["category"] not in self.category_codes + ["OTHER"]:
                result["category"] = "OTHER"

            # 验证优先级
            if result["priority"] not in ["high", "medium", "low"]:
                result["priority"] = "medium"

            # 确保 key_points 是列表
            if not isinstance(result.get("key_points"), list):
                result["key_points"] = []

            # 确保 needs_reply 是布尔值
            result["needs_reply"] = bool(result.get("needs_reply", False))

            return result

        except json.JSONDecodeError as e:
            logger.warning(f"解析 JSON 响应失败: {e}")
            return self._get_default_result()
        except Exception as e:
            logger.warning(f"处理响应时出错: {e}")
            return self._get_default_result()

    def _get_default_result(self) -> Dict[str, Any]:
        """获取默认分类结果"""
        return {
            "category": "OTHER",
            "priority": "medium",
            "summary": "无法自动分析",
            "key_points": [],
            "suggested_action": "请人工审核",
            "needs_reply": False,
            "deadline": None
        }

    def quick_categorize(self, subject: str, body: str) -> str:
        """
        快速分类（基于关键词，不调用 API）

        Args:
            subject: 邮件主题
            body: 邮件正文

        Returns:
            分类代码
        """
        text = f"{subject} {body}".lower()

        for cat in self.categories.get("categories", []):
            keywords = cat.get("keywords", [])
            for keyword in keywords:
                if keyword.lower() in text:
                    return cat["code"]

        return "OTHER"

    def check_priority(self, subject: str, body: str) -> str:
        """
        快速检查优先级（基于关键词，不调用 API）

        Args:
            subject: 邮件主题
            body: 邮件正文

        Returns:
            优先级 (high/medium/low)
        """
        text = f"{subject} {body}".lower()

        # 检查全局紧急关键词
        global_keywords = self.categories.get("global_priority_keywords", [])
        for keyword in global_keywords:
            if keyword.lower() in text:
                return "high"

        # 检查各分类的优先级关键词
        for cat in self.categories.get("categories", []):
            priority_keywords = cat.get("priority_keywords", [])
            for keyword in priority_keywords:
                if keyword.lower() in text:
                    return "high"

        return "medium"
