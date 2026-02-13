"""自动整理服务

协调规则引擎、预设分类和规则仓储，提供邮件自动分类功能。
支持三种执行模式：实时分类、手动触发、定时执行。
"""

from typing import Optional, List, TYPE_CHECKING
from datetime import datetime

from ..models.email import Email
from ..domain.classification import (
    ClassificationRule,
    ClassificationResult,
    RuleAction,
    RuleActionType,
)
from ..domain.enums import FolderType
from .rule_engine import RuleEngine
from .preset_categories import PresetCategoryManager
from .rule_parser import RuleDSLParser, RuleDSLError
from .repositories.rule_repository import RuleRepository
from ..utils.logger import Logger

if TYPE_CHECKING:
    from ..interfaces.protocols import ILogger, IConfig, IEmailCache


class AutoOrganizer:
    """自动整理服务

    提供邮件自动分类和整理功能：
    - 预设分类：使用内置规则识别常见邮件类型
    - 自定义规则：用户定义的分类规则
    - 执行模式：实时、手动、定时

    Example:
        organizer = AutoOrganizer(cache, config, logger)

        # 启用实时分类
        organizer.enable_realtime()

        # 分类单封邮件
        result = organizer.classify_single(email)

        # 分类整个文件夹
        results = organizer.classify_folder("inbox")

        # 添加自定义规则
        organizer.add_rule_from_dsl("from:boss@* -> move:priority, important")
    """

    def __init__(
        self,
        cache: 'IEmailCache',
        config: 'IConfig',
        logger: Optional['ILogger'] = None,
    ):
        """初始化自动整理服务

        Args:
            cache: 邮件缓存
            config: 配置对象
            logger: 可选的日志记录器
        """
        self._cache = cache
        self._config = config
        self.logger = logger or Logger()

        # 初始化组件
        self._rule_engine = RuleEngine(logger)
        self._preset_manager = PresetCategoryManager(logger)
        self._rule_repository = RuleRepository(config, logger)
        self._dsl_parser = RuleDSLParser(logger)

        # 实时分类状态
        self._realtime_enabled = False

    # ==================== 执行模式 ====================

    def classify_single(
        self,
        email: Email,
        apply_actions: bool = True
    ) -> ClassificationResult:
        """分类单封邮件

        按优先级顺序评估规则：自定义规则 > 预设规则

        Args:
            email: 要分类的邮件
            apply_actions: 是否应用动作

        Returns:
            分类结果
        """
        matched_rules: List[str] = []
        actions_to_apply: List[RuleAction] = []

        # 1. 评估自定义规则（按优先级排序）
        for rule in self._rule_repository.get_enabled():
            if self._rule_engine.evaluate(email, rule):
                matched_rules.append(rule.rule_id)
                actions_to_apply.extend(rule.actions)
                self.logger.debug(f"邮件 {email.email_id} 匹配规则: {rule.name}")
                break  # 只应用第一个匹配的规则

        # 2. 如果没有匹配自定义规则，尝试预设分类
        if not matched_rules:
            for rule in self._preset_manager.get_preset_rules():
                if rule.enabled and self._rule_engine.evaluate(email, rule):
                    matched_rules.append(rule.rule_id)
                    actions_to_apply.extend(rule.actions)
                    self.logger.debug(
                        f"邮件 {email.email_id} 匹配预设分类: {rule.preset_category.display_name}"
                    )
                    break

        # 3. 应用动作
        success = True
        error_message = None

        if apply_actions and actions_to_apply:
            try:
                self._apply_actions(email, actions_to_apply)
            except Exception as e:
                success = False
                error_message = str(e)
                self.logger.error(f"应用动作失败: {e}")

        return ClassificationResult(
            email_id=email.email_id,
            matched_rules=matched_rules,
            actions_applied=actions_to_apply if apply_actions else [],
            success=success,
            error_message=error_message,
        )

    def classify_folder(
        self,
        folder: str,
        apply_actions: bool = True
    ) -> List[ClassificationResult]:
        """分类整个文件夹中的邮件

        Args:
            folder: 文件夹名称
            apply_actions: 是否应用动作

        Returns:
            分类结果列表
        """
        results = []
        emails = self._cache.get_by_folder(folder)

        self.logger.info(f"开始分类文件夹 '{folder}' 中的 {len(emails)} 封邮件")

        for email in emails:
            result = self.classify_single(email, apply_actions)
            results.append(result)

        matched_count = sum(1 for r in results if r.has_matches)
        self.logger.info(f"分类完成: {matched_count}/{len(results)} 封邮件匹配规则")

        return results

    def classify_all(self, apply_actions: bool = True) -> List[ClassificationResult]:
        """分类所有邮件

        Args:
            apply_actions: 是否应用动作

        Returns:
            分类结果列表
        """
        results = []
        emails = self._cache.get_all()

        self.logger.info(f"开始分类所有 {len(emails)} 封邮件")

        for email in emails:
            result = self.classify_single(email, apply_actions)
            results.append(result)

        matched_count = sum(1 for r in results if r.has_matches)
        self.logger.info(f"分类完成: {matched_count}/{len(results)} 封邮件匹配规则")

        return results

    def classify_unread(self, apply_actions: bool = True) -> List[ClassificationResult]:
        """仅分类未读邮件

        Args:
            apply_actions: 是否应用动作

        Returns:
            分类结果列表
        """
        results = []
        emails = self._cache.get_unread()

        self.logger.info(f"开始分类 {len(emails)} 封未读邮件")

        for email in emails:
            result = self.classify_single(email, apply_actions)
            results.append(result)

        matched_count = sum(1 for r in results if r.has_matches)
        self.logger.info(f"分类完成: {matched_count}/{len(results)} 封邮件匹配规则")

        return results

    # ==================== 实时模式控制 ====================

    def enable_realtime(self) -> None:
        """启用实时分类"""
        self._realtime_enabled = True
        self.logger.info("已启用实时分类")

    def disable_realtime(self) -> None:
        """禁用实时分类"""
        self._realtime_enabled = False
        self.logger.info("已禁用实时分类")

    def is_realtime_enabled(self) -> bool:
        """检查实时分类是否已启用"""
        return self._realtime_enabled

    def on_email_received(self, email: Email) -> Optional[ClassificationResult]:
        """邮件接收回调（实时分类入口）

        当新邮件到达时调用此方法进行实时分类。

        Args:
            email: 新接收的邮件

        Returns:
            分类结果，如果实时分类未启用则返回 None
        """
        if not self._realtime_enabled:
            return None

        self.logger.debug(f"实时分类邮件: {email.email_id}")
        return self.classify_single(email, apply_actions=True)

    # ==================== 规则管理 ====================

    def add_rule(self, rule: ClassificationRule) -> None:
        """添加自定义规则

        Args:
            rule: 分类规则
        """
        self._rule_repository.save(rule)

    def add_rule_from_dsl(self, dsl: str) -> ClassificationRule:
        """从 DSL 字符串添加规则

        Args:
            dsl: DSL 规则字符串

        Returns:
            创建的规则

        Raises:
            RuleDSLError: DSL 解析失败
        """
        rule = self._dsl_parser.parse(dsl)
        self._rule_repository.save(rule)
        self.logger.info(f"从 DSL 添加规则: {rule.name}")
        return rule

    def remove_rule(self, rule_id: str) -> bool:
        """删除规则

        Args:
            rule_id: 规则 ID

        Returns:
            是否成功删除
        """
        return self._rule_repository.delete(rule_id)

    def get_rules(self) -> List[ClassificationRule]:
        """获取所有规则（预设 + 自定义）

        Returns:
            规则列表，按优先级降序排列
        """
        rules = []

        # 添加自定义规则
        rules.extend(self._rule_repository.get_all())

        # 添加预设规则
        rules.extend(self._preset_manager.get_preset_rules())

        # 按优先级排序
        return sorted(rules, key=lambda r: r.priority, reverse=True)

    def get_custom_rules(self) -> List[ClassificationRule]:
        """获取所有自定义规则

        Returns:
            自定义规则列表
        """
        return self._rule_repository.get_all()

    def get_preset_rules(self) -> List[ClassificationRule]:
        """获取所有预设规则

        Returns:
            预设规则列表
        """
        return self._preset_manager.get_preset_rules()

    def enable_rule(self, rule_id: str) -> bool:
        """启用规则

        Args:
            rule_id: 规则 ID

        Returns:
            是否成功
        """
        return self._rule_repository.enable(rule_id)

    def disable_rule(self, rule_id: str) -> bool:
        """禁用规则

        Args:
            rule_id: 规则 ID

        Returns:
            是否成功
        """
        return self._rule_repository.disable(rule_id)

    # ==================== 预设分类管理 ====================

    def set_work_domains(self, domains: List[str]) -> None:
        """设置工作相关域名

        Args:
            domains: 工作域名列表
        """
        self._preset_manager.set_work_domains(domains)

    def get_work_domains(self) -> List[str]:
        """获取已配置的工作域名"""
        return self._preset_manager.get_work_domains()

    # ==================== 动作执行 ====================

    def _apply_actions(self, email: Email, actions: List[RuleAction]) -> None:
        """应用规则动作到邮件

        Args:
            email: 邮件对象
            actions: 动作列表
        """
        for action in actions:
            self._apply_single_action(email, action)

        # 更新邮件缓存
        self._cache.update(email)

    def _apply_single_action(self, email: Email, action: RuleAction) -> None:
        """应用单个动作

        Args:
            email: 邮件对象
            action: 动作
        """
        action_type = action.action_type

        if action_type == RuleActionType.MOVE:
            if action.value:
                email.folder_name = action.value
                email.updated_at = datetime.now()
                self.logger.debug(f"移动邮件到: {action.value}")

        elif action_type == RuleActionType.TAG:
            if action.value:
                if not hasattr(email, 'tags') or email.tags is None:
                    email.tags = []
                if action.value not in email.tags:
                    email.tags.append(action.value)
                self.logger.debug(f"添加标签: {action.value}")

        elif action_type == RuleActionType.STAR:
            email.is_starred = True
            email.updated_at = datetime.now()
            self.logger.debug("添加星标")

        elif action_type == RuleActionType.MARK_IMPORTANT:
            email.is_important = True
            email.updated_at = datetime.now()
            self.logger.debug("标记重要")

        elif action_type == RuleActionType.MARK_READ:
            email.is_read = True
            email.updated_at = datetime.now()
            self.logger.debug("标记已读")

        elif action_type == RuleActionType.DELETE:
            email.folder_name = FolderType.TRASH.value
            email.updated_at = datetime.now()
            self.logger.debug("移动到废纸篓")

    # ==================== 统计信息 ====================

    def get_stats(self) -> dict:
        """获取分类统计信息

        Returns:
            统计信息字典
        """
        return {
            'custom_rules_count': self._rule_repository.count(),
            'preset_rules_count': len(self._preset_manager.get_preset_rules()),
            'realtime_enabled': self._realtime_enabled,
            'work_domains': self._preset_manager.get_work_domains(),
        }

    # ==================== DSL 辅助 ====================

    def validate_dsl(self, dsl: str) -> bool:
        """验证 DSL 语法

        Args:
            dsl: DSL 字符串

        Returns:
            是否有效
        """
        return self._dsl_parser.validate(dsl)

    def parse_dsl(self, dsl: str) -> ClassificationRule:
        """解析 DSL（不保存）

        Args:
            dsl: DSL 字符串

        Returns:
            解析后的规则

        Raises:
            RuleDSLError: 解析失败
        """
        return self._dsl_parser.parse(dsl)

    def rule_to_dsl(self, rule: ClassificationRule) -> str:
        """将规则转换为 DSL

        Args:
            rule: 分类规则

        Returns:
            DSL 字符串
        """
        return self._dsl_parser.to_dsl(rule)
