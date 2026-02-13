"""
领域枚举定义

提供类型安全的枚举常量，替代硬编码字符串。
"""

from enum import Enum, auto
from typing import Dict, Any, List


class FolderType(Enum):
    """文件夹类型枚举"""
    INBOX = "inbox"
    SENT = "sent"
    DRAFTS = "drafts"
    TRASH = "trash"
    SPAM = "spam"
    STARRED = "starred"
    IMPORTANT = "important"
    ALL = "all"
    CUSTOM = "custom"

    @property
    def display_name(self) -> str:
        """获取中文显示名称"""
        names = {
            FolderType.INBOX: '收件箱',
            FolderType.SENT: '已发送',
            FolderType.DRAFTS: '草稿箱',
            FolderType.TRASH: '废纸篓',
            FolderType.SPAM: '垃圾邮件',
            FolderType.STARRED: '星标邮件',
            FolderType.IMPORTANT: '重要邮件',
            FolderType.ALL: '所有邮件',
            FolderType.CUSTOM: '自定义文件夹',
        }
        return names.get(self, self.value)

    @property
    def icon(self) -> str:
        """获取图标名称"""
        icons = {
            FolderType.INBOX: 'inbox',
            FolderType.SENT: 'send',
            FolderType.DRAFTS: 'edit',
            FolderType.TRASH: 'trash',
            FolderType.SPAM: 'warning',
            FolderType.STARRED: 'star',
            FolderType.IMPORTANT: 'flag',
            FolderType.ALL: 'mail',
            FolderType.CUSTOM: 'folder',
        }
        return icons.get(self, 'folder')

    @property
    def is_system(self) -> bool:
        """是否为系统文件夹"""
        return self != FolderType.CUSTOM

    @classmethod
    def from_string(cls, value: str) -> 'FolderType':
        """从字符串创建枚举（向后兼容）"""
        if not value:
            return cls.CUSTOM
        try:
            return cls(value.lower())
        except ValueError:
            return cls.CUSTOM


class ExportFormat(Enum):
    """导出格式枚举"""
    CSV = "csv"
    JSON = "json"
    TXT = "txt"

    @property
    def extension(self) -> str:
        """获取文件扩展名"""
        return f".{self.value}"

    @property
    def mime_type(self) -> str:
        """获取MIME类型"""
        mime_types = {
            ExportFormat.CSV: 'text/csv',
            ExportFormat.JSON: 'application/json',
            ExportFormat.TXT: 'text/plain',
        }
        return mime_types[self]

    @classmethod
    def from_string(cls, value: str) -> 'ExportFormat':
        """从字符串创建枚举（向后兼容）"""
        try:
            return cls(value.lower())
        except ValueError:
            return cls.CSV  # 默认 CSV


class EmailStatus(Enum):
    """邮件状态枚举"""
    UNREAD = auto()
    READ = auto()
    STARRED = auto()
    IMPORTANT = auto()
    DELETED = auto()


# 向后兼容：保留 FOLDER_TYPES 字典格式
FOLDER_TYPES: Dict[str, Dict[str, Any]] = {
    ft.value: {
        'name': ft.display_name,
        'icon': ft.icon,
        'is_system': ft.is_system
    }
    for ft in FolderType
}


# 系统文件夹列表（用于替换重复定义）
SYSTEM_FOLDERS: List[FolderType] = [
    FolderType.INBOX,
    FolderType.SENT,
    FolderType.DRAFTS,
    FolderType.TRASH,
    FolderType.SPAM,
]


# 默认文件夹
DEFAULT_FOLDER = FolderType.INBOX
