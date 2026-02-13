"""索引缓存单元测试"""

import pytest
from datetime import datetime, timedelta
from src.core.indexed_cache import IndexedEmailCache
from src.models.email import Email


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
    email.received_date = received_date or datetime.now()
    email.preview = subject[:50]
    return email


class TestIndexedEmailCacheBasic:
    """基础 CRUD 操作测试"""

    def test_add_and_get(self):
        """测试添加和获取邮件"""
        cache = IndexedEmailCache()
        email = create_test_email()

        cache.add(email)

        assert cache.get("test-001") == email
        assert cache.get_count() == 1

    def test_add_duplicate(self):
        """测试添加重复邮件（应该更新）"""
        cache = IndexedEmailCache()
        email1 = create_test_email(subject="原始主题")
        email2 = create_test_email(subject="更新主题")

        cache.add(email1)
        cache.add(email2)

        assert cache.get_count() == 1
        assert cache.get("test-001").subject == "更新主题"

    def test_remove(self):
        """测试移除邮件"""
        cache = IndexedEmailCache()
        email = create_test_email()

        cache.add(email)
        assert cache.remove("test-001") is True
        assert cache.get("test-001") is None
        assert cache.get_count() == 0

    def test_remove_nonexistent(self):
        """测试移除不存在的邮件"""
        cache = IndexedEmailCache()
        assert cache.remove("nonexistent") is False

    def test_update(self):
        """测试更新邮件"""
        cache = IndexedEmailCache()
        email = create_test_email(is_read=False)
        cache.add(email)

        email.is_read = True
        cache.update(email)

        updated = cache.get("test-001")
        assert updated.is_read is True

    def test_contains(self):
        """测试检查邮件是否存在"""
        cache = IndexedEmailCache()
        email = create_test_email()

        cache.add(email)

        assert cache.contains("test-001") is True
        assert cache.contains("nonexistent") is False

    def test_clear(self):
        """测试清空缓存"""
        cache = IndexedEmailCache()
        for i in range(5):
            cache.add(create_test_email(email_id=f"email-{i}"))

        cache.clear()

        assert cache.get_count() == 0

    def test_add_batch(self):
        """测试批量添加"""
        cache = IndexedEmailCache()
        emails = [create_test_email(email_id=f"email-{i}") for i in range(10)]

        added = cache.add_batch(emails)

        assert added == 10
        assert cache.get_count() == 10


class TestIndexedEmailCacheFolderIndex:
    """文件夹索引测试"""

    def test_get_by_folder(self):
        """测试按文件夹获取邮件"""
        cache = IndexedEmailCache()

        cache.add(create_test_email(email_id="inbox-1", folder_name="inbox"))
        cache.add(create_test_email(email_id="inbox-2", folder_name="inbox"))
        cache.add(create_test_email(email_id="sent-1", folder_name="sent"))

        inbox_emails = cache.get_by_folder("inbox")

        assert len(inbox_emails) == 2
        assert all(e.folder_name == "inbox" for e in inbox_emails)

    def test_get_by_folder_case_insensitive(self):
        """测试文件夹查询大小写不敏感"""
        cache = IndexedEmailCache()
        cache.add(create_test_email(folder_name="INBOX"))

        assert len(cache.get_by_folder("inbox")) == 1
        assert len(cache.get_by_folder("INBOX")) == 1
        assert len(cache.get_by_folder("Inbox")) == 1

    def test_get_by_folder_paginated(self):
        """测试文件夹分页查询"""
        cache = IndexedEmailCache()
        for i in range(25):
            cache.add(create_test_email(
                email_id=f"inbox-{i}",
                folder_name="inbox",
                received_date=datetime.now() - timedelta(days=i)
            ))

        page1, total = cache.get_by_folder_paginated("inbox", page=1, page_size=10)
        page2, _ = cache.get_by_folder_paginated("inbox", page=2, page_size=10)
        page3, _ = cache.get_by_folder_paginated("inbox", page=3, page_size=10)

        assert total == 25
        assert len(page1) == 10
        assert len(page2) == 10
        assert len(page3) == 5

    def test_folder_index_update_on_move(self):
        """测试移动邮件时更新文件夹索引"""
        cache = IndexedEmailCache()
        email = create_test_email(folder_name="inbox")
        cache.add(email)

        email.folder_name = "trash"
        cache.update(email)

        assert len(cache.get_by_folder("inbox")) == 0
        assert len(cache.get_by_folder("trash")) == 1


class TestIndexedEmailCacheSenderIndex:
    """发件人索引测试"""

    def test_get_by_sender(self):
        """测试按发件人获取邮件"""
        cache = IndexedEmailCache()

        cache.add(create_test_email(email_id="a1", sender_email="alice@example.com"))
        cache.add(create_test_email(email_id="a2", sender_email="alice@example.com"))
        cache.add(create_test_email(email_id="b1", sender_email="bob@example.com"))

        alice_emails = cache.get_by_sender("alice@example.com")

        assert len(alice_emails) == 2
        assert all(e.sender_email == "alice@example.com" for e in alice_emails)

    def test_get_by_sender_case_insensitive(self):
        """测试发件人查询大小写不敏感"""
        cache = IndexedEmailCache()
        cache.add(create_test_email(sender_email="Alice@Example.COM"))

        assert len(cache.get_by_sender("alice@example.com")) == 1


class TestIndexedEmailCacheBooleanIndexes:
    """布尔索引测试"""

    def test_get_unread(self):
        """测试获取未读邮件"""
        cache = IndexedEmailCache()

        cache.add(create_test_email(email_id="read-1", is_read=True))
        cache.add(create_test_email(email_id="unread-1", is_read=False))
        cache.add(create_test_email(email_id="unread-2", is_read=False))

        unread = cache.get_unread()

        assert len(unread) == 2
        assert all(not e.is_read for e in unread)

    def test_get_starred(self):
        """测试获取星标邮件"""
        cache = IndexedEmailCache()

        cache.add(create_test_email(email_id="starred-1", is_starred=True))
        cache.add(create_test_email(email_id="normal-1", is_starred=False))

        starred = cache.get_starred()

        assert len(starred) == 1
        assert starred[0].is_starred is True

    def test_get_important(self):
        """测试获取重要邮件"""
        cache = IndexedEmailCache()

        cache.add(create_test_email(email_id="important-1", is_important=True))
        cache.add(create_test_email(email_id="normal-1", is_important=False))

        important = cache.get_important()

        assert len(important) == 1

    def test_get_unread_count(self):
        """测试获取未读数量"""
        cache = IndexedEmailCache()

        cache.add(create_test_email(email_id="r1", folder_name="inbox", is_read=True))
        cache.add(create_test_email(email_id="u1", folder_name="inbox", is_read=False))
        cache.add(create_test_email(email_id="u2", folder_name="inbox", is_read=False))
        cache.add(create_test_email(email_id="u3", folder_name="sent", is_read=False))

        assert cache.get_unread_count() == 3
        assert cache.get_unread_count("inbox") == 2
        assert cache.get_unread_count("sent") == 1

    def test_boolean_index_update(self):
        """测试布尔索引更新"""
        cache = IndexedEmailCache()
        email = create_test_email(is_read=False, is_starred=False)
        cache.add(email)

        assert len(cache.get_unread()) == 1
        assert len(cache.get_starred()) == 0

        email.is_read = True
        email.is_starred = True
        cache.update(email)

        assert len(cache.get_unread()) == 0
        assert len(cache.get_starred()) == 1


class TestIndexedEmailCacheKeywordSearch:
    """关键词搜索测试"""

    def test_search_keywords_single(self):
        """测试单关键词搜索"""
        cache = IndexedEmailCache()

        cache.add(create_test_email(email_id="e1", subject="会议通知"))
        cache.add(create_test_email(email_id="e2", subject="项目报告"))
        cache.add(create_test_email(email_id="e3", subject="会议纪要"))

        results = cache.search_keywords(["会议"])

        assert len(results) == 2

    def test_search_keywords_multiple_and(self):
        """测试多关键词 AND 搜索"""
        cache = IndexedEmailCache()

        cache.add(create_test_email(email_id="e1", subject="项目会议通知"))
        cache.add(create_test_email(email_id="e2", subject="会议纪要"))
        cache.add(create_test_email(email_id="e3", subject="项目报告"))

        results = cache.search_keywords(["项目", "会议"], match_all=True)

        assert len(results) == 1
        assert results[0].email_id == "e1"

    def test_search_keywords_multiple_or(self):
        """测试多关键词 OR 搜索"""
        cache = IndexedEmailCache()

        cache.add(create_test_email(email_id="e1", subject="会议通知"))
        cache.add(create_test_email(email_id="e2", subject="项目报告"))
        cache.add(create_test_email(email_id="e3", subject="其他内容"))

        results = cache.search_keywords(["会议", "项目"], match_all=False)

        assert len(results) == 2

    def test_search_english_keywords(self):
        """测试英文关键词搜索"""
        cache = IndexedEmailCache()

        cache.add(create_test_email(email_id="e1", subject="Meeting reminder"))
        cache.add(create_test_email(email_id="e2", subject="Project update"))

        results = cache.search_keywords(["meeting"])

        assert len(results) == 1


class TestIndexedEmailCacheCompositeSearch:
    """组合搜索测试"""

    def test_search_with_folder(self):
        """测试带文件夹条件的搜索"""
        cache = IndexedEmailCache()

        cache.add(create_test_email(email_id="e1", subject="会议", folder_name="inbox"))
        cache.add(create_test_email(email_id="e2", subject="会议", folder_name="sent"))

        results = cache.search(keyword="会议", folder="inbox")

        assert len(results) == 1
        assert results[0].folder_name == "inbox"

    def test_search_with_sender(self):
        """测试带发件人条件的搜索"""
        cache = IndexedEmailCache()

        cache.add(create_test_email(email_id="e1", sender_email="alice@example.com"))
        cache.add(create_test_email(email_id="e2", sender_email="bob@example.com"))

        results = cache.search(keyword="", sender="alice@example.com")

        assert len(results) == 1

    def test_search_with_read_status(self):
        """测试带已读状态的搜索"""
        cache = IndexedEmailCache()

        cache.add(create_test_email(email_id="e1", is_read=True))
        cache.add(create_test_email(email_id="e2", is_read=False))
        cache.add(create_test_email(email_id="e3", is_read=False))

        unread_results = cache.search(keyword="", is_read=False)
        read_results = cache.search(keyword="", is_read=True)

        assert len(unread_results) == 2
        assert len(read_results) == 1

    def test_search_with_date_range(self):
        """测试带日期范围的搜索"""
        cache = IndexedEmailCache()
        now = datetime.now()

        cache.add(create_test_email(email_id="e1", received_date=now - timedelta(days=1)))
        cache.add(create_test_email(email_id="e2", received_date=now - timedelta(days=5)))
        cache.add(create_test_email(email_id="e3", received_date=now - timedelta(days=10)))

        results = cache.search(
            keyword="",
            date_from=now - timedelta(days=7),
            date_to=now
        )

        assert len(results) == 2

    def test_search_combined_conditions(self):
        """测试组合多个条件的搜索"""
        cache = IndexedEmailCache()
        now = datetime.now()

        cache.add(create_test_email(
            email_id="e1",
            subject="重要会议",
            folder_name="inbox",
            is_read=False,
            is_starred=True,
            received_date=now
        ))
        cache.add(create_test_email(
            email_id="e2",
            subject="普通邮件",
            folder_name="inbox",
            is_read=True,
            received_date=now
        ))

        results = cache.search(
            keyword="会议",
            folder="inbox",
            is_read=False,
            is_starred=True
        )

        assert len(results) == 1
        assert results[0].email_id == "e1"


class TestIndexedEmailCacheSerialization:
    """序列化测试"""

    def test_to_dict_from_dict(self):
        """测试序列化和反序列化"""
        cache = IndexedEmailCache()

        cache.add(create_test_email(email_id="e1", subject="邮件1"))
        cache.add(create_test_email(email_id="e2", subject="邮件2"))

        data = cache.to_dict()
        restored = IndexedEmailCache.from_dict(data)

        assert restored.get_count() == 2
        assert restored.get("e1").subject == "邮件1"
        assert restored.get("e2").subject == "邮件2"

    def test_indexes_rebuilt_on_restore(self):
        """测试恢复后索引重建"""
        cache = IndexedEmailCache()

        cache.add(create_test_email(email_id="e1", folder_name="inbox", is_starred=True))
        cache.add(create_test_email(email_id="e2", folder_name="sent", is_starred=False))

        data = cache.to_dict()
        restored = IndexedEmailCache.from_dict(data)

        assert len(restored.get_by_folder("inbox")) == 1
        assert len(restored.get_starred()) == 1


class TestIndexedEmailCacheStats:
    """统计信息测试"""

    def test_get_stats(self):
        """测试获取缓存统计"""
        cache = IndexedEmailCache()

        cache.add(create_test_email(email_id="e1", is_read=False, is_starred=True))
        cache.add(create_test_email(email_id="e2", is_read=True, has_attachments=True))

        stats = cache.get_stats()

        assert stats['total_emails'] == 2
        assert stats['unread_count'] == 1
        assert stats['starred_count'] == 1
        assert stats['has_attachments_count'] == 1

    def test_rebuild_indexes(self):
        """测试重建索引"""
        cache = IndexedEmailCache()

        cache.add(create_test_email(email_id="e1", folder_name="inbox"))
        cache.add(create_test_email(email_id="e2", folder_name="sent"))

        cache.rebuild_indexes()

        stats = cache.get_stats()
        assert stats['index_rebuild_count'] == 1
        assert len(cache.get_by_folder("inbox")) == 1
