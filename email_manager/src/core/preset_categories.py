"""预设分类管理器

内置 7 种常见邮件分类规则：新闻订阅、社交、促销、工作、财务、旅行、购物。
"""

from typing import Optional, List, Dict, TYPE_CHECKING
from datetime import datetime
import uuid

from ..models.email import Email
from ..domain.classification import (
    PresetCategory,
    RuleConditionType,
    ConditionOperator,
    RuleActionType,
    RuleCondition,
    RuleAction,
    ClassificationRule,
)
from .rule_engine import RuleEngine
from ..utils.logger import Logger

if TYPE_CHECKING:
    from ..interfaces.protocols import ILogger


class PresetCategoryManager:
    """预设分类管理器

    提供内置的邮件分类规则，支持自动识别常见邮件类型。

    Example:
        manager = PresetCategoryManager()
        category = manager.classify_email(email)
        if category == PresetCategory.NEWSLETTER:
            print("这是新闻订阅邮件")
    """

    # 新闻订阅关键词
    NEWSLETTER_PATTERNS = [
        'newsletter', 'digest', 'weekly', 'daily', 'monthly',
        'noreply', 'no-reply', 'notifications', 'updates',
        '订阅', '周刊', '日报', '月刊', '通讯',
    ]

    # 社交网络域名
    SOCIAL_DOMAINS = [
        'facebook.com', 'twitter.com', 'linkedin.com', 'instagram.com',
        'weibo.com', 'weixin.qq.com', 'wechat.com', 'douyin.com',
        'tiktok.com', 'snapchat.com', 'pinterest.com', 'reddit.com',
        'zhihu.com', 'xiaohongshu.com', 'bilibili.com',
    ]

    # 促销关键词
    PROMOTION_KEYWORDS = [
        '促销', '优惠', '折扣', '特价', '限时', '秒杀', '满减',
        '红包', '代金券', '优惠券', '积分', '会员日',
        'sale', 'discount', 'offer', 'deal', 'promo', 'coupon',
        'save', 'off', 'clearance', 'limited time',
    ]

    # 财务关键词和域名
    FINANCE_PATTERNS = [
        'bank', 'credit', 'debit', 'statement', 'transaction',
        '银行', '账单', '交易', '还款', '信用卡', '储蓄',
        'alipay', 'wechatpay', 'paypal', 'stripe',
        '支付宝', '微信支付', '花呗', '借呗',
    ]

    # 旅行关键词和域名
    TRAVEL_PATTERNS = [
        'airline', 'flight', 'booking', 'hotel', 'reservation',
        'itinerary', 'boarding', 'check-in', 'check-out',
        '机票', '航班', '酒店', '预订', '行程', '登机',
        '12306', 'ctrip', 'qunar', 'fliggy', 'airbnb',
        '携程', '去哪儿', '飞猪',
    ]

    # 购物关键词和域名
    SHOPPING_PATTERNS = [
        'order', 'shipment', 'delivery', 'tracking', 'shipped',
        '订单', '发货', '物流', '快递', '签收', '配送',
        'taobao', 'tmall', 'jd.com', 'amazon', 'ebay',
        '淘宝', '天猫', '京东', '拼多多', '苏宁',
    ]

    def __init__(self, logger: Optional['ILogger'] = None):
        """初始化预设分类管理器

        Args:
            logger: 可选的日志记录器
        """
        self.logger = logger or Logger()
        self._rule_engine = RuleEngine(logger)
        self._preset_rules: Dict[PresetCategory, ClassificationRule] = {}
        self._work_domains: List[str] = []

        self._build_preset_rules()

    def _build_preset_rules(self) -> None:
        """构建所有预设规则"""
        self._preset_rules[PresetCategory.NEWSLETTER] = self._build_newsletter_rule()
        self._preset_rules[PresetCategory.SOCIAL] = self._build_social_rule()
        self._preset_rules[PresetCategory.PROMOTION] = self._build_promotion_rule()
        self._preset_rules[PresetCategory.FINANCE] = self._build_finance_rule()
        self._preset_rules[PresetCategory.TRAVEL] = self._build_travel_rule()
        self._preset_rules[PresetCategory.SHOPPING] = self._build_shopping_rule()
        # WORK 规则需要用户配置工作域名，延迟构建

    def _build_newsletter_rule(self) -> ClassificationRule:
        """构建新闻订阅规则"""
        conditions = [
            RuleCondition(
                condition_type=RuleConditionType.SENDER,
                operator=ConditionOperator.MATCHES,
                value='|'.join(self.NEWSLETTER_PATTERNS),
                case_sensitive=False,
            )
        ]
        actions = [
            RuleAction(RuleActionType.MOVE, PresetCategory.NEWSLETTER.folder_name),
        ]
        return ClassificationRule(
            rule_id=f"preset-{PresetCategory.NEWSLETTER.value}",
            name="新闻订阅",
            conditions=conditions,
            actions=actions,
            match_all=False,
            priority=10,
            preset_category=PresetCategory.NEWSLETTER,
            description="自动识别新闻订阅、通讯和定期更新邮件",
        )

    def _build_social_rule(self) -> ClassificationRule:
        """构建社交网络规则"""
        # 使用域名匹配
        domain_pattern = '|'.join(d.replace('.', r'\.') for d in self.SOCIAL_DOMAINS)
        conditions = [
            RuleCondition(
                condition_type=RuleConditionType.DOMAIN,
                operator=ConditionOperator.MATCHES,
                value=domain_pattern,
                case_sensitive=False,
            )
        ]
        actions = [
            RuleAction(RuleActionType.MOVE, PresetCategory.SOCIAL.folder_name),
        ]
        return ClassificationRule(
            rule_id=f"preset-{PresetCategory.SOCIAL.value}",
            name="社交网络",
            conditions=conditions,
            actions=actions,
            match_all=False,
            priority=10,
            preset_category=PresetCategory.SOCIAL,
            description="自动识别来自社交网络平台的通知邮件",
        )

    def _build_promotion_rule(self) -> ClassificationRule:
        """构建促销广告规则"""
        keyword_pattern = '|'.join(self.PROMOTION_KEYWORDS)
        conditions = [
            RuleCondition(
                condition_type=RuleConditionType.SUBJECT,
                operator=ConditionOperator.MATCHES,
                value=keyword_pattern,
                case_sensitive=False,
            )
        ]
        actions = [
            RuleAction(RuleActionType.MOVE, PresetCategory.PROMOTION.folder_name),
        ]
        return ClassificationRule(
            rule_id=f"preset-{PresetCategory.PROMOTION.value}",
            name="促销广告",
            conditions=conditions,
            actions=actions,
            match_all=False,
            priority=5,  # 优先级较低，避免误分类
            preset_category=PresetCategory.PROMOTION,
            description="自动识别促销、优惠和广告邮件",
        )

    def _build_finance_rule(self) -> ClassificationRule:
        """构建财务账单规则"""
        pattern = '|'.join(self.FINANCE_PATTERNS)
        conditions = [
            RuleCondition(
                condition_type=RuleConditionType.SENDER,
                operator=ConditionOperator.MATCHES,
                value=pattern,
                case_sensitive=False,
            ),
            RuleCondition(
                condition_type=RuleConditionType.SUBJECT,
                operator=ConditionOperator.MATCHES,
                value=pattern,
                case_sensitive=False,
            ),
        ]
        actions = [
            RuleAction(RuleActionType.MOVE, PresetCategory.FINANCE.folder_name),
            RuleAction(RuleActionType.MARK_IMPORTANT),
        ]
        return ClassificationRule(
            rule_id=f"preset-{PresetCategory.FINANCE.value}",
            name="财务账单",
            conditions=conditions,
            actions=actions,
            match_all=False,  # 发件人或主题匹配即可
            priority=15,  # 高优先级
            preset_category=PresetCategory.FINANCE,
            description="自动识别银行账单、支付通知等财务相关邮件",
        )

    def _build_travel_rule(self) -> ClassificationRule:
        """构建旅行出行规则"""
        pattern = '|'.join(self.TRAVEL_PATTERNS)
        conditions = [
            RuleCondition(
                condition_type=RuleConditionType.SENDER,
                operator=ConditionOperator.MATCHES,
                value=pattern,
                case_sensitive=False,
            ),
            RuleCondition(
                condition_type=RuleConditionType.SUBJECT,
                operator=ConditionOperator.MATCHES,
                value=pattern,
                case_sensitive=False,
            ),
        ]
        actions = [
            RuleAction(RuleActionType.MOVE, PresetCategory.TRAVEL.folder_name),
            RuleAction(RuleActionType.MARK_IMPORTANT),
        ]
        return ClassificationRule(
            rule_id=f"preset-{PresetCategory.TRAVEL.value}",
            name="旅行出行",
            conditions=conditions,
            actions=actions,
            match_all=False,
            priority=15,
            preset_category=PresetCategory.TRAVEL,
            description="自动识别机票、酒店预订和行程相关邮件",
        )

    def _build_shopping_rule(self) -> ClassificationRule:
        """构建购物订单规则"""
        pattern = '|'.join(self.SHOPPING_PATTERNS)
        conditions = [
            RuleCondition(
                condition_type=RuleConditionType.SENDER,
                operator=ConditionOperator.MATCHES,
                value=pattern,
                case_sensitive=False,
            ),
            RuleCondition(
                condition_type=RuleConditionType.SUBJECT,
                operator=ConditionOperator.MATCHES,
                value=pattern,
                case_sensitive=False,
            ),
        ]
        actions = [
            RuleAction(RuleActionType.MOVE, PresetCategory.SHOPPING.folder_name),
        ]
        return ClassificationRule(
            rule_id=f"preset-{PresetCategory.SHOPPING.value}",
            name="购物订单",
            conditions=conditions,
            actions=actions,
            match_all=False,
            priority=10,
            preset_category=PresetCategory.SHOPPING,
            description="自动识别购物订单、物流和配送通知邮件",
        )

    def _build_work_rule(self) -> Optional[ClassificationRule]:
        """构建工作邮件规则"""
        if not self._work_domains:
            return None

        domain_pattern = '|'.join(d.replace('.', r'\.') for d in self._work_domains)
        conditions = [
            RuleCondition(
                condition_type=RuleConditionType.DOMAIN,
                operator=ConditionOperator.MATCHES,
                value=domain_pattern,
                case_sensitive=False,
            )
        ]
        actions = [
            RuleAction(RuleActionType.MOVE, PresetCategory.WORK.folder_name),
            RuleAction(RuleActionType.MARK_IMPORTANT),
        ]
        return ClassificationRule(
            rule_id=f"preset-{PresetCategory.WORK.value}",
            name="工作相关",
            conditions=conditions,
            actions=actions,
            match_all=True,
            priority=20,  # 最高优先级
            preset_category=PresetCategory.WORK,
            description="自动识别来自工作域名的邮件",
        )

    def set_work_domains(self, domains: List[str]) -> None:
        """设置工作相关域名

        Args:
            domains: 工作域名列表，如 ['company.com', 'corp.company.com']
        """
        self._work_domains = [d.lower() for d in domains]
        work_rule = self._build_work_rule()
        if work_rule:
            self._preset_rules[PresetCategory.WORK] = work_rule
            self.logger.info(f"已配置工作域名: {', '.join(self._work_domains)}")
        else:
            # 移除工作规则
            self._preset_rules.pop(PresetCategory.WORK, None)

    def get_work_domains(self) -> List[str]:
        """获取已配置的工作域名"""
        return self._work_domains.copy()

    def get_preset_rules(self) -> List[ClassificationRule]:
        """获取所有预设规则

        Returns:
            预设规则列表
        """
        return list(self._preset_rules.values())

    def get_category_rule(self, category: PresetCategory) -> Optional[ClassificationRule]:
        """获取指定分类的规则

        Args:
            category: 预设分类

        Returns:
            对应的规则，不存在则返回 None
        """
        return self._preset_rules.get(category)

    def classify_email(self, email: Email) -> Optional[PresetCategory]:
        """使用预设规则分类邮件

        按优先级顺序评估，返回第一个匹配的分类。

        Args:
            email: 要分类的邮件

        Returns:
            匹配的预设分类，无匹配返回 None
        """
        # 按优先级排序（降序）
        sorted_rules = sorted(
            self._preset_rules.values(),
            key=lambda r: r.priority,
            reverse=True
        )

        for rule in sorted_rules:
            if self._rule_engine.evaluate(email, rule):
                self.logger.debug(f"邮件 {email.email_id} 匹配预设分类: {rule.preset_category.display_name}")
                return rule.preset_category

        return None

    def get_matching_categories(self, email: Email) -> List[PresetCategory]:
        """获取邮件匹配的所有预设分类

        Args:
            email: 要分类的邮件

        Returns:
            匹配的所有预设分类列表
        """
        matches = []
        for rule in self._preset_rules.values():
            if self._rule_engine.evaluate(email, rule):
                if rule.preset_category:
                    matches.append(rule.preset_category)
        return matches

    def is_category_enabled(self, category: PresetCategory) -> bool:
        """检查分类是否已启用

        Args:
            category: 预设分类

        Returns:
            是否启用
        """
        rule = self._preset_rules.get(category)
        return rule is not None and rule.enabled

    def enable_category(self, category: PresetCategory) -> bool:
        """启用分类

        Args:
            category: 预设分类

        Returns:
            操作是否成功
        """
        rule = self._preset_rules.get(category)
        if rule:
            rule.enabled = True
            return True
        return False

    def disable_category(self, category: PresetCategory) -> bool:
        """禁用分类

        Args:
            category: 预设分类

        Returns:
            操作是否成功
        """
        rule = self._preset_rules.get(category)
        if rule:
            rule.enabled = False
            return True
        return False
