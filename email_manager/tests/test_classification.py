"""邮件分类系统单元测试"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock, MagicMock

from src.models.email import Email
from src.domain.classification import (
    RuleConditionType,
    RuleActionType,
    ConditionOperator,
    PresetCategory,
    RuleCondition,
    RuleAction,
    ClassificationRule,
    ClassificationResult,
)
from src.core.rule_engine import RuleEngine
from src.core.preset_categories import PresetCategoryManager
from src.core.rule_parser import RuleDSLParser, RuleDSLError


def create_test_email(
    email_id: str = "test-001",
    subject: str = "测试邮件",
    sender_email: str = "sender@example.com",
    sender_name: str = "发件人",
    folder_name: str = "inbox",
    is_read: bool = False,
    is_starred: bool = False,
    is_important: bool = False,
    has_attachments: bool = False,
    body_text: str = "",
    preview: str = "",
    received_date: datetime = None
) -> Email:
    """创建测试邮件"""
    email = Email()
    email.email_id = email_id
    email.subject = subject
    email.sender_email = sender_email
    email.sender_name = sender_name
    email.folder_name = folder_name
    email.is_read = is_read
    email.is_starred = is_starred
    email.is_important = is_important
    email.has_attachments = has_attachments
    email.body_text = body_text
    email.preview = preview or subject[:50]
    email.received_date = received_date or datetime.now()
    email.recipients = []
    return email


class MockLogger:
    """Mock 日志记录器"""
    def __init__(self):
        self.messages = []

    def debug(self, message: str) -> None:
        self.messages.append(('debug', message))

    def info(self, message: str) -> None:
        self.messages.append(('info', message))

    def warning(self, message: str) -> None:
        self.messages.append(('warning', message))

    def error(self, message: str) -> None:
        self.messages.append(('error', message))


# ==================== 领域模型测试 ====================

class TestClassificationModels:
    """分类领域模型测试"""

    def test_rule_condition_creation(self):
        """测试创建规则条件"""
        condition = RuleCondition(
            condition_type=RuleConditionType.SENDER,
            operator=ConditionOperator.CONTAINS,
            value="example.com"
        )

        assert condition.condition_type == RuleConditionType.SENDER
        assert condition.operator == ConditionOperator.CONTAINS
        assert condition.value == "example.com"
        assert condition.case_sensitive is False

    def test_rule_condition_to_dict(self):
        """测试条件序列化"""
        condition = RuleCondition(
            condition_type=RuleConditionType.SUBJECT,
            operator=ConditionOperator.CONTAINS,
            value="测试"
        )

        data = condition.to_dict()

        assert data['condition_type'] == 'subject'
        assert data['operator'] == 'contains'
        assert data['value'] == '测试'

    def test_rule_condition_from_dict(self):
        """测试条件反序列化"""
        data = {
            'condition_type': 'sender',
            'operator': 'eq',
            'value': 'test@example.com',
            'case_sensitive': True,
        }

        condition = RuleCondition.from_dict(data)

        assert condition.condition_type == RuleConditionType.SENDER
        assert condition.operator == ConditionOperator.EQUALS
        assert condition.case_sensitive is True

    def test_rule_action_creation(self):
        """测试创建规则动作"""
        action = RuleAction(
            action_type=RuleActionType.MOVE,
            value="work"
        )

        assert action.action_type == RuleActionType.MOVE
        assert action.value == "work"

    def test_classification_rule_creation(self):
        """测试创建分类规则"""
        conditions = [
            RuleCondition(RuleConditionType.SENDER, ConditionOperator.CONTAINS, "newsletter")
        ]
        actions = [
            RuleAction(RuleActionType.MOVE, "newsletters")
        ]

        rule = ClassificationRule(
            rule_id="test-rule",
            name="新闻订阅规则",
            conditions=conditions,
            actions=actions,
            priority=10
        )

        assert rule.rule_id == "test-rule"
        assert rule.name == "新闻订阅规则"
        assert len(rule.conditions) == 1
        assert len(rule.actions) == 1
        assert rule.priority == 10
        assert rule.enabled is True

    def test_classification_rule_serialization(self):
        """测试规则序列化和反序列化"""
        rule = ClassificationRule(
            rule_id="test-rule",
            name="测试规则",
            conditions=[
                RuleCondition(RuleConditionType.SENDER, ConditionOperator.CONTAINS, "test")
            ],
            actions=[
                RuleAction(RuleActionType.STAR)
            ],
            priority=5,
            preset_category=PresetCategory.NEWSLETTER
        )

        data = rule.to_dict()
        restored = ClassificationRule.from_dict(data)

        assert restored.rule_id == rule.rule_id
        assert restored.name == rule.name
        assert restored.priority == rule.priority
        assert restored.preset_category == PresetCategory.NEWSLETTER
        assert len(restored.conditions) == 1
        assert len(restored.actions) == 1

    def test_preset_category_display_name(self):
        """测试预设分类显示名称"""
        assert PresetCategory.NEWSLETTER.display_name == '新闻订阅'
        assert PresetCategory.SOCIAL.display_name == '社交网络'
        assert PresetCategory.PROMOTION.display_name == '促销广告'

    def test_classification_result_has_matches(self):
        """测试分类结果的 has_matches 属性"""
        result_with_matches = ClassificationResult(
            email_id="e1",
            matched_rules=["rule-1"],
            actions_applied=[],
            success=True
        )
        assert result_with_matches.has_matches is True

        result_without_matches = ClassificationResult(
            email_id="e2",
            matched_rules=[],
            actions_applied=[],
            success=True
        )
        assert result_without_matches.has_matches is False


# ==================== 规则引擎测试 ====================

class TestRuleEngine:
    """规则引擎测试"""

    def setup_method(self):
        """每个测试前设置"""
        self.logger = MockLogger()
        self.engine = RuleEngine(self.logger)

    def test_evaluate_sender_contains(self):
        """测试发件人包含匹配"""
        email = create_test_email(sender_email="newsletter@example.com")

        rule = ClassificationRule(
            rule_id="r1",
            name="测试规则",
            conditions=[
                RuleCondition(RuleConditionType.SENDER, ConditionOperator.CONTAINS, "newsletter")
            ],
            actions=[]
        )

        assert self.engine.evaluate(email, rule) is True

    def test_evaluate_sender_not_contains(self):
        """测试发件人不包含"""
        email = create_test_email(sender_email="admin@example.com")

        rule = ClassificationRule(
            rule_id="r1",
            name="测试规则",
            conditions=[
                RuleCondition(RuleConditionType.SENDER, ConditionOperator.CONTAINS, "newsletter")
            ],
            actions=[]
        )

        assert self.engine.evaluate(email, rule) is False

    def test_evaluate_subject_matches(self):
        """测试主题匹配"""
        email = create_test_email(subject="促销活动：限时优惠")

        rule = ClassificationRule(
            rule_id="r1",
            name="促销规则",
            conditions=[
                RuleCondition(RuleConditionType.SUBJECT, ConditionOperator.CONTAINS, "促销")
            ],
            actions=[]
        )

        assert self.engine.evaluate(email, rule) is True

    def test_evaluate_domain_matches(self):
        """测试域名匹配"""
        email = create_test_email(sender_email="user@company.com")

        rule = ClassificationRule(
            rule_id="r1",
            name="公司规则",
            conditions=[
                RuleCondition(RuleConditionType.DOMAIN, ConditionOperator.EQUALS, "company.com")
            ],
            actions=[]
        )

        assert self.engine.evaluate(email, rule) is True

    def test_evaluate_has_attachment(self):
        """测试附件条件"""
        email_with_attachment = create_test_email(has_attachments=True)
        email_without_attachment = create_test_email(has_attachments=False)

        rule = ClassificationRule(
            rule_id="r1",
            name="附件规则",
            conditions=[
                RuleCondition(RuleConditionType.HAS_ATTACHMENT, ConditionOperator.EQUALS, True)
            ],
            actions=[]
        )

        assert self.engine.evaluate(email_with_attachment, rule) is True
        assert self.engine.evaluate(email_without_attachment, rule) is False

    def test_evaluate_is_reply(self):
        """测试回复邮件识别"""
        reply_email = create_test_email(subject="Re: 关于项目进度")
        original_email = create_test_email(subject="关于项目进度")

        rule = ClassificationRule(
            rule_id="r1",
            name="回复规则",
            conditions=[
                RuleCondition(RuleConditionType.IS_REPLY, ConditionOperator.EQUALS, True)
            ],
            actions=[]
        )

        assert self.engine.evaluate(reply_email, rule) is True
        assert self.engine.evaluate(original_email, rule) is False

    def test_evaluate_match_all_conditions(self):
        """测试 AND 逻辑（所有条件都满足）"""
        email = create_test_email(
            sender_email="newsletter@company.com",
            subject="Weekly Newsletter"
        )

        rule = ClassificationRule(
            rule_id="r1",
            name="复合规则",
            conditions=[
                RuleCondition(RuleConditionType.SENDER, ConditionOperator.CONTAINS, "newsletter"),
                RuleCondition(RuleConditionType.SUBJECT, ConditionOperator.CONTAINS, "Weekly"),
            ],
            actions=[],
            match_all=True
        )

        assert self.engine.evaluate(email, rule) is True

        # 只满足一个条件
        email2 = create_test_email(sender_email="newsletter@company.com", subject="Daily Update")
        assert self.engine.evaluate(email2, rule) is False

    def test_evaluate_match_any_condition(self):
        """测试 OR 逻辑（任一条件满足）"""
        email = create_test_email(subject="促销活动")

        rule = ClassificationRule(
            rule_id="r1",
            name="OR规则",
            conditions=[
                RuleCondition(RuleConditionType.SENDER, ConditionOperator.CONTAINS, "newsletter"),
                RuleCondition(RuleConditionType.SUBJECT, ConditionOperator.CONTAINS, "促销"),
            ],
            actions=[],
            match_all=False
        )

        assert self.engine.evaluate(email, rule) is True

    def test_evaluate_disabled_rule(self):
        """测试禁用的规则"""
        email = create_test_email(sender_email="newsletter@example.com")

        rule = ClassificationRule(
            rule_id="r1",
            name="禁用规则",
            conditions=[
                RuleCondition(RuleConditionType.SENDER, ConditionOperator.CONTAINS, "newsletter")
            ],
            actions=[],
            enabled=False
        )

        assert self.engine.evaluate(email, rule) is False

    def test_evaluate_wildcard_pattern(self):
        """测试通配符模式"""
        email = create_test_email(sender_email="newsletter@company.com")

        rule = ClassificationRule(
            rule_id="r1",
            name="通配符规则",
            conditions=[
                RuleCondition(RuleConditionType.SENDER, ConditionOperator.MATCHES, "newsletter@*")
            ],
            actions=[]
        )

        assert self.engine.evaluate(email, rule) is True

    def test_evaluate_case_insensitive(self):
        """测试大小写不敏感匹配"""
        email = create_test_email(sender_email="Newsletter@Example.COM")

        rule = ClassificationRule(
            rule_id="r1",
            name="大小写测试",
            conditions=[
                RuleCondition(
                    RuleConditionType.SENDER,
                    ConditionOperator.CONTAINS,
                    "newsletter",
                    case_sensitive=False
                )
            ],
            actions=[]
        )

        assert self.engine.evaluate(email, rule) is True


# ==================== 预设分类测试 ====================

class TestPresetCategoryManager:
    """预设分类管理器测试"""

    def setup_method(self):
        """每个测试前设置"""
        self.logger = MockLogger()
        self.manager = PresetCategoryManager(self.logger)

    def test_get_preset_rules(self):
        """测试获取预设规则"""
        rules = self.manager.get_preset_rules()

        # 应有 6 个预设规则（不含 WORK，因为未配置域名）
        assert len(rules) >= 6
        assert all(isinstance(r, ClassificationRule) for r in rules)

    def test_classify_newsletter(self):
        """测试识别新闻订阅"""
        email = create_test_email(sender_email="newsletter@medium.com")

        category = self.manager.classify_email(email)

        assert category == PresetCategory.NEWSLETTER

    def test_classify_social(self):
        """测试识别社交网络"""
        email = create_test_email(sender_email="notification@facebook.com")

        category = self.manager.classify_email(email)

        assert category == PresetCategory.SOCIAL

    def test_classify_promotion(self):
        """测试识别促销广告"""
        email = create_test_email(subject="限时优惠！全场5折起")

        category = self.manager.classify_email(email)

        assert category == PresetCategory.PROMOTION

    def test_classify_finance(self):
        """测试识别财务邮件"""
        email = create_test_email(sender_email="service@bank.com", subject="您的账单")

        category = self.manager.classify_email(email)

        assert category == PresetCategory.FINANCE

    def test_classify_travel(self):
        """测试识别旅行邮件"""
        email = create_test_email(sender_email="noreply@12306.cn", subject="您的火车票订单")

        category = self.manager.classify_email(email)

        assert category == PresetCategory.TRAVEL

    def test_classify_shopping(self):
        """测试识别购物邮件"""
        email = create_test_email(sender_email="order@taobao.com", subject="您的订单已发货")

        category = self.manager.classify_email(email)

        assert category == PresetCategory.SHOPPING

    def test_classify_unmatched(self):
        """测试无法分类的邮件"""
        email = create_test_email(
            sender_email="friend@personal.com",
            subject="周末聚会"
        )

        category = self.manager.classify_email(email)

        assert category is None

    def test_set_work_domains(self):
        """测试设置工作域名"""
        self.manager.set_work_domains(['mycompany.com', 'corp.mycompany.com'])

        email = create_test_email(sender_email="colleague@mycompany.com")
        category = self.manager.classify_email(email)

        assert category == PresetCategory.WORK

    def test_get_work_domains(self):
        """测试获取工作域名"""
        domains = ['company.com', 'mail.company.com']
        self.manager.set_work_domains(domains)

        assert self.manager.get_work_domains() == domains

    def test_enable_disable_category(self):
        """测试启用/禁用分类"""
        # 禁用新闻订阅
        self.manager.disable_category(PresetCategory.NEWSLETTER)
        assert self.manager.is_category_enabled(PresetCategory.NEWSLETTER) is False

        # 重新启用
        self.manager.enable_category(PresetCategory.NEWSLETTER)
        assert self.manager.is_category_enabled(PresetCategory.NEWSLETTER) is True


# ==================== DSL 解析器测试 ====================

class TestRuleDSLParser:
    """规则 DSL 解析器测试"""

    def setup_method(self):
        """每个测试前设置"""
        self.logger = MockLogger()
        self.parser = RuleDSLParser(self.logger)

    def test_parse_simple_rule(self):
        """测试解析简单规则"""
        dsl = "from:newsletter@* -> move:newsletters"

        rule = self.parser.parse(dsl)

        assert rule.rule_id.startswith("dsl-")
        assert len(rule.conditions) == 1
        assert rule.conditions[0].condition_type == RuleConditionType.SENDER
        assert rule.conditions[0].value == "newsletter@*"
        assert len(rule.actions) == 1
        assert rule.actions[0].action_type == RuleActionType.MOVE
        assert rule.actions[0].value == "newsletters"

    def test_parse_multiple_actions(self):
        """测试解析多动作规则"""
        dsl = "from:boss@* -> move:priority, star, important"

        rule = self.parser.parse(dsl)

        assert len(rule.actions) == 3
        action_types = [a.action_type for a in rule.actions]
        assert RuleActionType.MOVE in action_types
        assert RuleActionType.STAR in action_types
        assert RuleActionType.MARK_IMPORTANT in action_types

    def test_parse_subject_rule(self):
        """测试解析主题规则"""
        dsl = "subject:促销 -> move:promotions"

        rule = self.parser.parse(dsl)

        assert rule.conditions[0].condition_type == RuleConditionType.SUBJECT
        assert rule.conditions[0].value == "促销"

    def test_parse_domain_rule(self):
        """测试解析域名规则"""
        dsl = "domain:company.com -> tag:work"

        rule = self.parser.parse(dsl)

        assert rule.conditions[0].condition_type == RuleConditionType.DOMAIN
        assert rule.actions[0].action_type == RuleActionType.TAG
        assert rule.actions[0].value == "work"

    def test_parse_boolean_condition(self):
        """测试解析布尔条件"""
        dsl = "has_attachment:true -> star"

        rule = self.parser.parse(dsl)

        assert rule.conditions[0].condition_type == RuleConditionType.HAS_ATTACHMENT
        assert rule.conditions[0].value is True

    def test_parse_or_pattern(self):
        """测试解析 OR 模式"""
        dsl = "subject:促销|优惠|折扣 -> move:promotions"

        rule = self.parser.parse(dsl)

        assert rule.conditions[0].operator == ConditionOperator.MATCHES

    def test_parse_invalid_dsl_no_arrow(self):
        """测试解析无效 DSL（缺少箭头）"""
        dsl = "from:test@example.com move:folder"

        with pytest.raises(RuleDSLError):
            self.parser.parse(dsl)

    def test_parse_empty_dsl(self):
        """测试解析空 DSL"""
        with pytest.raises(RuleDSLError):
            self.parser.parse("")

    def test_parse_comment(self):
        """测试解析注释行"""
        with pytest.raises(RuleDSLError):
            self.parser.parse("# 这是注释")

    def test_to_dsl(self):
        """测试转换规则为 DSL"""
        rule = ClassificationRule(
            rule_id="r1",
            name="测试规则",
            conditions=[
                RuleCondition(RuleConditionType.SENDER, ConditionOperator.CONTAINS, "test")
            ],
            actions=[
                RuleAction(RuleActionType.MOVE, "folder"),
                RuleAction(RuleActionType.STAR)
            ]
        )

        dsl = self.parser.to_dsl(rule)

        assert "from:test" in dsl or "sender:test" in dsl
        assert "move:folder" in dsl
        assert "star" in dsl

    def test_validate_valid_dsl(self):
        """测试验证有效 DSL"""
        assert self.parser.validate("from:test@* -> move:inbox") is True

    def test_validate_invalid_dsl(self):
        """测试验证无效 DSL"""
        assert self.parser.validate("invalid dsl") is False

    def test_parse_with_custom_id(self):
        """测试使用自定义 ID 解析"""
        dsl = "from:test@* -> star"

        rule = self.parser.parse(dsl, rule_id="custom-001")

        assert rule.rule_id == "custom-001"


# ==================== 集成测试 ====================

class TestClassificationIntegration:
    """分类系统集成测试"""

    def setup_method(self):
        """每个测试前设置"""
        self.logger = MockLogger()
        self.engine = RuleEngine(self.logger)
        self.preset_manager = PresetCategoryManager(self.logger)
        self.parser = RuleDSLParser(self.logger)

    def test_dsl_rule_evaluation(self):
        """测试 DSL 规则评估"""
        dsl = "from:newsletter@medium.com -> move:newsletters, star"
        rule = self.parser.parse(dsl)

        email = create_test_email(sender_email="newsletter@medium.com")

        assert self.engine.evaluate(email, rule) is True

    def test_preset_vs_custom_priority(self):
        """测试预设和自定义规则的优先级"""
        # 创建一个高优先级的自定义规则
        custom_rule = ClassificationRule(
            rule_id="custom-1",
            name="自定义规则",
            conditions=[
                RuleCondition(RuleConditionType.SENDER, ConditionOperator.CONTAINS, "newsletter")
            ],
            actions=[
                RuleAction(RuleActionType.MOVE, "custom-folder")
            ],
            priority=100  # 高优先级
        )

        # 预设规则（newsletter 分类）
        preset_rule = self.preset_manager.get_category_rule(PresetCategory.NEWSLETTER)

        email = create_test_email(sender_email="newsletter@example.com")

        # 两个规则都应该匹配
        assert self.engine.evaluate(email, custom_rule) is True
        assert self.engine.evaluate(email, preset_rule) is True

        # 自定义规则优先级更高
        assert custom_rule.priority > preset_rule.priority

    def test_full_classification_workflow(self):
        """测试完整分类工作流"""
        # 1. 创建多种类型的邮件
        emails = [
            create_test_email(email_id="e1", sender_email="newsletter@medium.com"),  # Newsletter
            create_test_email(email_id="e2", sender_email="notification@facebook.com"),  # Social (不用 noreply，避免触发 newsletter)
            create_test_email(email_id="e3", subject="限时优惠"),                      # Promotion
            create_test_email(email_id="e4", sender_email="friend@personal.com"),    # Unmatched
        ]

        # 2. 分类每封邮件
        results = []
        for email in emails:
            category = self.preset_manager.classify_email(email)
            results.append((email.email_id, category))

        # 3. 验证结果
        assert results[0][1] == PresetCategory.NEWSLETTER
        assert results[1][1] == PresetCategory.SOCIAL
        assert results[2][1] == PresetCategory.PROMOTION
        assert results[3][1] is None
