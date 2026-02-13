"""文件夹管理模块"""

import json
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any, TYPE_CHECKING

from ..models.folder import Folder
from ..domain.enums import FolderType, SYSTEM_FOLDERS
from ..utils.config import Config
from ..utils.logger import Logger
from ..utils.validators import validate_folder_name

if TYPE_CHECKING:
    from ..interfaces.protocols import ILogger, IConfig
    from .email_client import EmailManager


class FolderManager:
    """文件夹管理类

    支持依赖注入：可通过构造函数注入 config 和 logger。
    使用 setter 注入 email_manager 以打破循环依赖。
    """

    def __init__(
        self,
        config: Optional['IConfig'] = None,
        logger: Optional['ILogger'] = None
    ):
        """初始化文件夹管理器

        Args:
            config: 可选的配置对象，不提供则使用默认 Config
            logger: 可选的日志记录器，不提供则使用默认 Logger
        """
        self.config = config or Config()
        self.logger = logger or Logger()
        self._folders: Dict[str, Folder] = {}
        self._folder_order: List[str] = []
        self._email_manager: Optional['EmailManager'] = None  # 延迟注入
        self._load_folders()

    def set_email_manager(self, manager: 'EmailManager') -> None:
        """设置 EmailManager 引用（打破循环依赖）

        Args:
            manager: EmailManager 实例
        """
        self._email_manager = manager
    
    def _get_folders_file(self) -> Path:
        """获取文件夹存储文件"""
        return self.config.cache_directory / "folders.json"
    
    def _load_folders(self) -> None:
        """加载文件夹"""
        folders_file = self._get_folders_file()
        
        if folders_file.exists():
            try:
                with open(folders_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                    self._folder_order = data.get('order', [])
                    
                    for folder_data in data.get('folders', []):
                        folder = Folder.from_dict(folder_data)
                        self._folders[folder.folder_id] = folder
                        
                self.logger.info(f"加载了 {len(self._folders)} 个文件夹")
            except Exception as e:
                self.logger.error(f"加载文件夹失败: {e}")
                self._create_default_folders()
        else:
            self._create_default_folders()
    
    def _create_default_folders(self) -> None:
        """创建默认文件夹"""
        self._folders = {}
        self._folder_order = []

        # 使用枚举创建系统文件夹
        for i, ft in enumerate(SYSTEM_FOLDERS):
            folder = Folder(
                name=ft.value,
                folder_type=ft.value,
                icon=ft.icon,
                is_system=True,
                sort_order=i
            )
            self._folders[folder.folder_id] = folder
            self._folder_order.append(folder.folder_id)

        self._save_folders()
        self.logger.info("已创建默认文件夹")
    
    def _save_folders(self) -> None:
        """保存文件夹"""
        folders_file = self._get_folders_file()
        
        try:
            folders_file.parent.mkdir(parents=True, exist_ok=True)
            
            data = {
                'folders': [folder.to_dict() for folder in self._folders.values()],
                'order': self._folder_order
            }
            
            with open(folders_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            self.logger.debug("文件夹已保存")
        except Exception as e:
            self.logger.error(f"保存文件夹失败: {e}")
    
    def get_all_folders(self) -> List[Folder]:
        """获取所有文件夹"""
        folders = list(self._folders.values())
        folders.sort(key=lambda f: f.sort_order)
        return folders
    
    def get_folder(self, folder_id: str) -> Optional[Folder]:
        """获取文件夹"""
        return self._folders.get(folder_id)
    
    def get_folder_by_name(self, name: str) -> Optional[Folder]:
        """根据名称获取文件夹"""
        for folder in self._folders.values():
            if folder.name == name:
                return folder
        return None
    
    def get_system_folders(self) -> List[Folder]:
        """获取系统文件夹"""
        return [f for f in self._folders.values() if f.is_system]
    
    def get_custom_folders(self) -> List[Folder]:
        """获取自定义文件夹"""
        return [f for f in self._folders.values() if not f.is_system]
    
    @validate_folder_name('name', allow_system=False)
    def create_folder(self, name: str, parent_id: Optional[str] = None,
                     folder_type: str = 'custom', icon: str = 'folder') -> Folder:
        """创建文件夹"""
        if self.get_folder_by_name(name):
            raise ValueError(f"文件夹已存在: {name}")
        
        folder = Folder(
            name=name,
            parent_id=parent_id,
            folder_type=folder_type,
            icon=icon,
            is_system=False
        )
        
        self._folders[folder.folder_id] = folder
        self._folder_order.append(folder.folder_id)
        
        self._save_folders()
        self.logger.info(f"创建文件夹成功: {name}")
        
        return folder
    
    @validate_folder_name('new_name', allow_system=False)
    def rename_folder(self, folder_id: str, new_name: str) -> bool:
        """重命名文件夹"""
        folder = self._folders.get(folder_id)
        if not folder:
            self.logger.warning(f"文件夹不存在: {folder_id}")
            return False
        
        if folder.is_system:
            self.logger.warning("无法重命名系统文件夹")
            return False
        
        if self.get_folder_by_name(new_name):
            self.logger.warning(f"文件夹名称已存在: {new_name}")
            return False
        
        old_name = folder.name
        folder.name = new_name
        folder.updated_at = datetime.now()
        
        self._save_folders()
        self.logger.info(f"文件夹已重命名: {old_name} -> {new_name}")
        
        return True
    
    def delete_folder(self, folder_id: str, move_to: Optional[str] = None) -> bool:
        """删除文件夹"""
        folder = self._folders.get(folder_id)
        if not folder:
            self.logger.warning(f"文件夹不存在: {folder_id}")
            return False
        
        if folder.is_system:
            self.logger.warning("无法删除系统文件夹")
            return False
        
        target_folder = move_to or FolderType.TRASH.value
        if target_folder:
            target = self.get_folder_by_name(target_folder)
            if not target:
                target_folder = FolderType.TRASH.value
        
        self._move_folder_emails(folder_id, target_folder)
        
        for child_id in self._folder_order[:]:
            if self._folders[child_id].parent_id == folder_id:
                self.delete_folder(child_id, target_folder)
        
        self._folder_order.remove(folder_id)
        del self._folders[folder_id]
        
        self._save_folders()
        self.logger.info(f"文件夹已删除: {folder.name}")
        
        return True
    
    def _move_folder_emails(self, folder_id: str, target_folder: str) -> None:
        """移动文件夹中的邮件（使用注入的 manager）

        Args:
            folder_id: 源文件夹 ID
            target_folder: 目标文件夹名称

        Raises:
            RuntimeError: 如果 EmailManager 未注入
        """
        folder = self._folders.get(folder_id)
        if not folder:
            return

        if self._email_manager is None:
            self.logger.warning("EmailManager 未注入，无法移动邮件")
            return

        # 使用注入的 manager 而非创建新实例
        emails = list(self._email_manager._email_cache.values())
        for email in emails:
            if email.folder_name == folder.name:
                email.folder_name = target_folder

        self._email_manager._save_cache()
    
    def move_folder(self, folder_id: str, new_parent_id: Optional[str]) -> bool:
        """移动文件夹"""
        folder = self._folders.get(folder_id)
        if not folder:
            self.logger.warning(f"文件夹不存在: {folder_id}")
            return False
        
        if folder.is_system:
            self.logger.warning("无法移动系统文件夹")
            return False
        
        if new_parent_id:
            parent = self._folders.get(new_parent_id)
            if not parent:
                self.logger.warning(f"父文件夹不存在: {new_parent_id}")
                return False
            
            if folder_id == new_parent_id:
                self.logger.warning("文件夹不能成为自己的子文件夹")
                return False
            
            if folder_id in self._get_child_folder_ids(new_parent_id):
                self.logger.warning("不能将文件夹移动到其子文件夹下")
                return False
        
        old_parent_id = folder.parent_id
        folder.parent_id = new_parent_id
        folder.updated_at = datetime.now()
        
        self._save_folders()
        self.logger.info(f"文件夹已移动: {old_parent_id} -> {new_parent_id}")
        
        return True
    
    def _get_child_folder_ids(self, folder_id: str) -> List[str]:
        """获取子文件夹ID列表"""
        child_ids = []
        for fid in self._folder_order:
            folder = self._folders[fid]
            if folder.parent_id == folder_id:
                child_ids.append(fid)
                child_ids.extend(self._get_child_folder_ids(fid))
        return child_ids
    
    def get_folder_tree(self) -> List[Folder]:
        """获取文件夹树结构"""
        folders = self.get_all_folders()
        
        root_folders = [f for f in folders if f.parent_id is None]
        
        def build_tree(parent_folder: Folder) -> Folder:
            children = [f for f in folders if f.parent_id == parent_folder.folder_id]
            children.sort(key=lambda c: c.sort_order)
            parent_folder.children = [build_tree(c) for c in children]
            return parent_folder
        
        for folder in root_folders:
            folder.children = [build_tree(c) for c in 
                             [f for f in folders if f.parent_id == folder.folder_id]]
        
        return root_folders
    
    def update_folder_order(self, folder_ids: List[str]) -> bool:
        """更新文件夹排序"""
        if len(folder_ids) != len(self._folder_order):
            self.logger.warning("文件夹数量不匹配")
            return False
        
        if not all(fid in self._folder_order for fid in folder_ids):
            self.logger.warning("包含无效的文件夹ID")
            return False
        
        self._folder_order = folder_ids
        
        for i, folder_id in enumerate(folder_ids):
            if folder_id in self._folders:
                self._folders[folder_id].sort_order = i
        
        self._save_folders()
        self.logger.info("文件夹排序已更新")
        
        return True
    
    def set_folder_color(self, folder_id: str, color: Optional[str]) -> bool:
        """设置文件夹颜色"""
        folder = self._folders.get(folder_id)
        if not folder:
            return False
        
        folder.color = color
        folder.updated_at = datetime.now()
        self._save_folders()
        
        return True
    
    def hide_folder(self, folder_id: str, hidden: bool = True) -> bool:
        """隐藏/显示文件夹"""
        folder = self._folders.get(folder_id)
        if not folder:
            return False
        
        folder.is_hidden = hidden
        folder.updated_at = datetime.now()
        self._save_folders()
        
        return True
    
    def get_folder_stats(self) -> Dict[str, Any]:
        """获取文件夹统计信息"""
        folders = list(self._folders.values())
        
        stats = {
            'total_count': len(folders),
            'system_count': sum(1 for f in folders if f.is_system),
            'custom_count': sum(1 for f in folders if not f.is_system),
            'hidden_count': sum(1 for f in folders if f.is_hidden),
            'with_children': sum(1 for f in folders if f.has_children),
            'total_emails': sum(f.email_count for f in folders),
            'total_unread': sum(f.unread_count for f in folders),
            'by_type': {},
        }
        
        for folder in folders:
            folder_type = folder.folder_type
            if folder_type not in stats['by_type']:
                stats['by_type'][folder_type] = 0
            stats['by_type'][folder_type] += 1
        
        return stats
    
    def search_folders(self, keyword: str) -> List[Folder]:
        """搜索文件夹"""
        keyword = keyword.lower()
        
        return [f for f in self._folders.values() 
                if keyword in f.name.lower()]
    
    def export_folders(self, output_path: Optional[str] = None) -> str:
        """导出文件夹结构"""
        if output_path is None:
            output_path = str(self.config.cache_directory / "folders_export.json")
        
        folders = self.get_folder_tree()
        
        data = {
            'export_time': datetime.now().isoformat(),
            'folders': [f.to_dict() for f in folders],
            'stats': self.get_folder_stats()
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        self.logger.info(f"文件夹已导出: {output_path}")
        return output_path
    
    def import_folders(self, input_path: str, merge: bool = True) -> int:
        """导入文件夹结构"""
        with open(input_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if 'folders' not in data:
            self.logger.error("无效的导入文件格式")
            return 0
        
        imported_count = 0
        
        for folder_data in data['folders']:
            folder = Folder.from_dict(folder_data)
            
            if merge:
                existing = self.get_folder_by_name(folder.name)
                if existing:
                    continue
            
            self._folders[folder.folder_id] = folder
            self._folder_order.append(folder.folder_id)
            imported_count += 1
        
        self._save_folders()
        self.logger.info(f"导入了 {imported_count} 个文件夹")
        
        return imported_count
    
    def refresh_folders(self) -> None:
        """刷新文件夹"""
        self._load_folders()
        self.logger.info("文件夹已刷新")
