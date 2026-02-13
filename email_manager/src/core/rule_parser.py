"""规则 DSL 解析器

支持简洁的规则定义语法：
    from:newsletter@* -> move:newsletters
    subject:促销|优惠 -> move:promotions, tag:promo
    domain:company.com -> tag:work, important
    has_attachment:true -> star
"""

import re
import uuid
from pathlib import Path
from typing import Optional, List, Dict, TYPE_CHECKING

from ..domain.classification import (
    RuleConditionType,
    ConditionOperator,
    RuleActionType,
    RuleCondition,
    RuleAction,
    ClassificationRule,
)
from ..utils.logger import Logger

if TYPE_CHECKING:
    from ..interfaces.protocols import ILogger


class RuleDSLError(Exception):
    """DSL 解析错误"""
    pass


class RuleDSLParser:
    """规则 DSL 解析器

    DSL 语法:
        <condition> -> <action>[, <action>...]

    条件语法:
        from:<pattern>          发件人匹配
        sender:<pattern>        发件人匹配（同 from）
        subject:<pattern>       主题匹配
        domain:<pattern>        发件人域名匹配
        keyword:<pattern>       关键词匹配
        has_attachment:true     有附件
        is_reply:true           是回复邮件

    动作语法:
        move:<folder>           移动到文件夹
        tag:<name>              添加标签
        star                    添加星标
        important               标记重要
        read                    标记已读
        delete                  删除

    模式语法:
        text                    精确匹配
        text*                   前缀匹配
        *text                   后缀匹配
        *text*                  包含匹配
        text1|text2             任一匹配

    Example:
        parser = RuleDSLParser()
        rule = parser.parse("from:newsletter@* -> move:newsletters")
    """

    # 条件类型映射
    CONDITION_TYPES = {
        'from': RuleConditionType.SENDER,
        'sender': RuleConditionType.SENDER,
        'subject': RuleConditionType.SUBJECT,
        'domain': RuleConditionType.DOMAIN,
        'keyword': RuleConditionType.KEYWORD,
        'has_attachment': RuleConditionType.HAS_ATTACHMENT,
        'has_attachments': RuleConditionType.HAS_ATTACHMENT,
        'is_reply': RuleConditionType.IS_REPLY,
        'recipient': RuleConditionType.RECIPIENT,
        'to': RuleConditionType.RECIPIENT,
    }

    # 动作类型映射
    ACTION_TYPES = {
        'move': RuleActionType.MOVE,
        'tag': RuleActionType.TAG,
        'star': RuleActionType.STAR,
        'important': RuleActionType.MARK_IMPORTANT,
        'read': RuleActionType.MARK_READ,
        'delete': RuleActionType.DELETE,
    }

    def __init__(self, logger: Optional['ILogger'] = None):
        """初始化解析器

        Args:
            logger: 可选的日志记录器
        """
        self.logger = logger or Logger()

    def parse(self, dsl: str, rule_id: Optional[str] = None) -> ClassificationRule:
        """解析单条 DSL 规则

        Args:
            dsl: DSL 规则字符串
            rule_id: 可选的规则 ID，不提供则自动生成

        Returns:
            解析后的分类规则

        Raises:
            RuleDSLError: 解析失败时抛出
        """
        dsl = dsl.strip()
        if not dsl or dsl.startswith('#'):
            raise RuleDSLError("空规则或注释")

        # 分割条件和动作
        if ' -> ' not in dsl:
            raise RuleDSLError(f"规则格式错误，缺少 ' -> '：{dsl}")

        parts = dsl.split(' -> ', 1)
        if len(parts) != 2:
            raise RuleDSLError(f"规则格式错误：{dsl}")

        condition_part = parts[0].strip()
        action_part = parts[1].strip()

        # 解析条件
        conditions = self._parse_conditions(condition_part)
        if not conditions:
            raise RuleDSLError(f"无有效条件：{condition_part}")

        # 解析动作
        actions = self._parse_actions(action_part)
        if not actions:
            raise RuleDSLError(f"无有效动作：{action_part}")

        # 生成规则名称
        name = self._generate_rule_name(conditions, actions)

        return ClassificationRule(
            rule_id=rule_id or f"dsl-{uuid.uuid4().hex[:8]}",
            name=name,
            conditions=conditions,
            actions=actions,
            match_all=True,  # DSL 默认 AND 逻辑
            priority=0,
            enabled=True,
            description=f"DSL 规则: {dsl}",
        )

    def _parse_conditions(self, condition_str: str) -> List[RuleCondition]:
        """解析条件部分

        Args:
            condition_str: 条件字符串

        Returns:
            条件列表
        """
        conditions = []

        # 支持多条件用 AND 或 , 分隔
        parts = re.split(r'\s+AND\s+|,\s*', condition_str, flags=re.IGNORECASE)

        for part in parts:
            part = part.strip()
            if not part:
                continue

            condition = self._parse_single_condition(part)
            if condition:
                conditions.append(condition)

        return conditions

    def _parse_single_condition(self, condition_str: str) -> Optional[RuleCondition]:
        """解析单个条件

        Args:
            condition_str: 单个条件字符串

        Returns:
            条件对象
        """
        # 格式: type:value
        if ':' not in condition_str:
            return None

        type_str, value = condition_str.split(':', 1)
        type_str = type_str.strip().lower()
        value = value.strip()

        condition_type = self.CONDITION_TYPES.get(type_str)
        if not condition_type:
            self.logger.warning(f"未知条件类型: {type_str}")
            return None

        # 确定运算符
        operator = self._determine_operator(value)

        # 处理布尔值
        if condition_type in (RuleConditionType.HAS_ATTACHMENT, RuleConditionType.IS_REPLY):
            value = value.lower() in ('true', '1', 'yes', '是')

        return RuleCondition(
            condition_type=condition_type,
            operator=operator,
            value=value,
            case_sensitive=False,
        )

    def _determine_operator(self, value: str) -> ConditionOperator:
        """根据值确定运算符

        Args:
            value: 条件值

        Returns:
            运算符
        """
        if not isinstance(value, str):
            return ConditionOperator.EQUALS

        # 包含 | 表示多选匹配
        if '|' in value:
            return ConditionOperator.MATCHES

        # 通配符模式
        if value.startswith('*') and value.endswith('*'):
            return ConditionOperator.CONTAINS
        elif value.startswith('*'):
            return ConditionOperator.ENDS_WITH
        elif value.endswith('*'):
            return ConditionOperator.STARTS_WITH
        elif '*' in value:
            return ConditionOperator.MATCHES

        return ConditionOperator.CONTAINS

    def _parse_actions(self, action_str: str) -> List[RuleAction]:
        """解析动作部分

        Args:
            action_str: 动作字符串

        Returns:
            动作列表
        """
        actions = []

        # 用逗号分隔多个动作
        parts = action_str.split(',')

        for part in parts:
            part = part.strip()
            if not part:
                continue

            action = self._parse_single_action(part)
            if action:
                actions.append(action)

        return actions

    def _parse_single_action(self, action_str: str) -> Optional[RuleAction]:
        """解析单个动作

        Args:
            action_str: 单个动作字符串

        Returns:
            动作对象
        """
        # 格式: type:value 或 type
        if ':' in action_str:
            type_str, value = action_str.split(':', 1)
            type_str = type_str.strip().lower()
            value = value.strip()
        else:
            type_str = action_str.strip().lower()
            value = None

        action_type = self.ACTION_TYPES.get(type_str)
        if not action_type:
            self.logger.warning(f"未知动作类型: {type_str}")
            return None

        return RuleAction(
            action_type=action_type,
            value=value,
        )

    def _generate_rule_name(
        self,
        conditions: List[RuleCondition],
        actions: List[RuleAction]
    ) -> str:
        """生成规则名称

        Args:
            conditions: 条件列表
            actions: 动作列表

        Returns:
            规则名称
        """
        # 使用第一个条件和动作生成名称
        if conditions:
            cond = conditions[0]
            cond_desc = f"{cond.condition_type.value}:{cond.value}"
        else:
            cond_desc = "unknown"

        if actions:
            action = actions[0]
            if action.value:
                action_desc = f"{action.action_type.value}:{action.value}"
            else:
                action_desc = action.action_type.value
        else:
            action_desc = "unknown"

        return f"{cond_desc} -> {action_desc}"

    def parse_file(self, filepath: Path) -> List[ClassificationRule]:
        """从文件解析多条规则

        文件格式：每行一条规则，# 开头为注释

        Args:
            filepath: 规则文件路径

        Returns:
            规则列表
        """
        rules = []

        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    # 跳过空行和注释
                    if not line or line.startswith('#'):
                        continue

                    try:
                        rule = self.parse(line, rule_id=f"file-{line_num}")
                        rules.append(rule)
                    except RuleDSLError as e:
                        self.logger.warning(f"第 {line_num} 行解析失败: {e}")

        except FileNotFoundError:
            self.logger.error(f"规则文件不存在: {filepath}")
        except Exception as e:
            self.logger.error(f"读取规则文件失败: {e}")

        return rules

    def to_dsl(self, rule: ClassificationRule) -> str:
        """将规则转换为 DSL 字符串

        Args:
            rule: 分类规则

        Returns:
            DSL 字符串
        """
        # 构建条件部分
        condition_parts = []
        for cond in rule.conditions:
            # 反向查找条件类型名称
            type_name = cond.condition_type.value
            if cond.condition_type == RuleConditionType.SENDER:
                type_name = "from"

            if isinstance(cond.value, bool):
                value_str = "true" if cond.value else "false"
            else:
                value_str = str(cond.value)

            condition_parts.append(f"{type_name}:{value_str}")

        # 构建动作部分
        action_parts = []
        for action in rule.actions:
            type_name = action.action_type.value
            if action.value:
                action_parts.append(f"{type_name}:{action.value}")
            else:
                action_parts.append(type_name)

        return f"{', '.join(condition_parts)} -> {', '.join(action_parts)}"

    def validate(self, dsl: str) -> bool:
        """验证 DSL 语法是否正确

        Args:
            dsl: DSL 字符串

        Returns:
            是否有效
        """
        try:
            self.parse(dsl)
            return True
        except RuleDSLError:
            return False
