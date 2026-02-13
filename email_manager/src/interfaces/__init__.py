"""接口层 - Protocol 定义和仓储接口"""

from .protocols import ILogger, IConfig, IEmailCache
from .repositories import IEmailRepository

__all__ = [
    'ILogger',
    'IConfig',
    'IEmailCache',
    'IEmailRepository',
]
