"""带索引的邮件缓存模块"""

import re
import bisect
from datetime import datetime
from typing import Optional, List, Dict, Set, Any, Callable, TYPE_CHECKING

from collections import defaultdict

from ..models.email import Email
from ..utils.logger import Logger

if TYPE_CHECKING:
    from ..interfaces.protocols import ILogger


class IndexedEmailCache:
    """带索引的邮件缓存

    提供 O(1) 或 O(log n) 的查询性能，支持：
    - email_id 直接查询
    - 发件人索引查询
    - 文件夹索引查询
    - 关键词倒排索引搜索
    - 布尔属性索引（未读、星标、重要）
    - 日期排序分页

    支持依赖注入：可通过构造函数注入 logger。
    """

    def __init__(self, logger: Optional['ILogger'] = None):
        """初始化索引缓存

        Args:
            logger: 可选的日志记录器，不提供则使用默认 Logger
        """
        self.logger = logger or Logger()

        # 主数据存储
        self._emails: Dict[str, Email] = {}

        # 倒排索引
        self._sender_index: Dict[str, Set[str]] = defaultdict(set)
        self._folder_index: Dict[str, Set[str]] = defaultdict(set)
        self._keyword_index: Dict[str, Set[str]] = defaultdict(set)

        # 布尔索引
        self._unread_ids: Set[str] = set()
        self._starred_ids: Set[str] = set()
        self._important_ids: Set[str] = set()
        self._has_attachments_ids: Set[str] = set()

        # 日期排序索引 (email_id, timestamp) 按时间戳排序
        self._date_sorted: List[tuple] = []

        # 索引统计
        self._stats = {
            'total_emails': 0,
            'index_rebuild_count': 0,
            'last_rebuild': None
        }

    # ==================== 核心 CRUD 操作 ====================

    def add(self, email: Email) -> None:
        """添加邮件到缓存"""
        if email.email_id in self._emails:
            self.update(email)
            return

        # 存储邮件并记录索引字段的当前值
        self._emails[email.email_id] = email
        self._index_email(email)
        # 记录当前索引值，用于后续更新时比较
        self._track_indexed_values(email)
        self._stats['total_emails'] = len(self._emails)

    def _track_indexed_values(self, email: Email) -> None:
        """记录邮件的索引字段值，用于更新时比较"""
        if not hasattr(self, '_indexed_values'):
            self._indexed_values = {}
        self._indexed_values[email.email_id] = {
            'folder_name': email.folder_name,
            'sender_email': email.sender_email,
            'is_read': email.is_read,
            'is_starred': email.is_starred,
            'is_important': email.is_important,
            'has_attachments': email.has_attachments,
        }

    def add_batch(self, emails: List[Email]) -> int:
        """批量添加邮件"""
        added = 0
        for email in emails:
            if email.email_id not in self._emails:
                self._emails[email.email_id] = email
                self._index_email(email)
                self._track_indexed_values(email)
                added += 1
            else:
                self._update_indexes(email)
                self._emails[email.email_id] = email

        self._stats['total_emails'] = len(self._emails)
        return added

    def get(self, email_id: str) -> Optional[Email]:
        """根据 ID 获取邮件 O(1)"""
        return self._emails.get(email_id)

    def remove(self, email_id: str) -> bool:
        """移除邮件"""
        email = self._emails.get(email_id)
        if not email:
            return False

        self._unindex_email(email)
        del self._emails[email_id]
        self._stats['total_emails'] = len(self._emails)
        return True

    def update(self, email: Email) -> bool:
        """更新邮件"""
        if email.email_id not in self._emails:
            self.add(email)
            return True

        # 获取之前记录的索引值
        old_values = getattr(self, '_indexed_values', {}).get(email.email_id, {})
        if not old_values:
            # 如果没有记录，使用完整的重建
            self._unindex_by_values(email.email_id, email)
            self._emails[email.email_id] = email
            self._index_email(email)
            self._track_indexed_values(email)
            return True

        # 增量更新索引
        eid = email.email_id

        # 更新文件夹索引
        old_folder = old_values.get('folder_name', '')
        if old_folder != email.folder_name:
            if old_folder:
                folder_lower = old_folder.lower()
                if folder_lower in self._folder_index:
                    self._folder_index[folder_lower].discard(eid)
            if email.folder_name:
                self._folder_index[email.folder_name.lower()].add(eid)

        # 更新发件人索引
        old_sender = old_values.get('sender_email', '')
        if old_sender != email.sender_email:
            if old_sender:
                sender_lower = old_sender.lower()
                if sender_lower in self._sender_index:
                    self._sender_index[sender_lower].discard(eid)
            if email.sender_email:
                self._sender_index[email.sender_email.lower()].add(eid)

        # 更新布尔索引
        if old_values.get('is_read') != email.is_read:
            if email.is_read:
                self._unread_ids.discard(eid)
            else:
                self._unread_ids.add(eid)

        if old_values.get('is_starred') != email.is_starred:
            if email.is_starred:
                self._starred_ids.add(eid)
            else:
                self._starred_ids.discard(eid)

        if old_values.get('is_important') != email.is_important:
            if email.is_important:
                self._important_ids.add(eid)
            else:
                self._important_ids.discard(eid)

        if old_values.get('has_attachments') != email.has_attachments:
            if email.has_attachments:
                self._has_attachments_ids.add(eid)
            else:
                self._has_attachments_ids.discard(eid)

        # 更新存储和记录
        self._emails[email.email_id] = email
        self._track_indexed_values(email)
        return True

    def _unindex_by_values(self, email_id: str, email: Email) -> None:
        """根据当前邮件值移除索引（用于没有记录值时的回退）"""
        if email.sender_email:
            sender_lower = email.sender_email.lower()
            if sender_lower in self._sender_index:
                self._sender_index[sender_lower].discard(email_id)

        if email.folder_name:
            folder_lower = email.folder_name.lower()
            if folder_lower in self._folder_index:
                self._folder_index[folder_lower].discard(email_id)

        self._unread_ids.discard(email_id)
        self._starred_ids.discard(email_id)
        self._important_ids.discard(email_id)
        self._has_attachments_ids.discard(email_id)

    def get_all(self) -> List[Email]:
        """获取所有邮件（按日期排序）"""
        # 注意：_date_sorted 格式为 (-timestamp, eid)
        return [self._emails[eid] for _, eid in self._date_sorted
                if eid in self._emails]

    def get_count(self) -> int:
        """获取邮件总数"""
        return len(self._emails)

    def clear(self) -> None:
        """清空缓存"""
        self._emails.clear()
        self._sender_index.clear()
        self._folder_index.clear()
        self._keyword_index.clear()
        self._unread_ids.clear()
        self._starred_ids.clear()
        self._important_ids.clear()
        self._has_attachments_ids.clear()
        self._date_sorted.clear()
        if hasattr(self, '_indexed_values'):
            self._indexed_values.clear()
        self._stats['total_emails'] = 0

    def contains(self, email_id: str) -> bool:
        """检查邮件是否存在"""
        return email_id in self._emails

    # ==================== 索引查询 ====================

    def get_by_sender(self, sender_email: str) -> List[Email]:
        """根据发件人查询 O(1)"""
        sender_lower = sender_email.lower()
        email_ids = self._sender_index.get(sender_lower, set())
        return [self._emails[eid] for eid in email_ids if eid in self._emails]

    def get_by_folder(self, folder_name: str) -> List[Email]:
        """根据文件夹查询 O(1)"""
        folder_lower = folder_name.lower()
        email_ids = self._folder_index.get(folder_lower, set())
        emails = [self._emails[eid] for eid in email_ids if eid in self._emails]
        # 按日期排序
        emails.sort(key=lambda e: e.received_date or datetime.min, reverse=True)
        return emails

    def get_by_folder_paginated(self, folder_name: str,
                                 page: int = 1,
                                 page_size: int = 25) -> tuple:
        """根据文件夹分页查询"""
        emails = self.get_by_folder(folder_name)
        total = len(emails)
        start = (page - 1) * page_size
        end = start + page_size
        return emails[start:end], total

    def search_keywords(self, keywords: List[str],
                        match_all: bool = True) -> List[Email]:
        """关键词搜索

        Args:
            keywords: 关键词列表
            match_all: True=AND逻辑(所有关键词), False=OR逻辑(任一关键词)

        Returns:
            匹配的邮件列表
        """
        if not keywords:
            return self.get_all()

        result_sets = []
        for keyword in keywords:
            keyword_lower = keyword.lower()
            matching_ids = set()

            # 在关键词索引中查找包含该词的所有邮件
            for indexed_word, email_ids in self._keyword_index.items():
                if keyword_lower in indexed_word:
                    matching_ids.update(email_ids)

            result_sets.append(matching_ids)

        if not result_sets:
            return []

        if match_all:
            # AND 逻辑：取交集
            final_ids = result_sets[0]
            for s in result_sets[1:]:
                final_ids = final_ids & s
        else:
            # OR 逻辑：取并集
            final_ids = set()
            for s in result_sets:
                final_ids.update(s)

        emails = [self._emails[eid] for eid in final_ids if eid in self._emails]
        emails.sort(key=lambda e: e.received_date or datetime.min, reverse=True)
        return emails

    def search(self, keyword: str,
               folder: Optional[str] = None,
               sender: Optional[str] = None,
               is_read: Optional[bool] = None,
               is_starred: Optional[bool] = None,
               is_important: Optional[bool] = None,
               has_attachments: Optional[bool] = None,
               date_from: Optional[datetime] = None,
               date_to: Optional[datetime] = None) -> List[Email]:
        """组合搜索

        使用索引快速缩小候选集，然后应用其他过滤条件
        """
        # 确定初始候选集
        candidates: Optional[Set[str]] = None

        # 使用文件夹索引
        if folder:
            folder_ids = self._folder_index.get(folder.lower(), set())
            candidates = folder_ids.copy()

        # 使用发件人索引
        if sender:
            sender_ids = self._sender_index.get(sender.lower(), set())
            if candidates is None:
                candidates = sender_ids.copy()
            else:
                candidates &= sender_ids

        # 使用布尔索引
        if is_read is not None:
            if is_read:
                read_ids = set(self._emails.keys()) - self._unread_ids
            else:
                read_ids = self._unread_ids.copy()
            if candidates is None:
                candidates = read_ids
            else:
                candidates &= read_ids

        if is_starred is not None:
            if is_starred:
                starred_ids = self._starred_ids.copy()
            else:
                starred_ids = set(self._emails.keys()) - self._starred_ids
            if candidates is None:
                candidates = starred_ids
            else:
                candidates &= starred_ids

        if is_important is not None:
            if is_important:
                important_ids = self._important_ids.copy()
            else:
                important_ids = set(self._emails.keys()) - self._important_ids
            if candidates is None:
                candidates = important_ids
            else:
                candidates &= important_ids

        if has_attachments is not None:
            if has_attachments:
                attachment_ids = self._has_attachments_ids.copy()
            else:
                attachment_ids = set(self._emails.keys()) - self._has_attachments_ids
            if candidates is None:
                candidates = attachment_ids
            else:
                candidates &= attachment_ids

        # 如果没有任何索引条件，使用全部邮件
        if candidates is None:
            candidates = set(self._emails.keys())

        # 关键词搜索（在候选集中进行）
        if keyword:
            keywords = self._tokenize(keyword)
            keyword_matches = set()
            for kw in keywords:
                for indexed_word, email_ids in self._keyword_index.items():
                    if kw in indexed_word:
                        keyword_matches.update(email_ids)
            candidates &= keyword_matches

        # 日期范围过滤
        result = []
        for eid in candidates:
            email = self._emails.get(eid)
            if not email:
                continue

            if date_from and email.received_date:
                if email.received_date < date_from:
                    continue

            if date_to and email.received_date:
                if email.received_date > date_to:
                    continue

            result.append(email)

        # 按日期排序
        result.sort(key=lambda e: e.received_date or datetime.min, reverse=True)
        return result

    def get_unread(self) -> List[Email]:
        """获取所有未读邮件 O(k)"""
        emails = [self._emails[eid] for eid in self._unread_ids
                  if eid in self._emails]
        emails.sort(key=lambda e: e.received_date or datetime.min, reverse=True)
        return emails

    def get_starred(self) -> List[Email]:
        """获取所有星标邮件 O(k)"""
        emails = [self._emails[eid] for eid in self._starred_ids
                  if eid in self._emails]
        emails.sort(key=lambda e: e.received_date or datetime.min, reverse=True)
        return emails

    def get_important(self) -> List[Email]:
        """获取所有重要邮件 O(k)"""
        emails = [self._emails[eid] for eid in self._important_ids
                  if eid in self._emails]
        emails.sort(key=lambda e: e.received_date or datetime.min, reverse=True)
        return emails

    def get_unread_count(self, folder: Optional[str] = None) -> int:
        """获取未读邮件数量"""
        if folder:
            folder_ids = self._folder_index.get(folder.lower(), set())
            return len(self._unread_ids & folder_ids)
        return len(self._unread_ids)

    # ==================== 索引维护 ====================

    def _index_email(self, email: Email) -> None:
        """为邮件建立索引"""
        eid = email.email_id

        # 发件人索引
        if email.sender_email:
            self._sender_index[email.sender_email.lower()].add(eid)

        # 文件夹索引
        if email.folder_name:
            self._folder_index[email.folder_name.lower()].add(eid)

        # 关键词索引（主题 + 发件人名 + 预览）
        text = f"{email.subject} {email.sender_name} {email.preview}"
        for word in self._tokenize(text):
            self._keyword_index[word].add(eid)

        # 布尔索引
        if not email.is_read:
            self._unread_ids.add(eid)
        if email.is_starred:
            self._starred_ids.add(eid)
        if email.is_important:
            self._important_ids.add(eid)
        if email.has_attachments:
            self._has_attachments_ids.add(eid)

        # 日期排序索引
        timestamp = email.received_date.timestamp() if email.received_date else 0
        # 使用负数实现降序（最新的在前）
        bisect.insort(self._date_sorted, (-timestamp, eid))

    def _unindex_email(self, email: Email) -> None:
        """移除邮件索引"""
        eid = email.email_id

        # 发件人索引
        if email.sender_email:
            sender_lower = email.sender_email.lower()
            if sender_lower in self._sender_index:
                self._sender_index[sender_lower].discard(eid)
                if not self._sender_index[sender_lower]:
                    del self._sender_index[sender_lower]

        # 文件夹索引
        if email.folder_name:
            folder_lower = email.folder_name.lower()
            if folder_lower in self._folder_index:
                self._folder_index[folder_lower].discard(eid)
                if not self._folder_index[folder_lower]:
                    del self._folder_index[folder_lower]

        # 关键词索引
        text = f"{email.subject} {email.sender_name} {email.preview}"
        for word in self._tokenize(text):
            if word in self._keyword_index:
                self._keyword_index[word].discard(eid)
                if not self._keyword_index[word]:
                    del self._keyword_index[word]

        # 布尔索引
        self._unread_ids.discard(eid)
        self._starred_ids.discard(eid)
        self._important_ids.discard(eid)
        self._has_attachments_ids.discard(eid)

        # 日期排序索引
        timestamp = email.received_date.timestamp() if email.received_date else 0
        try:
            self._date_sorted.remove((-timestamp, eid))
        except ValueError:
            pass

    def _update_indexes(self, new_email: Email) -> None:
        """更新邮件索引（仅更新变化的部分）"""
        old_email = self._emails.get(new_email.email_id)
        if not old_email:
            self._index_email(new_email)
            return

        eid = new_email.email_id

        # 更新文件夹索引
        if old_email.folder_name != new_email.folder_name:
            if old_email.folder_name:
                old_folder = old_email.folder_name.lower()
                if old_folder in self._folder_index:
                    self._folder_index[old_folder].discard(eid)
            if new_email.folder_name:
                self._folder_index[new_email.folder_name.lower()].add(eid)

        # 更新布尔索引
        if old_email.is_read != new_email.is_read:
            if new_email.is_read:
                self._unread_ids.discard(eid)
            else:
                self._unread_ids.add(eid)

        if old_email.is_starred != new_email.is_starred:
            if new_email.is_starred:
                self._starred_ids.add(eid)
            else:
                self._starred_ids.discard(eid)

        if old_email.is_important != new_email.is_important:
            if new_email.is_important:
                self._important_ids.add(eid)
            else:
                self._important_ids.discard(eid)

    def _tokenize(self, text: str) -> Set[str]:
        """分词

        支持：
        - 英文按空格/标点分词
        - 中文按字符分词（简单实现，可替换为 jieba）
        - 转小写
        - 过滤短词
        """
        if not text:
            return set()

        tokens = set()

        # 英文分词
        english_words = re.findall(r'[a-zA-Z0-9]+', text.lower())
        tokens.update(w for w in english_words if len(w) >= 2)

        # 中文分词（简单的连续中文字符提取）
        chinese_chars = re.findall(r'[\u4e00-\u9fff]+', text)
        for chars in chinese_chars:
            # 将连续中文拆分为单字和双字组合
            for i, char in enumerate(chars):
                tokens.add(char)
                if i + 1 < len(chars):
                    tokens.add(chars[i:i+2])  # 双字词

        return tokens

    def rebuild_indexes(self) -> None:
        """重建所有索引"""
        self.logger.info("开始重建索引...")

        # 清空所有索引
        self._sender_index.clear()
        self._folder_index.clear()
        self._keyword_index.clear()
        self._unread_ids.clear()
        self._starred_ids.clear()
        self._important_ids.clear()
        self._has_attachments_ids.clear()
        self._date_sorted.clear()
        if hasattr(self, '_indexed_values'):
            self._indexed_values.clear()
        else:
            self._indexed_values = {}

        # 重建
        for email in self._emails.values():
            self._index_email(email)
            self._track_indexed_values(email)

        self._stats['index_rebuild_count'] += 1
        self._stats['last_rebuild'] = datetime.now()

        self.logger.info(f"索引重建完成，共 {len(self._emails)} 封邮件")

    # ==================== 序列化 ====================

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典（用于持久化）"""
        return {
            'emails': [email.to_dict() for email in self._emails.values()],
            'stats': self._stats
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'IndexedEmailCache':
        """从字典创建实例"""
        cache = cls()

        emails_data = data.get('emails', [])
        for email_data in emails_data:
            email = Email.from_dict(email_data)
            cache.add(email)

        cache._stats = data.get('stats', cache._stats)
        return cache

    def get_stats(self) -> Dict[str, Any]:
        """获取缓存统计信息"""
        return {
            'total_emails': len(self._emails),
            'sender_index_size': len(self._sender_index),
            'folder_index_size': len(self._folder_index),
            'keyword_index_size': len(self._keyword_index),
            'unread_count': len(self._unread_ids),
            'starred_count': len(self._starred_ids),
            'important_count': len(self._important_ids),
            'has_attachments_count': len(self._has_attachments_ids),
            'index_rebuild_count': self._stats['index_rebuild_count'],
            'last_rebuild': self._stats['last_rebuild']
        }
