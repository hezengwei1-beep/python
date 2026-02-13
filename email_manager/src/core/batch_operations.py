"""批量操作模块"""

import atexit
from datetime import datetime
from threading import Timer, Lock
from typing import Optional, List, Callable, Dict, Any, TYPE_CHECKING

from ..models.email import Email
from ..domain.enums import FolderType
from ..utils.logger import Logger

if TYPE_CHECKING:
    from ..interfaces.protocols import ILogger, IEmailCache


class DeferredSaver:
    """延迟保存器

    实现防抖（debounce）机制，多次快速操作只触发一次保存。
    确保程序退出时强制保存。
    """

    def __init__(self, save_func: Callable[[], None],
                 delay_ms: int = 500,
                 max_delay_ms: int = 5000):
        """初始化延迟保存器

        Args:
            save_func: 保存函数
            delay_ms: 延迟时间（毫秒）
            max_delay_ms: 最大延迟时间（毫秒），超过后强制保存
        """
        self._save_func = save_func
        self._delay_ms = delay_ms
        self._max_delay_ms = max_delay_ms

        self._timer: Optional[Timer] = None
        self._first_change_time: Optional[datetime] = None
        self._pending_changes = 0
        self._lock = Lock()
        self._is_saving = False

        # 注册退出处理
        atexit.register(self.flush)

    def schedule_save(self) -> None:
        """调度保存"""
        with self._lock:
            self._pending_changes += 1
            now = datetime.now()

            # 记录第一次变更时间
            if self._first_change_time is None:
                self._first_change_time = now

            # 检查是否超过最大延迟
            if self._first_change_time:
                elapsed = (now - self._first_change_time).total_seconds() * 1000
                if elapsed >= self._max_delay_ms:
                    self._do_save()
                    return

            # 取消现有定时器
            if self._timer is not None:
                self._timer.cancel()

            # 创建新定时器
            self._timer = Timer(self._delay_ms / 1000, self._do_save)
            self._timer.daemon = True
            self._timer.start()

    def _do_save(self) -> None:
        """执行保存"""
        with self._lock:
            if self._is_saving or self._pending_changes == 0:
                return

            self._is_saving = True
            self._timer = None
            self._first_change_time = None
            changes = self._pending_changes
            self._pending_changes = 0

        try:
            self._save_func()
        finally:
            with self._lock:
                self._is_saving = False

    def flush(self) -> None:
        """立即保存（用于程序退出）"""
        with self._lock:
            if self._timer is not None:
                self._timer.cancel()
                self._timer = None

        self._do_save()

    def get_pending_count(self) -> int:
        """获取待保存的变更数"""
        with self._lock:
            return self._pending_changes


class BatchOperations:
    """批量操作支持

    提供高效的批量邮件操作，特性：
    - 批量操作共享一次保存
    - 延迟保存（防抖）
    - 操作统计

    支持依赖注入：可通过构造函数注入 cache 和 logger。
    """

    def __init__(
        self,
        cache: 'IEmailCache',
        save_func: Callable[[], None],
        logger: Optional['ILogger'] = None
    ):
        """初始化批量操作

        Args:
            cache: 邮件缓存实例（实现 IEmailCache 接口）
            save_func: 保存函数
            logger: 可选的日志记录器，不提供则使用默认 Logger
        """
        self._cache = cache
        self._saver = DeferredSaver(save_func)
        self.logger = logger or Logger()

        # 操作统计
        self._stats = {
            'mark_read_count': 0,
            'mark_unread_count': 0,
            'star_count': 0,
            'unstar_count': 0,
            'move_count': 0,
            'delete_count': 0,
            'batch_operations': 0
        }

    def mark_as_read(self, email_id: str) -> bool:
        """标记单封邮件为已读"""
        return self.mark_as_read_batch([email_id]) == 1

    def mark_as_read_batch(self, email_ids: List[str]) -> int:
        """批量标记已读

        Args:
            email_ids: 邮件 ID 列表

        Returns:
            成功标记的数量
        """
        count = 0
        for email_id in email_ids:
            email = self._cache.get(email_id)
            if email and not email.is_read:
                email.is_read = True
                email.updated_at = datetime.now()
                self._cache.update(email)
                count += 1

        if count > 0:
            self._saver.schedule_save()
            self._stats['mark_read_count'] += count
            self._stats['batch_operations'] += 1
            self.logger.debug(f"批量标记已读: {count} 封")

        return count

    def mark_as_unread(self, email_id: str) -> bool:
        """标记单封邮件为未读"""
        return self.mark_as_unread_batch([email_id]) == 1

    def mark_as_unread_batch(self, email_ids: List[str]) -> int:
        """批量标记未读

        Args:
            email_ids: 邮件 ID 列表

        Returns:
            成功标记的数量
        """
        count = 0
        for email_id in email_ids:
            email = self._cache.get(email_id)
            if email and email.is_read:
                email.is_read = False
                email.updated_at = datetime.now()
                self._cache.update(email)
                count += 1

        if count > 0:
            self._saver.schedule_save()
            self._stats['mark_unread_count'] += count
            self._stats['batch_operations'] += 1
            self.logger.debug(f"批量标记未读: {count} 封")

        return count

    def toggle_star(self, email_id: str) -> bool:
        """切换单封邮件星标"""
        email = self._cache.get(email_id)
        if not email:
            return False

        email.is_starred = not email.is_starred
        email.updated_at = datetime.now()
        self._cache.update(email)
        self._saver.schedule_save()

        if email.is_starred:
            self._stats['star_count'] += 1
        else:
            self._stats['unstar_count'] += 1

        return True

    def star_batch(self, email_ids: List[str], starred: bool = True) -> int:
        """批量设置星标

        Args:
            email_ids: 邮件 ID 列表
            starred: True=添加星标, False=取消星标

        Returns:
            成功操作的数量
        """
        count = 0
        for email_id in email_ids:
            email = self._cache.get(email_id)
            if email and email.is_starred != starred:
                email.is_starred = starred
                email.updated_at = datetime.now()
                self._cache.update(email)
                count += 1

        if count > 0:
            self._saver.schedule_save()
            if starred:
                self._stats['star_count'] += count
            else:
                self._stats['unstar_count'] += count
            self._stats['batch_operations'] += 1
            self.logger.debug(f"批量{'添加' if starred else '取消'}星标: {count} 封")

        return count

    def toggle_important(self, email_id: str) -> bool:
        """切换单封邮件重要标记"""
        email = self._cache.get(email_id)
        if not email:
            return False

        email.is_important = not email.is_important
        email.updated_at = datetime.now()
        self._cache.update(email)
        self._saver.schedule_save()
        return True

    def important_batch(self, email_ids: List[str], important: bool = True) -> int:
        """批量设置重要标记

        Args:
            email_ids: 邮件 ID 列表
            important: True=标记重要, False=取消重要

        Returns:
            成功操作的数量
        """
        count = 0
        for email_id in email_ids:
            email = self._cache.get(email_id)
            if email and email.is_important != important:
                email.is_important = important
                email.updated_at = datetime.now()
                self._cache.update(email)
                count += 1

        if count > 0:
            self._saver.schedule_save()
            self._stats['batch_operations'] += 1
            self.logger.debug(f"批量{'标记' if important else '取消'}重要: {count} 封")

        return count

    def move_email(self, email_id: str, target_folder: str) -> bool:
        """移动单封邮件"""
        return self.move_emails_batch([email_id], target_folder) == 1

    def move_emails_batch(self, email_ids: List[str], target_folder: str) -> int:
        """批量移动邮件

        Args:
            email_ids: 邮件 ID 列表
            target_folder: 目标文件夹

        Returns:
            成功移动的数量
        """
        count = 0
        for email_id in email_ids:
            email = self._cache.get(email_id)
            if email and email.folder_name != target_folder:
                email.folder_name = target_folder
                email.updated_at = datetime.now()
                self._cache.update(email)
                count += 1

        if count > 0:
            self._saver.schedule_save()
            self._stats['move_count'] += count
            self._stats['batch_operations'] += 1
            self.logger.debug(f"批量移动到 {target_folder}: {count} 封")

        return count

    def delete_email(self, email_id: str, permanent: bool = False) -> bool:
        """删除单封邮件"""
        return self.delete_batch([email_id], permanent) == 1

    def delete_batch(self, email_ids: List[str], permanent: bool = False) -> int:
        """批量删除邮件

        Args:
            email_ids: 邮件 ID 列表
            permanent: True=永久删除, False=移动到废纸篓

        Returns:
            成功删除的数量
        """
        count = 0
        for email_id in email_ids:
            email = self._cache.get(email_id)
            if not email:
                continue

            if permanent:
                self._cache.remove(email_id)
                count += 1
            else:
                if email.folder_name != FolderType.TRASH.value:
                    email.folder_name = FolderType.TRASH.value
                    email.updated_at = datetime.now()
                    self._cache.update(email)
                    count += 1

        if count > 0:
            self._saver.schedule_save()
            self._stats['delete_count'] += count
            self._stats['batch_operations'] += 1
            self.logger.debug(f"批量{'永久' if permanent else ''}删除: {count} 封")

        return count

    def empty_trash(self) -> int:
        """清空废纸篓

        Returns:
            删除的邮件数量
        """
        trash_emails = self._cache.get_by_folder(FolderType.TRASH.value)
        email_ids = [e.email_id for e in trash_emails]
        return self.delete_batch(email_ids, permanent=True)

    def flush(self) -> None:
        """立即保存所有待处理的变更"""
        self._saver.flush()

    def get_pending_changes(self) -> int:
        """获取待保存的变更数"""
        return self._saver.get_pending_count()

    def get_stats(self) -> Dict[str, Any]:
        """获取操作统计"""
        return {
            **self._stats,
            'pending_changes': self._saver.get_pending_count()
        }

    def reset_stats(self) -> None:
        """重置统计"""
        self._stats = {
            'mark_read_count': 0,
            'mark_unread_count': 0,
            'star_count': 0,
            'unstar_count': 0,
            'move_count': 0,
            'delete_count': 0,
            'batch_operations': 0
        }
