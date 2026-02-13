"""Protocol 接口定义

定义核心服务的接口契约，使用 typing.Protocol 实现结构化子类型。
支持运行时检查 (runtime_checkable)，便于验证实现是否符合接口。
"""

from typing import Protocol, Optional, Any, List, Dict, Tuple, runtime_checkable
from pathlib import Path
from datetime import datetime

# 前向引用，避免循环导入
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..models.email import Email


@runtime_checkable
class ILogger(Protocol):
    """日志接口

    定义日志记录的标准方法，支持不同日志级别。
    实现类应支持：debug, info, warning, error 四个级别。
    """

    def debug(self, message: str) -> None:
        """记录调试信息"""
        ...

    def info(self, message: str) -> None:
        """记录一般信息"""
        ...

    def warning(self, message: str) -> None:
        """记录警告信息"""
        ...

    def error(self, message: str) -> None:
        """记录错误信息"""
        ...


@runtime_checkable
class IConfig(Protocol):
    """配置接口

    定义配置管理的标准属性和方法。
    实现类应提供目录路径和键值配置访问。
    """

    @property
    def cache_directory(self) -> Path:
        """缓存目录路径"""
        ...

    @property
    def data_directory(self) -> Path:
        """数据目录路径"""
        ...

    @property
    def export_directory(self) -> Path:
        """导出目录路径"""
        ...

    def get(self, key: str, default: Any = None) -> Any:
        """获取配置值"""
        ...

    def ensure_directories(self) -> None:
        """确保所有必要目录存在"""
        ...


@runtime_checkable
class IEmailCache(Protocol):
    """邮件缓存接口

    定义邮件缓存的标准 CRUD 和查询方法。
    实现类应提供高效的索引查询能力。
    """

    def add(self, email: 'Email') -> None:
        """添加邮件到缓存"""
        ...

    def get(self, email_id: str) -> Optional['Email']:
        """根据 ID 获取邮件"""
        ...

    def remove(self, email_id: str) -> bool:
        """移除邮件"""
        ...

    def update(self, email: 'Email') -> bool:
        """更新邮件"""
        ...

    def contains(self, email_id: str) -> bool:
        """检查邮件是否存在"""
        ...

    def get_count(self) -> int:
        """获取邮件总数"""
        ...

    def get_by_folder(self, folder_name: str) -> List['Email']:
        """按文件夹获取邮件"""
        ...

    def get_by_folder_paginated(
        self, folder_name: str, page: int = 1, page_size: int = 25
    ) -> Tuple[List['Email'], int]:
        """按文件夹分页获取邮件"""
        ...

    def get_all(self) -> List['Email']:
        """获取所有邮件"""
        ...

    def get_by_sender(self, sender_email: str) -> List['Email']:
        """按发件人获取邮件"""
        ...

    def get_unread(self) -> List['Email']:
        """获取未读邮件"""
        ...

    def get_starred(self) -> List['Email']:
        """获取星标邮件"""
        ...

    def get_important(self) -> List['Email']:
        """获取重要邮件"""
        ...

    def get_unread_count(self, folder: Optional[str] = None) -> int:
        """获取未读邮件数量"""
        ...

    def search(
        self,
        keyword: str,
        folder: Optional[str] = None,
        sender: Optional[str] = None,
        is_read: Optional[bool] = None,
        is_starred: Optional[bool] = None,
        is_important: Optional[bool] = None,
        has_attachments: Optional[bool] = None,
        date_from: Optional[datetime] = None,
        date_to: Optional[datetime] = None
    ) -> List['Email']:
        """组合条件搜索邮件"""
        ...

    def search_keywords(
        self, keywords: List[str], match_all: bool = False
    ) -> List['Email']:
        """关键词搜索"""
        ...

    def add_batch(self, emails: List['Email']) -> int:
        """批量添加邮件"""
        ...

    def clear(self) -> None:
        """清空缓存"""
        ...

    def to_dict(self) -> Dict[str, Any]:
        """序列化为字典"""
        ...

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'IEmailCache':
        """从字典反序列化"""
        ...

    def get_stats(self) -> Dict[str, Any]:
        """获取缓存统计信息"""
        ...

    def rebuild_indexes(self) -> None:
        """重建索引"""
        ...
