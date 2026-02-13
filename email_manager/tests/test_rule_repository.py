"""规则仓储单元测试"""

import pytest
import tempfile
import json
from pathlib import Path
from datetime import datetime

from src.domain.classification import (
    RuleConditionType,
    ConditionOperator,
    RuleActionType,
    RuleCondition,
    RuleAction,
    ClassificationRule,
    PresetCategory,
)
from src.core.repositories.rule_repository import RuleRepository


class MockConfig:
    """Mock 配置"""
    def __init__(self, data_dir: Path):
        self._data_dir = data_dir

    @property
    def data_directory(self) -> Path:
        return self._data_dir

    @property
    def cache_directory(self) -> Path:
        return self._data_dir / "cache"

    @property
    def export_directory(self) -> Path:
        return self._data_dir / "export"

    def get(self, key: str, default=None):
        return default

    def ensure_directories(self) -> None:
        self._data_dir.mkdir(parents=True, exist_ok=True)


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


def create_test_rule(
    rule_id: str = "test-rule",
    name: str = "测试规则",
    priority: int = 0,
    enabled: bool = True
) -> ClassificationRule:
    """创建测试规则"""
    return ClassificationRule(
        rule_id=rule_id,
        name=name,
        conditions=[
            RuleCondition(
                condition_type=RuleConditionType.SENDER,
                operator=ConditionOperator.CONTAINS,
                value="test"
            )
        ],
        actions=[
            RuleAction(RuleActionType.MOVE, "test-folder")
        ],
        priority=priority,
        enabled=enabled
    )


class TestRuleRepository:
    """规则仓储测试"""

    def setup_method(self):
        """每个测试前设置"""
        # 创建临时目录
        self.temp_dir = tempfile.mkdtemp()
        self.config = MockConfig(Path(self.temp_dir))
        self.logger = MockLogger()
        self.repo = RuleRepository(self.config, self.logger)

    def teardown_method(self):
        """每个测试后清理"""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_save_new_rule(self):
        """测试保存新规则"""
        rule = create_test_rule()

        self.repo.save(rule)

        assert self.repo.exists("test-rule")
        assert self.repo.count() == 1
        assert any('新增规则' in msg for _, msg in self.logger.messages)

    def test_save_update_existing(self):
        """测试更新已存在的规则"""
        rule = create_test_rule(name="原始名称")
        self.repo.save(rule)

        rule.name = "更新名称"
        self.repo.save(rule)

        retrieved = self.repo.get("test-rule")
        assert retrieved.name == "更新名称"
        assert self.repo.count() == 1

    def test_get_existing_rule(self):
        """测试获取已存在的规则"""
        rule = create_test_rule()
        self.repo.save(rule)

        retrieved = self.repo.get("test-rule")

        assert retrieved is not None
        assert retrieved.rule_id == "test-rule"
        assert retrieved.name == "测试规则"

    def test_get_nonexistent_rule(self):
        """测试获取不存在的规则"""
        result = self.repo.get("nonexistent")

        assert result is None

    def test_get_all_sorted_by_priority(self):
        """测试获取所有规则（按优先级排序）"""
        self.repo.save(create_test_rule(rule_id="r1", priority=5))
        self.repo.save(create_test_rule(rule_id="r2", priority=10))
        self.repo.save(create_test_rule(rule_id="r3", priority=1))

        rules = self.repo.get_all()

        assert len(rules) == 3
        assert rules[0].rule_id == "r2"  # 最高优先级
        assert rules[1].rule_id == "r1"
        assert rules[2].rule_id == "r3"  # 最低优先级

    def test_get_enabled_rules(self):
        """测试获取已启用的规则"""
        self.repo.save(create_test_rule(rule_id="r1", enabled=True))
        self.repo.save(create_test_rule(rule_id="r2", enabled=False))
        self.repo.save(create_test_rule(rule_id="r3", enabled=True))

        enabled = self.repo.get_enabled()

        assert len(enabled) == 2
        assert all(r.enabled for r in enabled)

    def test_delete_existing_rule(self):
        """测试删除已存在的规则"""
        rule = create_test_rule()
        self.repo.save(rule)

        result = self.repo.delete("test-rule")

        assert result is True
        assert self.repo.exists("test-rule") is False
        assert self.repo.count() == 0

    def test_delete_nonexistent_rule(self):
        """测试删除不存在的规则"""
        result = self.repo.delete("nonexistent")

        assert result is False

    def test_exists(self):
        """测试检查规则是否存在"""
        rule = create_test_rule()

        assert self.repo.exists("test-rule") is False

        self.repo.save(rule)

        assert self.repo.exists("test-rule") is True

    def test_count(self):
        """测试获取规则数量"""
        assert self.repo.count() == 0

        self.repo.save(create_test_rule(rule_id="r1"))
        assert self.repo.count() == 1

        self.repo.save(create_test_rule(rule_id="r2"))
        assert self.repo.count() == 2

    def test_clear(self):
        """测试清空所有规则"""
        self.repo.save(create_test_rule(rule_id="r1"))
        self.repo.save(create_test_rule(rule_id="r2"))

        self.repo.clear()

        assert self.repo.count() == 0

    def test_enable_rule(self):
        """测试启用规则"""
        rule = create_test_rule(enabled=False)
        self.repo.save(rule)

        result = self.repo.enable("test-rule")

        assert result is True
        assert self.repo.get("test-rule").enabled is True

    def test_disable_rule(self):
        """测试禁用规则"""
        rule = create_test_rule(enabled=True)
        self.repo.save(rule)

        result = self.repo.disable("test-rule")

        assert result is True
        assert self.repo.get("test-rule").enabled is False

    def test_update_priority(self):
        """测试更新规则优先级"""
        rule = create_test_rule(priority=5)
        self.repo.save(rule)

        result = self.repo.update_priority("test-rule", 20)

        assert result is True
        assert self.repo.get("test-rule").priority == 20

    def test_find_by_name(self):
        """测试按名称查找规则"""
        self.repo.save(create_test_rule(rule_id="r1", name="规则A"))
        self.repo.save(create_test_rule(rule_id="r2", name="规则B"))

        rule = self.repo.find_by_name("规则B")

        assert rule is not None
        assert rule.rule_id == "r2"

    def test_find_by_name_not_found(self):
        """测试按名称查找不存在的规则"""
        result = self.repo.find_by_name("不存在的规则")

        assert result is None

    def test_persistence(self):
        """测试持久化到文件"""
        rule = create_test_rule()
        self.repo.save(rule)

        # 创建新的仓储实例，模拟重启应用
        new_repo = RuleRepository(self.config, self.logger)

        # 应该能加载之前保存的规则
        assert new_repo.count() == 1
        assert new_repo.exists("test-rule")

    def test_persistence_file_format(self):
        """测试持久化文件格式"""
        rule = create_test_rule()
        self.repo.save(rule)

        rules_file = Path(self.temp_dir) / "classification_rules.json"
        assert rules_file.exists()

        with open(rules_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        assert 'version' in data
        assert 'updated_at' in data
        assert 'rules' in data
        assert len(data['rules']) == 1

    def test_load_empty_file(self):
        """测试加载不存在的文件"""
        # 不保存任何规则，直接创建新仓储
        new_repo = RuleRepository(self.config, self.logger)

        assert new_repo.count() == 0

    def test_load_corrupt_file(self):
        """测试加载损坏的文件"""
        # 写入损坏的 JSON
        rules_file = Path(self.temp_dir) / "classification_rules.json"
        rules_file.parent.mkdir(parents=True, exist_ok=True)
        with open(rules_file, 'w') as f:
            f.write("{ invalid json }")

        # 应该能处理错误而不崩溃
        new_repo = RuleRepository(self.config, self.logger)

        assert new_repo.count() == 0
        assert any('格式错误' in msg for _, msg in self.logger.messages)

    def test_save_rule_with_preset_category(self):
        """测试保存带预设分类的规则"""
        rule = ClassificationRule(
            rule_id="preset-1",
            name="新闻订阅",
            conditions=[
                RuleCondition(RuleConditionType.SENDER, ConditionOperator.CONTAINS, "newsletter")
            ],
            actions=[RuleAction(RuleActionType.MOVE, "newsletters")],
            preset_category=PresetCategory.NEWSLETTER
        )

        self.repo.save(rule)

        retrieved = self.repo.get("preset-1")
        assert retrieved.preset_category == PresetCategory.NEWSLETTER


class TestRuleRepositoryEdgeCases:
    """规则仓储边界情况测试"""

    def setup_method(self):
        """每个测试前设置"""
        self.temp_dir = tempfile.mkdtemp()
        self.config = MockConfig(Path(self.temp_dir))
        self.logger = MockLogger()
        self.repo = RuleRepository(self.config, self.logger)

    def teardown_method(self):
        """每个测试后清理"""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_concurrent_updates(self):
        """测试连续更新"""
        rule = create_test_rule()

        for i in range(10):
            rule.priority = i
            self.repo.save(rule)

        retrieved = self.repo.get("test-rule")
        assert retrieved.priority == 9

    def test_large_number_of_rules(self):
        """测试大量规则"""
        for i in range(100):
            self.repo.save(create_test_rule(
                rule_id=f"rule-{i}",
                priority=i
            ))

        assert self.repo.count() == 100
        rules = self.repo.get_all()
        assert rules[0].priority == 99  # 最高优先级

    def test_special_characters_in_rule(self):
        """测试规则中的特殊字符"""
        rule = ClassificationRule(
            rule_id="special-rule",
            name="特殊字符规则：测试<>&\"'",
            conditions=[
                RuleCondition(
                    RuleConditionType.SUBJECT,
                    ConditionOperator.CONTAINS,
                    "特殊字符<>&\""
                )
            ],
            actions=[RuleAction(RuleActionType.TAG, "tag-with-特殊")]
        )

        self.repo.save(rule)

        # 重新加载
        new_repo = RuleRepository(self.config, self.logger)
        retrieved = new_repo.get("special-rule")

        assert retrieved.name == "特殊字符规则：测试<>&\"'"
        assert "特殊字符<>&\"" in retrieved.conditions[0].value

    def test_enable_nonexistent_rule(self):
        """测试启用不存在的规则"""
        result = self.repo.enable("nonexistent")

        assert result is False

    def test_disable_nonexistent_rule(self):
        """测试禁用不存在的规则"""
        result = self.repo.disable("nonexistent")

        assert result is False

    def test_update_priority_nonexistent_rule(self):
        """测试更新不存在规则的优先级"""
        result = self.repo.update_priority("nonexistent", 100)

        assert result is False
