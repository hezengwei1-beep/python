"""日志工具"""

import logging
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional
from logging.handlers import RotatingFileHandler
from .config import Config


class Logger:
    """日志管理类"""
    
    _instance: Optional['Logger'] = None
    _logger: Optional[logging.Logger] = None
    
    def __new__(cls) -> 'Logger':
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._logger is None:
            self._setup_logger()
    
    def _setup_logger(self) -> None:
        """设置日志记录器"""
        config = Config()
        log_level = getattr(logging, config.get('logging.level', 'INFO'))
        log_file = str(config.log_file)
        
        self._logger = logging.getLogger('EmailManager')
        self._logger.setLevel(log_level)
        
        self._logger.handlers.clear()
        
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=config.get('logging.max_file_size', 10485760),
            backupCount=config.get('logging.backup_count', 5),
            encoding='utf-8'
        )
        file_handler.setFormatter(formatter)
        file_handler.setLevel(log_level)
        
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        console_handler.setLevel(log_level)
        
        self._logger.addHandler(file_handler)
        self._logger.addHandler(console_handler)
    
    @property
    def logger(self) -> logging.Logger:
        """获取logger实例"""
        return self._logger
    
    def debug(self, message: str, *args, **kwargs) -> None:
        """记录调试日志"""
        self._logger.debug(message, *args, **kwargs)
    
    def info(self, message: str, *args, **kwargs) -> None:
        """记录信息日志"""
        self._logger.info(message, *args, **kwargs)
    
    def warning(self, message: str, *args, **kwargs) -> None:
        """记录警告日志"""
        self._logger.warning(message, *args, **kwargs)
    
    def error(self, message: str, *args, **kwargs) -> None:
        """记录错误日志"""
        self._logger.error(message, *args, **kwargs)
    
    def critical(self, message: str, *args, **kwargs) -> None:
        """记录严重错误日志"""
        self._logger.critical(message, *args, **kwargs)
    
    def exception(self, message: str, *args, **kwargs) -> None:
        """记录异常日志"""
        self._logger.exception(message, *args, **kwargs)
    
    def log_performance(self, operation: str, duration: float) -> None:
        """记录性能日志"""
        self._logger.info(f"性能 - {operation}: {duration:.3f}秒")
    
    def set_level(self, level: str) -> None:
        """设置日志级别"""
        self._logger.setLevel(getattr(logging, level.upper()))
    
    def get_log_files(self) -> list:
        """获取日志文件列表"""
        log_dir = self._logger.handlers[0].baseFilename
        if log_dir:
            log_path = Path(log_dir)
            return list(log_path.parent.glob(f"{log_path.stem}*"))
        return []
