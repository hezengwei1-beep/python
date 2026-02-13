from .email_client import EmailManager
from .folder_manager import FolderManager
from .email_search import EmailSearch
from .email_analytics import EmailAnalytics
from .indexed_cache import IndexedEmailCache
from .batch_operations import BatchOperations, DeferredSaver
from .rule_engine import RuleEngine
from .preset_categories import PresetCategoryManager
from .rule_parser import RuleDSLParser, RuleDSLError
from .auto_organizer import AutoOrganizer

__all__ = [
    'EmailManager',
    'FolderManager',
    'EmailSearch',
    'EmailAnalytics',
    'IndexedEmailCache',
    'BatchOperations',
    'DeferredSaver',
    # 自动分类
    'RuleEngine',
    'PresetCategoryManager',
    'RuleDSLParser',
    'RuleDSLError',
    'AutoOrganizer',
]
