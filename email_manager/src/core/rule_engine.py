"""规则引擎模块

评估邮件是否匹配分类规则，复用 FilterRegistry 模式。
"""

import re
import fnmatch
from typing import Optional, Dict, Callable, TYPE_CHECKING

from ..models.email import Email
from ..domain.classification import (
    RuleConditionType,
    ConditionOperator,
    RuleCondition,
    ClassificationRule,
)
from ..utils.logger import Logger

if TYPE_CHECKING:
    from ..interfaces.protocols import ILogger


class RuleEngine:
    """规则引擎

    评估邮件是否匹配指定规则，支持注册自定义条件评估器。

    Example:
        engine = RuleEngine()
        rule = ClassificationRule(...)
        if engine.evaluate(email, rule):
            print("邮件匹配规则")
    """

    def __init__(self, logger: Optional['ILogger'] = None):
        """初始化规则引擎

        Args:
            logger: 可选的日志记录器
        """
        self.logger = logger or Logger()
        self._evaluators: Dict[RuleConditionType, Callable] = {}
        self._register_default_evaluators()

    def _register_default_evaluators(self) -> None:
        """注册默认条件评估器"""
        self._evaluators[RuleConditionType.SENDER] = self._evaluate_sender
        self._evaluators[RuleConditionType.SUBJECT] = self._evaluate_subject
        self._evaluators[RuleConditionType.DOMAIN] = self._evaluate_domain
        self._evaluators[RuleConditionType.KEYWORD] = self._evaluate_keyword
        self._evaluators[RuleConditionType.HAS_ATTACHMENT] = self._evaluate_has_attachment
        self._evaluators[RuleConditionType.IS_REPLY] = self._evaluate_is_reply
        self._evaluators[RuleConditionType.DATE_RANGE] = self._evaluate_date_range
        self._evaluators[RuleConditionType.RECIPIENT] = self._evaluate_recipient

    def register_evaluator(
        self,
        condition_type: RuleConditionType,
        evaluator: Callable[[Email, RuleCondition], bool]
    ) -> None:
        """注册自定义条件评估器

        Args:
            condition_type: 条件类型
            evaluator: 评估函数，接收 (email, condition) 返回 bool
        """
        self._evaluators[condition_type] = evaluator
        self.logger.debug(f"注册条件评估器: {condition_type.value}")

    def evaluate(self, email: Email, rule: ClassificationRule) -> bool:
        """评估邮件是否匹配规则

        Args:
            email: 要评估的邮件
            rule: 分类规则

        Returns:
            是否匹配规则
        """
        if not rule.enabled:
            return False

        if not rule.conditions:
            return False

        results = [
            self._evaluate_condition(email, condition)
            for condition in rule.conditions
        ]

        # match_all=True: 所有条件都满足（AND）
        # match_all=False: 任一条件满足（OR）
        if rule.match_all:
            return all(results)
        else:
            return any(results)

    def _evaluate_condition(self, email: Email, condition: RuleCondition) -> bool:
        """评估单个条件

        Args:
            email: 邮件对象
            condition: 规则条件

        Returns:
            条件是否满足
        """
        evaluator = self._evaluators.get(condition.condition_type)
        if not evaluator:
            self.logger.warning(f"未知条件类型: {condition.condition_type}")
            return False

        try:
            return evaluator(email, condition)
        except Exception as e:
            self.logger.error(f"评估条件时出错: {e}")
            return False

    def _match_string(
        self,
        text: str,
        condition: RuleCondition
    ) -> bool:
        """通用字符串匹配

        Args:
            text: 要匹配的文本
            condition: 条件（包含运算符和值）

        Returns:
            是否匹配
        """
        if text is None:
            text = ""

        value = condition.value
        if value is None:
            return False

        # 处理大小写
        if not condition.case_sensitive:
            text = text.lower()
            if isinstance(value, str):
                value = value.lower()
            elif isinstance(value, list):
                value = [v.lower() if isinstance(v, str) else v for v in value]

        op = condition.operator

        if op == ConditionOperator.EQUALS:
            return text == value

        elif op == ConditionOperator.CONTAINS:
            return value in text

        elif op == ConditionOperator.STARTS_WITH:
            return text.startswith(value)

        elif op == ConditionOperator.ENDS_WITH:
            return text.endswith(value)

        elif op == ConditionOperator.MATCHES:
            # 支持通配符 * 和正则表达式
            if '*' in value and not value.startswith('^'):
                # 通配符模式
                return fnmatch.fnmatch(text, value)
            else:
                # 正则模式
                flags = 0 if condition.case_sensitive else re.IGNORECASE
                try:
                    return bool(re.search(value, text, flags))
                except re.error:
                    return False

        elif op == ConditionOperator.IN_LIST:
            if isinstance(value, list):
                return text in value
            return False

        elif op == ConditionOperator.NOT_EQUALS:
            return text != value

        elif op == ConditionOperator.NOT_CONTAINS:
            return value not in text

        return False

    def _evaluate_sender(self, email: Email, condition: RuleCondition) -> bool:
        """评估发件人条件"""
        # 匹配发件人邮箱或名称
        return (
            self._match_string(email.sender_email, condition) or
            self._match_string(email.sender_name, condition)
        )

    def _evaluate_subject(self, email: Email, condition: RuleCondition) -> bool:
        """评估主题条件"""
        return self._match_string(email.subject, condition)

    def _evaluate_domain(self, email: Email, condition: RuleCondition) -> bool:
        """评估发件人域名条件"""
        domain = self._extract_domain(email.sender_email)
        return self._match_string(domain, condition)

    def _evaluate_keyword(self, email: Email, condition: RuleCondition) -> bool:
        """评估正文关键词条件"""
        # 搜索主题、预览和正文
        text = f"{email.subject} {email.preview} {email.body_text}"
        return self._match_string(text, condition)

    def _evaluate_has_attachment(self, email: Email, condition: RuleCondition) -> bool:
        """评估附件条件"""
        expected = condition.value
        if isinstance(expected, str):
            expected = expected.lower() in ('true', '1', 'yes')
        return email.has_attachments == expected

    def _evaluate_is_reply(self, email: Email, condition: RuleCondition) -> bool:
        """评估是否为回复邮件"""
        expected = condition.value
        if isinstance(expected, str):
            expected = expected.lower() in ('true', '1', 'yes')

        # 检查主题是否以 Re: 或 回复: 开头
        subject = email.subject.lower().strip() if email.subject else ""
        is_reply = (
            subject.startswith('re:') or
            subject.startswith('回复:') or
            subject.startswith('答复:') or
            subject.startswith('re：') or
            subject.startswith('回复：')
        )
        return is_reply == expected

    def _evaluate_date_range(self, email: Email, condition: RuleCondition) -> bool:
        """评估日期范围条件"""
        if not email.received_date:
            return False

        value = condition.value
        if not isinstance(value, dict):
            return False

        date_from = value.get('from')
        date_to = value.get('to')

        from datetime import datetime

        if date_from:
            if isinstance(date_from, str):
                date_from = datetime.fromisoformat(date_from)
            if email.received_date < date_from:
                return False

        if date_to:
            if isinstance(date_to, str):
                date_to = datetime.fromisoformat(date_to)
            if email.received_date > date_to:
                return False

        return True

    def _evaluate_recipient(self, email: Email, condition: RuleCondition) -> bool:
        """评估收件人条件"""
        for recipient in email.recipients:
            if self._match_string(recipient, condition):
                return True
        return False

    @staticmethod
    def _extract_domain(email_address: str) -> str:
        """从邮箱地址提取域名

        Args:
            email_address: 邮箱地址

        Returns:
            域名部分
        """
        if not email_address or '@' not in email_address:
            return ""
        return email_address.split('@')[-1].lower()
