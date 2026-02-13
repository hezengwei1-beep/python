"""文件夹数据模型"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List
import uuid

# 导入领域枚举（FolderType 用于类型转换，FOLDER_TYPES 向后兼容导出）
from ..domain.enums import FolderType, FOLDER_TYPES  # noqa: F401


@dataclass
class Folder:
    """文件夹模型类"""
    
    folder_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    parent_id: Optional[str] = None
    path: str = ""
    folder_type: str = "custom"
    icon: str = "folder"
    color: Optional[str] = None
    
    email_count: int = 0
    unread_count: int = 0
    
    sort_order: int = 0
    is_system: bool = False
    is_hidden: bool = False
    is_expanded: bool = True
    
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    children: List['Folder'] = field(default_factory=list, repr=False)
    
    def __str__(self) -> str:
        return f"[{self.folder_id}] {self.name}"
    
    def __repr__(self) -> str:
        return f"Folder(id={self.folder_id}, name='{self.name}', type='{self.folder_type}')"
    
    @property
    def full_path(self) -> str:
        """获取完整路径"""
        if self.parent_id:
            return f"{self.parent_id}/{self.name}"
        return self.name
    
    @property
    def display_name(self) -> str:
        """获取显示名称"""
        if self.is_system:
            # 使用枚举获取显示名称
            folder_type = FolderType.from_string(self.folder_type)
            return folder_type.display_name
        return self.name

    @property
    def folder_type_enum(self) -> FolderType:
        """获取文件夹类型枚举"""
        return FolderType.from_string(self.folder_type)
    
    @property
    def is_root(self) -> bool:
        """是否为根文件夹"""
        return self.parent_id is None
    
    @property
    def has_children(self) -> bool:
        """是否有子文件夹"""
        return len(self.children) > 0
    
    def add_child(self, folder: 'Folder') -> None:
        """添加子文件夹"""
        folder.parent_id = self.folder_id
        if folder not in self.children:
            self.children.append(folder)
    
    def remove_child(self, folder_id: str) -> bool:
        """移除子文件夹"""
        for i, child in enumerate(self.children):
            if child.folder_id == folder_id:
                self.children.pop(i)
                return True
        return False
    
    def get_child(self, folder_id: str) -> Optional['Folder']:
        """获取子文件夹"""
        for child in self.children:
            if child.folder_id == folder_id:
                return child
            result = child.get_child(folder_id)
            if result:
                return result
        return None
    
    def get_all_children(self) -> List['Folder']:
        """获取所有子文件夹（递归）"""
        result = []
        for child in self.children:
            result.append(child)
            result.extend(child.get_all_children())
        return result
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            'folder_id': self.folder_id,
            'name': self.name,
            'parent_id': self.parent_id,
            'path': self.path,
            'folder_type': self.folder_type,
            'icon': self.icon,
            'color': self.color,
            'email_count': self.email_count,
            'unread_count': self.unread_count,
            'sort_order': self.sort_order,
            'is_system': self.is_system,
            'is_hidden': self.is_hidden,
            'is_expanded': self.is_expanded,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'children': [child.to_dict() for child in self.children],
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Folder':
        """从字典创建实例"""
        from datetime import datetime
        
        created_at = datetime.now()
        updated_at = datetime.now()
        
        if data.get('created_at'):
            created_at = datetime.fromisoformat(data['created_at'])
        if data.get('updated_at'):
            updated_at = datetime.fromisoformat(data['updated_at'])
        
        folder = cls(
            folder_id=data.get('folder_id', str(uuid.uuid4())),
            name=data.get('name', ''),
            parent_id=data.get('parent_id'),
            path=data.get('path', ''),
            folder_type=data.get('folder_type', 'custom'),
            icon=data.get('icon', 'folder'),
            color=data.get('color'),
            email_count=data.get('email_count', 0),
            unread_count=data.get('unread_count', 0),
            sort_order=data.get('sort_order', 0),
            is_system=data.get('is_system', False),
            is_hidden=data.get('is_hidden', False),
            is_expanded=data.get('is_expanded', True),
            created_at=created_at,
            updated_at=updated_at,
        )
        
        if 'children' in data:
            for child_data in data['children']:
                folder.add_child(cls.from_dict(child_data))
        
        return folder


# 向后兼容：FOLDER_TYPES 现在从 domain.enums 导入
# 原有代码可继续使用 from ..models.folder import FOLDER_TYPES
