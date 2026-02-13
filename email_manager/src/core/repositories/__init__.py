"""仓储层 - 数据访问抽象"""

from .email_repository import EmailRepository
from .rule_repository import RuleRepository

__all__ = [
    'EmailRepository',
    'RuleRepository',
]
