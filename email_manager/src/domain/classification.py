"""邮件分类领域模型

定义自动分类系统所需的枚举、数据类和类型。
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, List, Any, Dict
from datetime import datetime


class RuleConditionType(Enum):
    """规则条件类型"""
    SENDER = "sender"               # 发件人匹配（邮箱或名称）
    SUBJECT = "subject"             # 主题匹配
    DOMAIN = "domain"               # 发件人域名
    KEYWORD = "keyword"             # 正文关键词
    HAS_ATTACHMENT = "has_attachment"  # 有附件
    IS_REPLY = "is_reply"           # 是回复邮件
    DATE_RANGE = "date_range"       # 日期范围
    RECIPIENT = "recipient"         # 收件人匹配


class RuleActionType(Enum):
    """规则动作类型"""
    MOVE = "move"                   # 移动到文件夹
    TAG = "tag"                     # 添加标签
    STAR = "star"                   # 添加星标
    MARK_IMPORTANT = "important"    # 标记重要
    MARK_READ = "read"              # 标记已读
    DELETE = "delete"               # 删除（移到废纸篓）


class ConditionOperator(Enum):
    """条件运算符"""
    EQUALS = "eq"                   # 完全匹配
    CONTAINS = "contains"           # 包含
    STARTS_WITH = "starts"          # 开头匹配
    ENDS_WITH = "ends"              # 结尾匹配
    MATCHES = "matches"             # 正则匹配
    IN_LIST = "in"                  # 在列表中
    NOT_EQUALS = "neq"              # 不等于
    NOT_CONTAINS = "not_contains"   # 不包含


class PresetCategory(Enum):
    """预设分类类别"""
    NEWSLETTER = "newsletter"       # 新闻订阅
    SOCIAL = "social"               # 社交网络
    PROMOTION = "promotion"         # 促销广告
    WORK = "work"                   # 工作相关
    FINANCE = "finance"             # 财务账单
    TRAVEL = "travel"               # 旅行出行
    SHOPPING = "shopping"           # 购物订单

    @property
    def display_name(self) -> str:
        """获取中文显示名称"""
        names = {
            PresetCategory.NEWSLETTER: '新闻订阅',
            PresetCategory.SOCIAL: '社交网络',
            PresetCategory.PROMOTION: '促销广告',
            PresetCategory.WORK: '工作相关',
            PresetCategory.FINANCE: '财务账单',
            PresetCategory.TRAVEL: '旅行出行',
            PresetCategory.SHOPPING: '购物订单',
        }
        return names.get(self, self.value)

    @property
    def folder_name(self) -> str:
        """获取对应的文件夹名称"""
        return self.value


@dataclass
class RuleCondition:
    """规则条件

    Attributes:
        condition_type: 条件类型
        operator: 运算符
        value: 匹配值
        case_sensitive: 是否区分大小写
    """
    condition_type: RuleConditionType
    operator: ConditionOperator
    value: Any
    case_sensitive: bool = False

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'condition_type': self.condition_type.value,
            'operator': self.operator.value,
            'value': self.value,
            'case_sensitive': self.case_sensitive,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'RuleCondition':
        """从字典创建"""
        return cls(
            condition_type=RuleConditionType(data['condition_type']),
            operator=ConditionOperator(data['operator']),
            value=data['value'],
            case_sensitive=data.get('case_sensitive', False),
        )


@dataclass
class RuleAction:
    """规则动作

    Attributes:
        action_type: 动作类型
        value: 动作参数（如移动目标文件夹、标签名称）
    """
    action_type: RuleActionType
    value: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'action_type': self.action_type.value,
            'value': self.value,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'RuleAction':
        """从字典创建"""
        return cls(
            action_type=RuleActionType(data['action_type']),
            value=data.get('value'),
        )


@dataclass
class ClassificationRule:
    """分类规则

    Attributes:
        rule_id: 规则唯一标识
        name: 规则名称
        conditions: 条件列表
        actions: 动作列表
        match_all: True 表示所有条件都要满足（AND），False 表示满足任一条件（OR）
        priority: 优先级，数字越大优先级越高
        enabled: 是否启用
        created_at: 创建时间
        preset_category: 预设分类（如果是预设规则）
        description: 规则描述
    """
    rule_id: str
    name: str
    conditions: List[RuleCondition]
    actions: List[RuleAction]
    match_all: bool = True
    priority: int = 0
    enabled: bool = True
    created_at: datetime = field(default_factory=datetime.now)
    preset_category: Optional[PresetCategory] = None
    description: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典（用于持久化）"""
        return {
            'rule_id': self.rule_id,
            'name': self.name,
            'conditions': [c.to_dict() for c in self.conditions],
            'actions': [a.to_dict() for a in self.actions],
            'match_all': self.match_all,
            'priority': self.priority,
            'enabled': self.enabled,
            'created_at': self.created_at.isoformat(),
            'preset_category': self.preset_category.value if self.preset_category else None,
            'description': self.description,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ClassificationRule':
        """从字典创建"""
        preset = None
        if data.get('preset_category'):
            preset = PresetCategory(data['preset_category'])

        return cls(
            rule_id=data['rule_id'],
            name=data['name'],
            conditions=[RuleCondition.from_dict(c) for c in data['conditions']],
            actions=[RuleAction.from_dict(a) for a in data['actions']],
            match_all=data.get('match_all', True),
            priority=data.get('priority', 0),
            enabled=data.get('enabled', True),
            created_at=datetime.fromisoformat(data['created_at']) if data.get('created_at') else datetime.now(),
            preset_category=preset,
            description=data.get('description', ''),
        )


@dataclass
class ClassificationResult:
    """分类结果

    Attributes:
        email_id: 邮件 ID
        matched_rules: 匹配的规则 ID 列表
        actions_applied: 已应用的动作列表
        success: 是否成功
        error_message: 错误信息
    """
    email_id: str
    matched_rules: List[str]
    actions_applied: List[RuleAction]
    success: bool
    error_message: Optional[str] = None

    @property
    def has_matches(self) -> bool:
        """是否有匹配的规则"""
        return len(self.matched_rules) > 0
