"""邮件仓储实现

封装 IndexedEmailCache，提供统一的数据访问层。
为 CQRS 模式做准备，分离查询和命令操作。
"""

from datetime import datetime
from typing import Optional, List, Tuple, TYPE_CHECKING

from ...models.email import Email
from ...domain.enums import FolderType

if TYPE_CHECKING:
    from ...interfaces.protocols import IEmailCache, ILogger


class EmailRepository:
    """邮件仓储实现

    封装邮件缓存，提供统一的 CRUD 接口。

    特性：
        - 查询方法（Query）：只读操作
        - 命令方法（Command）：写入操作
        - 自动触发缓存更新

    Example:
        cache = IndexedEmailCache()
        logger = Logger()
        repo = EmailRepository(cache, logger)

        # 查询
        email = repo.get_by_id("email-123")
        emails, total = repo.get_by_folder("inbox", page=1, size=25)

        # 命令
        repo.save(email)
        repo.move("email-123", "archive")
        repo.mark_read("email-123", True)
    """

    def __init__(self, cache: 'IEmailCache', logger: 'ILogger'):
        """初始化邮件仓储

        Args:
            cache: 邮件缓存实例
            logger: 日志记录器
        """
        self._cache = cache
        self._logger = logger

    # ==================== 查询方法 ====================

    def get_by_id(self, email_id: str) -> Optional[Email]:
        """根据 ID 获取邮件

        Args:
            email_id: 邮件唯一标识

        Returns:
            邮件对象，不存在返回 None
        """
        return self._cache.get(email_id)

    def get_by_folder(
        self, folder: str, page: int = 1, size: int = 25
    ) -> Tuple[List[Email], int]:
        """按文件夹分页获取邮件

        Args:
            folder: 文件夹名称
            page: 页码（从 1 开始）
            size: 每页数量

        Returns:
            (邮件列表, 总数) 元组
        """
        return self._cache.get_by_folder_paginated(folder, page, size)

    def search(
        self,
        keyword: str = "",
        folder: Optional[str] = None,
        sender: Optional[str] = None,
        is_read: Optional[bool] = None,
        is_starred: Optional[bool] = None,
        date_from: Optional[datetime] = None,
        date_to: Optional[datetime] = None,
        **filters
    ) -> List[Email]:
        """组合条件搜索邮件

        Args:
            keyword: 搜索关键词
            folder: 限定文件夹
            sender: 限定发件人
            is_read: 已读状态过滤
            is_starred: 星标状态过滤
            date_from: 开始日期
            date_to: 结束日期
            **filters: 其他过滤条件

        Returns:
            匹配的邮件列表
        """
        return self._cache.search(
            keyword=keyword,
            folder=folder,
            sender=sender,
            is_read=is_read,
            is_starred=is_starred,
            date_from=date_from,
            date_to=date_to,
            **filters
        )

    def get_unread_count(self, folder: Optional[str] = None) -> int:
        """获取未读邮件数量

        Args:
            folder: 限定文件夹，None 表示全部

        Returns:
            未读邮件数量
        """
        return self._cache.get_unread_count(folder)

    def get_all(self) -> List[Email]:
        """获取所有邮件

        Returns:
            所有邮件列表
        """
        return self._cache.get_all()

    def get_starred(self) -> List[Email]:
        """获取所有星标邮件

        Returns:
            星标邮件列表
        """
        return self._cache.get_starred()

    def get_important(self) -> List[Email]:
        """获取所有重要邮件

        Returns:
            重要邮件列表
        """
        return self._cache.get_important()

    def get_unread(self) -> List[Email]:
        """获取所有未读邮件

        Returns:
            未读邮件列表
        """
        return self._cache.get_unread()

    def exists(self, email_id: str) -> bool:
        """检查邮件是否存在

        Args:
            email_id: 邮件 ID

        Returns:
            是否存在
        """
        return self._cache.contains(email_id)

    def count(self) -> int:
        """获取邮件总数

        Returns:
            邮件总数
        """
        return self._cache.get_count()

    # ==================== 命令方法 ====================

    def save(self, email: Email) -> None:
        """保存邮件（新增或更新）

        Args:
            email: 要保存的邮件对象
        """
        if self._cache.contains(email.email_id):
            self._cache.update(email)
            self._logger.debug(f"更新邮件: {email.email_id}")
        else:
            self._cache.add(email)
            self._logger.debug(f"新增邮件: {email.email_id}")

    def save_batch(self, emails: List[Email]) -> int:
        """批量保存邮件

        Args:
            emails: 邮件列表

        Returns:
            成功保存的数量
        """
        count = self._cache.add_batch(emails)
        self._logger.debug(f"批量保存邮件: {count} 封")
        return count

    def delete(self, email_id: str, permanent: bool = False) -> bool:
        """删除邮件

        Args:
            email_id: 邮件 ID
            permanent: 是否永久删除（True 则直接删除，False 则移到废纸篓）

        Returns:
            操作是否成功
        """
        if permanent:
            result = self._cache.remove(email_id)
            if result:
                self._logger.debug(f"永久删除邮件: {email_id}")
            return result

        email = self._cache.get(email_id)
        if email:
            email.folder_name = FolderType.TRASH.value
            email.updated_at = datetime.now()
            self._cache.update(email)
            self._logger.debug(f"移动邮件到废纸篓: {email_id}")
            return True
        return False

    def move(self, email_id: str, folder: str) -> bool:
        """移动邮件到指定文件夹

        Args:
            email_id: 邮件 ID
            folder: 目标文件夹

        Returns:
            操作是否成功
        """
        email = self._cache.get(email_id)
        if email:
            old_folder = email.folder_name
            email.folder_name = folder
            email.updated_at = datetime.now()
            self._cache.update(email)
            self._logger.debug(f"移动邮件: {email_id} ({old_folder} -> {folder})")
            return True
        return False

    def mark_read(self, email_id: str, read: bool = True) -> bool:
        """标记邮件已读/未读状态

        Args:
            email_id: 邮件 ID
            read: True 标记已读，False 标记未读

        Returns:
            操作是否成功
        """
        email = self._cache.get(email_id)
        if email:
            email.is_read = read
            email.updated_at = datetime.now()
            self._cache.update(email)
            self._logger.debug(f"标记邮件{'已读' if read else '未读'}: {email_id}")
            return True
        return False

    def mark_starred(self, email_id: str, starred: bool = True) -> bool:
        """标记邮件星标状态

        Args:
            email_id: 邮件 ID
            starred: True 添加星标，False 移除星标

        Returns:
            操作是否成功
        """
        email = self._cache.get(email_id)
        if email:
            email.is_starred = starred
            email.updated_at = datetime.now()
            self._cache.update(email)
            self._logger.debug(f"{'添加' if starred else '移除'}星标: {email_id}")
            return True
        return False

    def mark_important(self, email_id: str, important: bool = True) -> bool:
        """标记邮件重要状态

        Args:
            email_id: 邮件 ID
            important: True 标记重要，False 取消重要

        Returns:
            操作是否成功
        """
        email = self._cache.get(email_id)
        if email:
            email.is_important = important
            email.updated_at = datetime.now()
            self._cache.update(email)
            self._logger.debug(f"{'标记' if important else '取消'}重要: {email_id}")
            return True
        return False

    # ==================== 辅助方法 ====================

    def clear(self) -> None:
        """清空所有邮件"""
        self._cache.clear()
        self._logger.info("仓储已清空")

    def rebuild_indexes(self) -> None:
        """重建索引"""
        self._cache.rebuild_indexes()
        self._logger.info("索引已重建")

    def get_stats(self) -> dict:
        """获取仓储统计信息

        Returns:
            统计信息字典
        """
        return self._cache.get_stats()
