"""仓储接口定义

定义数据访问层的接口契约，为 CQRS 模式做准备。
仓储接口分离了查询（Query）和命令（Command）方法。
"""

from typing import Protocol, Optional, List, Tuple, runtime_checkable
from datetime import datetime

# 前向引用
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..models.email import Email


@runtime_checkable
class IEmailRepository(Protocol):
    """邮件仓储接口

    封装邮件的数据访问逻辑，提供统一的 CRUD 接口。
    支持 CQRS 模式的读写分离准备。

    查询方法（Query）:
        - get_by_id: 按 ID 获取
        - get_by_folder: 按文件夹获取（分页）
        - search: 组合条件搜索
        - get_unread_count: 获取未读数量

    命令方法（Command）:
        - save: 保存邮件
        - delete: 删除邮件
        - move: 移动邮件
        - mark_read: 标记已读/未读
    """

    # ==================== 查询方法 ====================

    def get_by_id(self, email_id: str) -> Optional['Email']:
        """根据 ID 获取邮件

        Args:
            email_id: 邮件唯一标识

        Returns:
            邮件对象，不存在返回 None
        """
        ...

    def get_by_folder(
        self, folder: str, page: int = 1, size: int = 25
    ) -> Tuple[List['Email'], int]:
        """按文件夹分页获取邮件

        Args:
            folder: 文件夹名称
            page: 页码（从 1 开始）
            size: 每页数量

        Returns:
            (邮件列表, 总数) 元组
        """
        ...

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
    ) -> List['Email']:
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
        ...

    def get_unread_count(self, folder: Optional[str] = None) -> int:
        """获取未读邮件数量

        Args:
            folder: 限定文件夹，None 表示全部

        Returns:
            未读邮件数量
        """
        ...

    def get_all(self) -> List['Email']:
        """获取所有邮件

        Returns:
            所有邮件列表
        """
        ...

    # ==================== 命令方法 ====================

    def save(self, email: 'Email') -> None:
        """保存邮件（新增或更新）

        Args:
            email: 要保存的邮件对象
        """
        ...

    def save_batch(self, emails: List['Email']) -> int:
        """批量保存邮件

        Args:
            emails: 邮件列表

        Returns:
            成功保存的数量
        """
        ...

    def delete(self, email_id: str, permanent: bool = False) -> bool:
        """删除邮件

        Args:
            email_id: 邮件 ID
            permanent: 是否永久删除（True 则直接删除，False 则移到废纸篓）

        Returns:
            操作是否成功
        """
        ...

    def move(self, email_id: str, folder: str) -> bool:
        """移动邮件到指定文件夹

        Args:
            email_id: 邮件 ID
            folder: 目标文件夹

        Returns:
            操作是否成功
        """
        ...

    def mark_read(self, email_id: str, read: bool = True) -> bool:
        """标记邮件已读/未读状态

        Args:
            email_id: 邮件 ID
            read: True 标记已读，False 标记未读

        Returns:
            操作是否成功
        """
        ...

    def mark_starred(self, email_id: str, starred: bool = True) -> bool:
        """标记邮件星标状态

        Args:
            email_id: 邮件 ID
            starred: True 添加星标，False 移除星标

        Returns:
            操作是否成功
        """
        ...

    def mark_important(self, email_id: str, important: bool = True) -> bool:
        """标记邮件重要状态

        Args:
            email_id: 邮件 ID
            important: True 标记重要，False 取消重要

        Returns:
            操作是否成功
        """
        ...
