"""LRU 缓存实现"""

from collections import OrderedDict
from typing import TypeVar, Generic, Optional, Callable, Dict, Any
from threading import Lock
from datetime import datetime

K = TypeVar('K')
V = TypeVar('V')


class LRUCache(Generic[K, V]):
    """线程安全的 LRU 缓存

    使用 OrderedDict 实现，支持：
    - O(1) 读写操作
    - 自动淘汰最少使用的条目
    - 线程安全
    - 可选的 TTL 过期
    """

    def __init__(self, max_size: int = 1000, ttl_seconds: Optional[int] = None):
        """初始化 LRU 缓存

        Args:
            max_size: 最大缓存条目数
            ttl_seconds: 缓存条目的生存时间（秒），None 表示永不过期
        """
        self._max_size = max_size
        self._ttl_seconds = ttl_seconds
        self._cache: OrderedDict[K, tuple] = OrderedDict()  # (value, timestamp)
        self._lock = Lock()

        # 统计信息
        self._hits = 0
        self._misses = 0
        self._evictions = 0

    def get(self, key: K) -> Optional[V]:
        """获取缓存值

        Args:
            key: 缓存键

        Returns:
            缓存值，如果不存在或已过期则返回 None
        """
        with self._lock:
            if key not in self._cache:
                self._misses += 1
                return None

            value, timestamp = self._cache[key]

            # 检查是否过期
            if self._ttl_seconds is not None:
                age = (datetime.now() - timestamp).total_seconds()
                if age > self._ttl_seconds:
                    del self._cache[key]
                    self._misses += 1
                    return None

            # 移动到末尾（最近使用）
            self._cache.move_to_end(key)
            self._hits += 1
            return value

    def put(self, key: K, value: V) -> None:
        """存入缓存值

        Args:
            key: 缓存键
            value: 缓存值
        """
        with self._lock:
            timestamp = datetime.now()

            if key in self._cache:
                # 更新现有条目
                self._cache[key] = (value, timestamp)
                self._cache.move_to_end(key)
            else:
                # 检查是否需要淘汰
                while len(self._cache) >= self._max_size:
                    self._cache.popitem(last=False)  # 移除最旧的
                    self._evictions += 1

                # 添加新条目
                self._cache[key] = (value, timestamp)

    def get_or_load(self, key: K, loader: Callable[[], V]) -> V:
        """获取缓存值，如果不存在则通过 loader 加载

        Args:
            key: 缓存键
            loader: 加载函数，返回值将被缓存

        Returns:
            缓存值或新加载的值
        """
        value = self.get(key)
        if value is not None:
            return value

        # 加载新值
        value = loader()
        self.put(key, value)
        return value

    def remove(self, key: K) -> bool:
        """移除缓存条目

        Args:
            key: 缓存键

        Returns:
            是否成功移除
        """
        with self._lock:
            if key in self._cache:
                del self._cache[key]
                return True
            return False

    def clear(self) -> None:
        """清空缓存"""
        with self._lock:
            self._cache.clear()

    def contains(self, key: K) -> bool:
        """检查键是否存在"""
        with self._lock:
            if key not in self._cache:
                return False

            # 检查是否过期
            if self._ttl_seconds is not None:
                _, timestamp = self._cache[key]
                age = (datetime.now() - timestamp).total_seconds()
                if age > self._ttl_seconds:
                    del self._cache[key]
                    return False

            return True

    def size(self) -> int:
        """获取当前缓存大小"""
        with self._lock:
            return len(self._cache)

    def keys(self) -> list:
        """获取所有键"""
        with self._lock:
            return list(self._cache.keys())

    def get_stats(self) -> Dict[str, Any]:
        """获取缓存统计信息"""
        with self._lock:
            total_requests = self._hits + self._misses
            hit_rate = self._hits / total_requests if total_requests > 0 else 0.0

            return {
                'size': len(self._cache),
                'max_size': self._max_size,
                'hits': self._hits,
                'misses': self._misses,
                'hit_rate': hit_rate,
                'evictions': self._evictions,
                'ttl_seconds': self._ttl_seconds
            }

    def reset_stats(self) -> None:
        """重置统计信息"""
        with self._lock:
            self._hits = 0
            self._misses = 0
            self._evictions = 0

    def cleanup_expired(self) -> int:
        """清理过期条目

        Returns:
            清理的条目数
        """
        if self._ttl_seconds is None:
            return 0

        with self._lock:
            now = datetime.now()
            expired_keys = []

            for key, (_, timestamp) in self._cache.items():
                age = (now - timestamp).total_seconds()
                if age > self._ttl_seconds:
                    expired_keys.append(key)

            for key in expired_keys:
                del self._cache[key]

            return len(expired_keys)

    def __len__(self) -> int:
        return self.size()

    def __contains__(self, key: K) -> bool:
        return self.contains(key)

    def __getitem__(self, key: K) -> V:
        value = self.get(key)
        if value is None:
            raise KeyError(key)
        return value

    def __setitem__(self, key: K, value: V) -> None:
        self.put(key, value)


class LazyLoader(Generic[K, V]):
    """延迟加载器

    结合 LRU 缓存实现按需加载，适用于：
    - 邮件正文延迟加载
    - 大数据对象按需获取
    """

    def __init__(self, loader: Callable[[K], V],
                 cache_size: int = 500,
                 ttl_seconds: Optional[int] = None):
        """初始化延迟加载器

        Args:
            loader: 加载函数，接收 key 返回 value
            cache_size: 缓存大小
            ttl_seconds: 缓存 TTL
        """
        self._loader = loader
        self._cache = LRUCache[K, V](max_size=cache_size, ttl_seconds=ttl_seconds)

    def get(self, key: K) -> V:
        """获取值（自动加载）"""
        return self._cache.get_or_load(key, lambda: self._loader(key))

    def preload(self, keys: list) -> None:
        """预加载多个键"""
        for key in keys:
            if not self._cache.contains(key):
                value = self._loader(key)
                self._cache.put(key, value)

    def invalidate(self, key: K) -> None:
        """使缓存失效"""
        self._cache.remove(key)

    def clear(self) -> None:
        """清空缓存"""
        self._cache.clear()

    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        return self._cache.get_stats()
