"""配置管理工具"""

import os
from pathlib import Path
from typing import Any, Dict, Optional
import yaml


class Config:
    """配置管理类"""
    
    _instance: Optional['Config'] = None
    _config: Dict[str, Any] = {}
    _config_path: Path = Path("config.yaml")
    
    def __new__(cls) -> 'Config':
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._config:
            self.load()
    
    @classmethod
    def set_config_path(cls, path: str) -> None:
        """设置配置文件路径"""
        cls._config_path = Path(path)
    
    def load(self, path: Optional[str] = None) -> bool:
        """加载配置文件"""
        if path:
            self._config_path = Path(path)
        
        try:
            if self._config_path.exists():
                with open(self._config_path, 'r', encoding='utf-8') as f:
                    self._config = yaml.safe_load(f) or {}
                return True
            else:
                self._create_default_config()
                return True
        except Exception as e:
            print(f"加载配置文件失败: {e}")
            self._create_default_config()
            return False
    
    def _create_default_config(self) -> None:
        """创建默认配置"""
        self._config = {
            'email_client': {
                'data_directory': '~/Library/Application Support/MailMaster',
                'cache_enabled': True,
                'cache_directory': './data/emails',
                'cache_expire_time': 3600,
            },
            'folders': {
                'default_folder': 'inbox',
                'auto_sync': True,
                'sync_interval': 300,
                'ignored_folders': ['垃圾邮件', '废纸篓', '草稿箱'],
            },
            'search': {
                'max_results': 1000,
                'default_page_size': 50,
                'timeout': 30,
                'case_sensitive': False,
            },
            'display': {
                'page_size': 25,
                'date_format': '%Y-%m-%d %H:%M',
                'show_preview': True,
                'preview_length': 100,
            },
            'logging': {
                'level': 'INFO',
                'file': './logs/email_manager.log',
                'max_file_size': 10485760,
                'backup_count': 5,
            },
            'export': {
                'export_directory': './exports',
                'default_format': 'csv',
                'encoding': 'utf-8',
            },
            'ui': {
                'theme': 'auto',
                'language': 'zh',
                'colors': True,
            },
        }
        self.save()
    
    def save(self, path: Optional[str] = None) -> bool:
        """保存配置文件"""
        if path:
            self._config_path = Path(path)
        
        try:
            with open(self._config_path, 'w', encoding='utf-8') as f:
                yaml.dump(self._config, f, default_flow_style=False, allow_unicode=True)
            return True
        except Exception as e:
            print(f"保存配置文件失败: {e}")
            return False
    
    def get(self, key: str, default: Any = None) -> Any:
        """获取配置值"""
        keys = key.split('.')
        value = self._config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
            
            if value is None:
                return default
        
        return value
    
    def set(self, key: str, value: Any) -> None:
        """设置配置值"""
        keys = key.split('.')
        config = self._config
        
        for i, k in enumerate(keys[:-1]):
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
    
    def get_section(self, section: str) -> Dict[str, Any]:
        """获取配置节"""
        return self._config.get(section, {})
    
    def update_section(self, section: str, values: Dict[str, Any]) -> None:
        """更新配置节"""
        if section not in self._config:
            self._config[section] = {}
        self._config[section].update(values)
    
    def reload(self) -> bool:
        """重新加载配置"""
        self._config = {}
        return self.load()
    
    @property
    def data_directory(self) -> Path:
        """获取数据目录路径"""
        path = self.get('email_client.data_directory', '~/Library/Application Support/MailMaster')
        return Path(path).expanduser()
    
    @property
    def cache_directory(self) -> Path:
        """获取缓存目录路径"""
        path = self.get('email_client.cache_directory', './data/emails')
        return Path(path).expanduser()
    
    @property
    def log_file(self) -> Path:
        """获取日志文件路径"""
        path = self.get('logging.file', './logs/email_manager.log')
        return Path(path).expanduser()
    
    @property
    def export_directory(self) -> Path:
        """获取导出目录路径"""
        path = self.get('export.export_directory', './exports')
        return Path(path).expanduser()
    
    def ensure_directories(self) -> None:
        """确保必要的目录存在"""
        self.cache_directory.mkdir(parents=True, exist_ok=True)
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        self.export_directory.mkdir(parents=True, exist_ok=True)
