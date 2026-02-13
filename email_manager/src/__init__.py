"""网易邮箱大师邮件管理工具"""

__version__ = "1.0.0"
__author__ = "Email Manager Team"

from .core import EmailManager, FolderManager, EmailSearch, EmailAnalytics
from .models import Email, Folder
from .utils import Config, Logger, Helpers
from .ui import ConsoleUI

__all__ = [
    'EmailManager',
    'FolderManager', 
    'EmailSearch',
    'EmailAnalytics',
    'Email',
    'Folder',
    'Config',
    'Logger',
    'Helpers',
    'ConsoleUI',
    '__version__'
]
