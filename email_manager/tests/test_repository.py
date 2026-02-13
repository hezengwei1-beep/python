"""邮件仓储单元测试"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock, MagicMock

from src.core.repositories.email_repository import EmailRepository
from src.core.indexed_cache import IndexedEmailCache
from src.models.email import Email
from src.domain.enums import FolderType


def create_test_email(
    email_id: str = "test-001",
    subject: str = "测试邮件",
    sender_email: str = "sender@example.com",
    folder_name: str = "inbox",
    is_read: bool = False,
    is_starred: bool = False,
    is_important: bool = False,
    received_date: datetime = None
) -> Email:
    """创建测试邮件"""
    email = Email()
    email.email_id = email_id
    email.subject = subject
    email.sender_email = sender_email
    email.sender_name = "发件人"
    email.folder_name = folder_name
    email.is_read = is_read
    email.is_starred = is_starred
    email.is_important = is_important
    email.received_date = received_date or datetime.now()
    email.preview = subject[:50]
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


class TestEmailRepositoryQuery:
    """仓储查询方法测试"""

    def setup_method(self):
        """每个测试前设置"""
        self.cache = IndexedEmailCache()
        self.logger = MockLogger()
        self.repo = EmailRepository(self.cache, self.logger)

    def test_get_by_id(self):
        """测试按 ID 获取邮件"""
        email = create_test_email()
        self.cache.add(email)

        result = self.repo.get_by_id("test-001")

        assert result is not None
        assert result.email_id == "test-001"

    def test_get_by_id_not_found(self):
        """测试获取不存在的邮件"""
        result = self.repo.get_by_id("nonexistent")

        assert result is None

    def test_get_by_folder(self):
        """测试按文件夹获取邮件"""
        self.cache.add(create_test_email(email_id="e1", folder_name="inbox"))
        self.cache.add(create_test_email(email_id="e2", folder_name="inbox"))
        self.cache.add(create_test_email(email_id="e3", folder_name="sent"))

        emails, total = self.repo.get_by_folder("inbox")

        assert total == 2
        assert len(emails) == 2
        assert all(e.folder_name == "inbox" for e in emails)

    def test_get_by_folder_paginated(self):
        """测试分页获取邮件"""
        for i in range(25):
            self.cache.add(create_test_email(
                email_id=f"e{i}",
                folder_name="inbox",
                received_date=datetime.now() - timedelta(days=i)
            ))

        page1, total = self.repo.get_by_folder("inbox", page=1, size=10)
        page2, _ = self.repo.get_by_folder("inbox", page=2, size=10)
        page3, _ = self.repo.get_by_folder("inbox", page=3, size=10)

        assert total == 25
        assert len(page1) == 10
        assert len(page2) == 10
        assert len(page3) == 5

    def test_search(self):
        """测试搜索邮件"""
        self.cache.add(create_test_email(email_id="e1", subject="会议通知"))
        self.cache.add(create_test_email(email_id="e2", subject="项目报告"))
        self.cache.add(create_test_email(email_id="e3", subject="会议纪要"))

        results = self.repo.search(keyword="会议")

        assert len(results) == 2

    def test_search_with_folder_filter(self):
        """测试带文件夹过滤的搜索"""
        self.cache.add(create_test_email(email_id="e1", subject="会议", folder_name="inbox"))
        self.cache.add(create_test_email(email_id="e2", subject="会议", folder_name="sent"))

        results = self.repo.search(keyword="会议", folder="inbox")

        assert len(results) == 1
        assert results[0].folder_name == "inbox"

    def test_get_unread_count(self):
        """测试获取未读数量"""
        self.cache.add(create_test_email(email_id="e1", is_read=False))
        self.cache.add(create_test_email(email_id="e2", is_read=True))
        self.cache.add(create_test_email(email_id="e3", is_read=False))

        count = self.repo.get_unread_count()

        assert count == 2

    def test_get_unread_count_by_folder(self):
        """测试按文件夹获取未读数量"""
        self.cache.add(create_test_email(email_id="e1", folder_name="inbox", is_read=False))
        self.cache.add(create_test_email(email_id="e2", folder_name="inbox", is_read=False))
        self.cache.add(create_test_email(email_id="e3", folder_name="sent", is_read=False))

        count = self.repo.get_unread_count("inbox")

        assert count == 2

    def test_get_all(self):
        """测试获取所有邮件"""
        self.cache.add(create_test_email(email_id="e1"))
        self.cache.add(create_test_email(email_id="e2"))

        emails = self.repo.get_all()

        assert len(emails) == 2

    def test_get_starred(self):
        """测试获取星标邮件"""
        self.cache.add(create_test_email(email_id="e1", is_starred=True))
        self.cache.add(create_test_email(email_id="e2", is_starred=False))

        starred = self.repo.get_starred()

        assert len(starred) == 1
        assert starred[0].is_starred is True

    def test_get_important(self):
        """测试获取重要邮件"""
        self.cache.add(create_test_email(email_id="e1", is_important=True))
        self.cache.add(create_test_email(email_id="e2", is_important=False))

        important = self.repo.get_important()

        assert len(important) == 1

    def test_get_unread(self):
        """测试获取未读邮件"""
        self.cache.add(create_test_email(email_id="e1", is_read=False))
        self.cache.add(create_test_email(email_id="e2", is_read=True))

        unread = self.repo.get_unread()

        assert len(unread) == 1
        assert unread[0].is_read is False

    def test_exists(self):
        """测试检查邮件是否存在"""
        self.cache.add(create_test_email())

        assert self.repo.exists("test-001") is True
        assert self.repo.exists("nonexistent") is False

    def test_count(self):
        """测试获取邮件总数"""
        self.cache.add(create_test_email(email_id="e1"))
        self.cache.add(create_test_email(email_id="e2"))

        assert self.repo.count() == 2


class TestEmailRepositoryCommand:
    """仓储命令方法测试"""

    def setup_method(self):
        """每个测试前设置"""
        self.cache = IndexedEmailCache()
        self.logger = MockLogger()
        self.repo = EmailRepository(self.cache, self.logger)

    def test_save_new_email(self):
        """测试保存新邮件"""
        email = create_test_email()

        self.repo.save(email)

        assert self.cache.get("test-001") is not None
        assert any('新增邮件' in msg for _, msg in self.logger.messages)

    def test_save_update_existing(self):
        """测试更新已存在的邮件"""
        email = create_test_email(subject="原始主题")
        self.cache.add(email)

        email.subject = "更新主题"
        self.repo.save(email)

        updated = self.cache.get("test-001")
        assert updated.subject == "更新主题"
        assert any('更新邮件' in msg for _, msg in self.logger.messages)

    def test_save_batch(self):
        """测试批量保存"""
        emails = [
            create_test_email(email_id=f"e{i}")
            for i in range(10)
        ]

        count = self.repo.save_batch(emails)

        assert count == 10
        assert self.repo.count() == 10

    def test_delete_to_trash(self):
        """测试删除到废纸篓"""
        email = create_test_email(folder_name="inbox")
        self.cache.add(email)

        result = self.repo.delete("test-001", permanent=False)

        assert result is True
        assert self.cache.get("test-001").folder_name == FolderType.TRASH.value

    def test_delete_permanent(self):
        """测试永久删除"""
        email = create_test_email()
        self.cache.add(email)

        result = self.repo.delete("test-001", permanent=True)

        assert result is True
        assert self.cache.get("test-001") is None

    def test_delete_nonexistent(self):
        """测试删除不存在的邮件"""
        result = self.repo.delete("nonexistent")

        assert result is False

    def test_move(self):
        """测试移动邮件"""
        email = create_test_email(folder_name="inbox")
        self.cache.add(email)

        result = self.repo.move("test-001", "archive")

        assert result is True
        assert self.cache.get("test-001").folder_name == "archive"

    def test_move_nonexistent(self):
        """测试移动不存在的邮件"""
        result = self.repo.move("nonexistent", "archive")

        assert result is False

    def test_mark_read(self):
        """测试标记已读"""
        email = create_test_email(is_read=False)
        self.cache.add(email)

        result = self.repo.mark_read("test-001", True)

        assert result is True
        assert self.cache.get("test-001").is_read is True

    def test_mark_unread(self):
        """测试标记未读"""
        email = create_test_email(is_read=True)
        self.cache.add(email)

        result = self.repo.mark_read("test-001", False)

        assert result is True
        assert self.cache.get("test-001").is_read is False

    def test_mark_starred(self):
        """测试添加星标"""
        email = create_test_email(is_starred=False)
        self.cache.add(email)

        result = self.repo.mark_starred("test-001", True)

        assert result is True
        assert self.cache.get("test-001").is_starred is True

    def test_unmark_starred(self):
        """测试移除星标"""
        email = create_test_email(is_starred=True)
        self.cache.add(email)

        result = self.repo.mark_starred("test-001", False)

        assert result is True
        assert self.cache.get("test-001").is_starred is False

    def test_mark_important(self):
        """测试标记重要"""
        email = create_test_email(is_important=False)
        self.cache.add(email)

        result = self.repo.mark_important("test-001", True)

        assert result is True
        assert self.cache.get("test-001").is_important is True

    def test_unmark_important(self):
        """测试取消重要"""
        email = create_test_email(is_important=True)
        self.cache.add(email)

        result = self.repo.mark_important("test-001", False)

        assert result is True
        assert self.cache.get("test-001").is_important is False


class TestEmailRepositoryHelper:
    """仓储辅助方法测试"""

    def setup_method(self):
        """每个测试前设置"""
        self.cache = IndexedEmailCache()
        self.logger = MockLogger()
        self.repo = EmailRepository(self.cache, self.logger)

    def test_clear(self):
        """测试清空仓储"""
        self.cache.add(create_test_email(email_id="e1"))
        self.cache.add(create_test_email(email_id="e2"))

        self.repo.clear()

        assert self.repo.count() == 0

    def test_rebuild_indexes(self):
        """测试重建索引"""
        self.cache.add(create_test_email())

        # 应该不会抛出异常
        self.repo.rebuild_indexes()

        assert any('索引已重建' in msg for _, msg in self.logger.messages)

    def test_get_stats(self):
        """测试获取统计信息"""
        self.cache.add(create_test_email(email_id="e1", is_read=False, is_starred=True))
        self.cache.add(create_test_email(email_id="e2", is_read=True))

        stats = self.repo.get_stats()

        assert stats['total_emails'] == 2
        assert stats['unread_count'] == 1
        assert stats['starred_count'] == 1


class TestEmailRepositoryIntegration:
    """仓储集成测试"""

    def setup_method(self):
        """每个测试前设置"""
        self.cache = IndexedEmailCache()
        self.logger = MockLogger()
        self.repo = EmailRepository(self.cache, self.logger)

    def test_full_workflow(self):
        """测试完整工作流"""
        # 1. 批量添加邮件
        emails = [
            create_test_email(email_id="e1", folder_name="inbox", is_read=False),
            create_test_email(email_id="e2", folder_name="inbox", is_read=False),
            create_test_email(email_id="e3", folder_name="sent", is_read=True),
        ]
        self.repo.save_batch(emails)

        # 2. 查询验证
        assert self.repo.count() == 3
        assert self.repo.get_unread_count() == 2
        assert self.repo.get_unread_count("inbox") == 2

        # 3. 标记已读
        self.repo.mark_read("e1", True)
        assert self.repo.get_unread_count() == 1

        # 4. 添加星标
        self.repo.mark_starred("e1", True)
        assert len(self.repo.get_starred()) == 1

        # 5. 移动邮件
        self.repo.move("e2", "archive")
        inbox_emails, _ = self.repo.get_by_folder("inbox")
        assert len(inbox_emails) == 1

        # 6. 删除到废纸篓
        self.repo.delete("e1", permanent=False)
        trash_emails, _ = self.repo.get_by_folder(FolderType.TRASH.value)
        assert len(trash_emails) == 1

        # 7. 永久删除
        self.repo.delete("e1", permanent=True)
        assert self.repo.count() == 2
