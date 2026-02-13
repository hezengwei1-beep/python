"""批量操作和 LRU 缓存单元测试"""

import pytest
import time
from datetime import datetime
from src.core.indexed_cache import IndexedEmailCache
from src.core.batch_operations import BatchOperations, DeferredSaver
from src.utils.lru_cache import LRUCache, LazyLoader
from src.models.email import Email


def create_test_email(
    email_id: str = "test-001",
    folder_name: str = "inbox",
    is_read: bool = False,
    is_starred: bool = False,
    is_important: bool = False
) -> Email:
    """创建测试邮件"""
    email = Email()
    email.email_id = email_id
    email.subject = f"测试邮件 {email_id}"
    email.sender_email = "sender@example.com"
    email.folder_name = folder_name
    email.is_read = is_read
    email.is_starred = is_starred
    email.is_important = is_important
    email.received_date = datetime.now()
    email.preview = f"预览 {email_id}"
    return email


class TestDeferredSaver:
    """延迟保存器测试"""

    def test_schedule_save(self):
        """测试调度保存"""
        save_count = [0]

        def save_func():
            save_count[0] += 1

        saver = DeferredSaver(save_func, delay_ms=100)
        saver.schedule_save()

        # 立即检查，应该还没保存
        assert saver.get_pending_count() == 1

        # 等待保存完成
        time.sleep(0.2)
        assert save_count[0] == 1

    def test_debounce(self):
        """测试防抖（多次调用只保存一次）"""
        save_count = [0]

        def save_func():
            save_count[0] += 1

        saver = DeferredSaver(save_func, delay_ms=100)

        # 快速多次调用
        for _ in range(5):
            saver.schedule_save()

        # 等待保存完成
        time.sleep(0.2)

        # 应该只保存一次
        assert save_count[0] == 1

    def test_flush(self):
        """测试立即保存"""
        save_count = [0]

        def save_func():
            save_count[0] += 1

        saver = DeferredSaver(save_func, delay_ms=1000)  # 长延迟
        saver.schedule_save()

        # 立即刷新
        saver.flush()

        assert save_count[0] == 1


class TestBatchOperations:
    """批量操作测试"""

    def setup_method(self):
        """每个测试前设置"""
        self.cache = IndexedEmailCache()
        self.save_count = [0]

        def save_func():
            self.save_count[0] += 1

        self.batch_ops = BatchOperations(self.cache, save_func)

    def test_mark_as_read_batch(self):
        """测试批量标记已读"""
        for i in range(5):
            self.cache.add(create_test_email(email_id=f"e{i}", is_read=False))

        count = self.batch_ops.mark_as_read_batch(["e0", "e1", "e2"])

        assert count == 3
        assert self.cache.get("e0").is_read is True
        assert self.cache.get("e3").is_read is False

    def test_mark_as_unread_batch(self):
        """测试批量标记未读"""
        for i in range(3):
            self.cache.add(create_test_email(email_id=f"e{i}", is_read=True))

        count = self.batch_ops.mark_as_unread_batch(["e0", "e1"])

        assert count == 2
        assert self.cache.get("e0").is_read is False
        assert self.cache.get("e2").is_read is True

    def test_star_batch(self):
        """测试批量添加星标"""
        for i in range(3):
            self.cache.add(create_test_email(email_id=f"e{i}", is_starred=False))

        count = self.batch_ops.star_batch(["e0", "e1"], starred=True)

        assert count == 2
        assert self.cache.get("e0").is_starred is True
        assert self.cache.get("e2").is_starred is False

    def test_unstar_batch(self):
        """测试批量取消星标"""
        for i in range(3):
            self.cache.add(create_test_email(email_id=f"e{i}", is_starred=True))

        count = self.batch_ops.star_batch(["e0", "e1"], starred=False)

        assert count == 2
        assert self.cache.get("e0").is_starred is False

    def test_move_emails_batch(self):
        """测试批量移动邮件"""
        for i in range(3):
            self.cache.add(create_test_email(email_id=f"e{i}", folder_name="inbox"))

        count = self.batch_ops.move_emails_batch(["e0", "e1"], "trash")

        assert count == 2
        assert self.cache.get("e0").folder_name == "trash"
        assert self.cache.get("e2").folder_name == "inbox"

    def test_delete_batch_to_trash(self):
        """测试批量删除到废纸篓"""
        for i in range(3):
            self.cache.add(create_test_email(email_id=f"e{i}", folder_name="inbox"))

        count = self.batch_ops.delete_batch(["e0", "e1"], permanent=False)

        assert count == 2
        assert self.cache.get("e0").folder_name == "trash"
        assert self.cache.get("e2").folder_name == "inbox"

    def test_delete_batch_permanent(self):
        """测试批量永久删除"""
        for i in range(3):
            self.cache.add(create_test_email(email_id=f"e{i}"))

        count = self.batch_ops.delete_batch(["e0", "e1"], permanent=True)

        assert count == 2
        assert self.cache.get("e0") is None
        assert self.cache.get("e1") is None
        assert self.cache.get("e2") is not None

    def test_empty_trash(self):
        """测试清空废纸篓"""
        self.cache.add(create_test_email(email_id="inbox-1", folder_name="inbox"))
        self.cache.add(create_test_email(email_id="trash-1", folder_name="trash"))
        self.cache.add(create_test_email(email_id="trash-2", folder_name="trash"))

        count = self.batch_ops.empty_trash()

        assert count == 2
        assert self.cache.get("trash-1") is None
        assert self.cache.get("inbox-1") is not None

    def test_toggle_star(self):
        """测试切换星标"""
        self.cache.add(create_test_email(is_starred=False))

        assert self.batch_ops.toggle_star("test-001") is True
        assert self.cache.get("test-001").is_starred is True

        assert self.batch_ops.toggle_star("test-001") is True
        assert self.cache.get("test-001").is_starred is False

    def test_toggle_important(self):
        """测试切换重要标记"""
        self.cache.add(create_test_email(is_important=False))

        assert self.batch_ops.toggle_important("test-001") is True
        assert self.cache.get("test-001").is_important is True

    def test_get_stats(self):
        """测试获取操作统计"""
        self.cache.add(create_test_email(email_id="e1", is_read=False))
        self.cache.add(create_test_email(email_id="e2", is_read=False))

        self.batch_ops.mark_as_read_batch(["e1", "e2"])

        stats = self.batch_ops.get_stats()
        assert stats['mark_read_count'] == 2
        assert stats['batch_operations'] >= 1

    def test_operations_trigger_deferred_save(self):
        """测试操作触发延迟保存"""
        self.cache.add(create_test_email())

        self.batch_ops.mark_as_read("test-001")

        # 强制保存
        self.batch_ops.flush()

        assert self.save_count[0] >= 1


class TestLRUCache:
    """LRU 缓存测试"""

    def test_put_and_get(self):
        """测试存入和获取"""
        cache = LRUCache[str, int](max_size=10)

        cache.put("key1", 100)
        cache.put("key2", 200)

        assert cache.get("key1") == 100
        assert cache.get("key2") == 200
        assert cache.get("key3") is None

    def test_eviction(self):
        """测试淘汰策略"""
        cache = LRUCache[str, int](max_size=3)

        cache.put("k1", 1)
        cache.put("k2", 2)
        cache.put("k3", 3)
        cache.put("k4", 4)  # 应该淘汰 k1

        assert cache.get("k1") is None
        assert cache.get("k2") == 2
        assert cache.size() == 3

    def test_access_updates_order(self):
        """测试访问更新顺序"""
        cache = LRUCache[str, int](max_size=3)

        cache.put("k1", 1)
        cache.put("k2", 2)
        cache.put("k3", 3)

        # 访问 k1，使其成为最近使用
        cache.get("k1")

        # 添加新元素，应该淘汰 k2（最久未使用）
        cache.put("k4", 4)

        assert cache.get("k1") == 1  # k1 应该还在
        assert cache.get("k2") is None  # k2 应该被淘汰

    def test_get_or_load(self):
        """测试获取或加载"""
        cache = LRUCache[str, int](max_size=10)
        load_count = [0]

        def loader():
            load_count[0] += 1
            return 42

        # 第一次调用应该加载
        result1 = cache.get_or_load("key", loader)
        assert result1 == 42
        assert load_count[0] == 1

        # 第二次调用应该从缓存获取
        result2 = cache.get_or_load("key", loader)
        assert result2 == 42
        assert load_count[0] == 1  # 不应该再次加载

    def test_remove(self):
        """测试移除"""
        cache = LRUCache[str, int](max_size=10)

        cache.put("key", 100)
        assert cache.remove("key") is True
        assert cache.get("key") is None
        assert cache.remove("key") is False

    def test_clear(self):
        """测试清空"""
        cache = LRUCache[str, int](max_size=10)

        cache.put("k1", 1)
        cache.put("k2", 2)
        cache.clear()

        assert cache.size() == 0

    def test_contains(self):
        """测试包含检查"""
        cache = LRUCache[str, int](max_size=10)

        cache.put("key", 100)

        assert cache.contains("key") is True
        assert cache.contains("other") is False

    def test_stats(self):
        """测试统计信息"""
        cache = LRUCache[str, int](max_size=10)

        cache.put("k1", 1)
        cache.get("k1")  # hit
        cache.get("k2")  # miss

        stats = cache.get_stats()

        assert stats['size'] == 1
        assert stats['hits'] == 1
        assert stats['misses'] == 1
        assert stats['hit_rate'] == 0.5

    def test_ttl_expiration(self):
        """测试 TTL 过期"""
        cache = LRUCache[str, int](max_size=10, ttl_seconds=1)

        cache.put("key", 100)
        assert cache.get("key") == 100

        # 等待过期
        time.sleep(1.5)
        assert cache.get("key") is None

    def test_dict_style_access(self):
        """测试字典风格访问"""
        cache = LRUCache[str, int](max_size=10)

        cache["key"] = 100
        assert cache["key"] == 100
        assert "key" in cache
        assert len(cache) == 1


class TestLazyLoader:
    """延迟加载器测试"""

    def test_lazy_load(self):
        """测试延迟加载"""
        load_count = [0]

        def loader(key: str) -> str:
            load_count[0] += 1
            return f"value_{key}"

        lazy = LazyLoader(loader, cache_size=10)

        # 第一次加载
        result1 = lazy.get("key1")
        assert result1 == "value_key1"
        assert load_count[0] == 1

        # 第二次从缓存获取
        result2 = lazy.get("key1")
        assert result2 == "value_key1"
        assert load_count[0] == 1  # 不应该再次加载

    def test_invalidate(self):
        """测试使缓存失效"""
        def loader(key: str) -> str:
            return f"value_{key}"

        lazy = LazyLoader(loader, cache_size=10)

        lazy.get("key1")
        lazy.invalidate("key1")

        # 失效后应该重新加载
        stats_before = lazy.get_stats()
        lazy.get("key1")
        stats_after = lazy.get_stats()

        assert stats_after['misses'] > stats_before['misses']

    def test_preload(self):
        """测试预加载"""
        load_count = [0]

        def loader(key: str) -> str:
            load_count[0] += 1
            return f"value_{key}"

        lazy = LazyLoader(loader, cache_size=10)

        lazy.preload(["k1", "k2", "k3"])

        assert load_count[0] == 3

        # 预加载后应该都命中缓存
        lazy.get("k1")
        lazy.get("k2")
        assert load_count[0] == 3  # 不应该增加

    def test_clear(self):
        """测试清空"""
        def loader(key: str) -> str:
            return f"value_{key}"

        lazy = LazyLoader(loader, cache_size=10)

        lazy.get("key1")
        lazy.clear()

        stats = lazy.get_stats()
        assert stats['size'] == 0
