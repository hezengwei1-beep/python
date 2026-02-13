"""规则仓储实现

持久化自定义分类规则到 JSON 文件。
"""

import json
from pathlib import Path
from typing import Optional, List, Dict, TYPE_CHECKING
from datetime import datetime

from ...domain.classification import ClassificationRule
from ...utils.logger import Logger

if TYPE_CHECKING:
    from ...interfaces.protocols import IConfig, ILogger


class RuleRepository:
    """规则仓储

    负责分类规则的持久化存储，使用 JSON 文件存储。

    Example:
        repo = RuleRepository(config, logger)
        repo.save(rule)
        rules = repo.get_all()
    """

    RULES_FILENAME = "classification_rules.json"

    def __init__(self, config: 'IConfig', logger: Optional['ILogger'] = None):
        """初始化规则仓储

        Args:
            config: 配置对象
            logger: 可选的日志记录器
        """
        self._config = config
        self._logger = logger or Logger()
        self._rules: Dict[str, ClassificationRule] = {}

        # 规则文件路径
        self._rules_file = Path(config.data_directory) / self.RULES_FILENAME

        self._load()

    def _load(self) -> None:
        """从文件加载规则"""
        if not self._rules_file.exists():
            self._logger.debug(f"规则文件不存在，将创建新文件: {self._rules_file}")
            return

        try:
            with open(self._rules_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            for rule_data in data.get('rules', []):
                try:
                    rule = ClassificationRule.from_dict(rule_data)
                    self._rules[rule.rule_id] = rule
                except Exception as e:
                    self._logger.warning(f"加载规则失败: {e}")

            self._logger.info(f"已加载 {len(self._rules)} 条分类规则")

        except json.JSONDecodeError as e:
            self._logger.error(f"规则文件格式错误: {e}")
        except Exception as e:
            self._logger.error(f"加载规则文件失败: {e}")

    def _persist(self) -> None:
        """持久化规则到文件"""
        try:
            # 确保目录存在
            self._rules_file.parent.mkdir(parents=True, exist_ok=True)

            data = {
                'version': '1.0',
                'updated_at': datetime.now().isoformat(),
                'rules': [rule.to_dict() for rule in self._rules.values()]
            }

            with open(self._rules_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            self._logger.debug(f"已保存 {len(self._rules)} 条规则")

        except Exception as e:
            self._logger.error(f"保存规则文件失败: {e}")

    def save(self, rule: ClassificationRule) -> None:
        """保存规则（新增或更新）

        Args:
            rule: 要保存的规则
        """
        is_new = rule.rule_id not in self._rules
        self._rules[rule.rule_id] = rule
        self._persist()

        if is_new:
            self._logger.info(f"新增规则: {rule.name}")
        else:
            self._logger.info(f"更新规则: {rule.name}")

    def get(self, rule_id: str) -> Optional[ClassificationRule]:
        """获取规则

        Args:
            rule_id: 规则 ID

        Returns:
            规则对象，不存在返回 None
        """
        return self._rules.get(rule_id)

    def get_all(self) -> List[ClassificationRule]:
        """获取所有规则

        Returns:
            规则列表，按优先级降序排列
        """
        return sorted(
            self._rules.values(),
            key=lambda r: r.priority,
            reverse=True
        )

    def get_enabled(self) -> List[ClassificationRule]:
        """获取所有已启用的规则

        Returns:
            已启用的规则列表
        """
        return [r for r in self.get_all() if r.enabled]

    def delete(self, rule_id: str) -> bool:
        """删除规则

        Args:
            rule_id: 规则 ID

        Returns:
            是否成功删除
        """
        if rule_id in self._rules:
            rule = self._rules.pop(rule_id)
            self._persist()
            self._logger.info(f"删除规则: {rule.name}")
            return True
        return False

    def exists(self, rule_id: str) -> bool:
        """检查规则是否存在

        Args:
            rule_id: 规则 ID

        Returns:
            是否存在
        """
        return rule_id in self._rules

    def count(self) -> int:
        """获取规则数量

        Returns:
            规则数量
        """
        return len(self._rules)

    def clear(self) -> None:
        """清空所有规则"""
        self._rules.clear()
        self._persist()
        self._logger.info("已清空所有规则")

    def enable(self, rule_id: str) -> bool:
        """启用规则

        Args:
            rule_id: 规则 ID

        Returns:
            是否成功
        """
        rule = self._rules.get(rule_id)
        if rule:
            rule.enabled = True
            self._persist()
            return True
        return False

    def disable(self, rule_id: str) -> bool:
        """禁用规则

        Args:
            rule_id: 规则 ID

        Returns:
            是否成功
        """
        rule = self._rules.get(rule_id)
        if rule:
            rule.enabled = False
            self._persist()
            return True
        return False

    def update_priority(self, rule_id: str, priority: int) -> bool:
        """更新规则优先级

        Args:
            rule_id: 规则 ID
            priority: 新优先级

        Returns:
            是否成功
        """
        rule = self._rules.get(rule_id)
        if rule:
            rule.priority = priority
            self._persist()
            return True
        return False

    def find_by_name(self, name: str) -> Optional[ClassificationRule]:
        """按名称查找规则

        Args:
            name: 规则名称

        Returns:
            规则对象
        """
        for rule in self._rules.values():
            if rule.name == name:
                return rule
        return None
