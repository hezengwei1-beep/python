"""
领域层模块导出

提供枚举、Result类型和自定义异常的统一导出。
"""

from .enums import (
    FolderType,
    ExportFormat,
    EmailStatus,
    FOLDER_TYPES,
    SYSTEM_FOLDERS,
    DEFAULT_FOLDER,
)
from .result import Result
from .exceptions import (
    EmailError,
    EmailNotFoundError,
    FolderNotFoundError,
    FolderExistsError,
    SystemFolderError,
    ValidationError,
    ExportError,
    StorageConnectionError,
    CacheError,
    SearchError,
)
from .classification import (
    RuleConditionType,
    RuleActionType,
    ConditionOperator,
    PresetCategory,
    RuleCondition,
    RuleAction,
    ClassificationRule,
    ClassificationResult,
)

__all__ = [
    # 枚举
    'FolderType',
    'ExportFormat',
    'EmailStatus',
    'FOLDER_TYPES',
    'SYSTEM_FOLDERS',
    'DEFAULT_FOLDER',
    # Result
    'Result',
    # 异常
    'EmailError',
    'EmailNotFoundError',
    'FolderNotFoundError',
    'FolderExistsError',
    'SystemFolderError',
    'ValidationError',
    'ExportError',
    'StorageConnectionError',
    'CacheError',
    'SearchError',
    # 分类
    'RuleConditionType',
    'RuleActionType',
    'ConditionOperator',
    'PresetCategory',
    'RuleCondition',
    'RuleAction',
    'ClassificationRule',
    'ClassificationResult',
]
