"""
输入验证装饰器和函数

提供参数验证功能，增强安全性和代码健壮性。
"""

import re
import functools
import inspect
from typing import Optional, Callable, Any, TypeVar, Tuple

from ..domain.exceptions import ValidationError
from ..domain.result import Result


# 常量定义
EMAIL_ID_PATTERN = re.compile(r'^[a-zA-Z0-9_\-]+$')
FOLDER_NAME_PATTERN = re.compile(r'^[^<>:"/\\|?*\x00-\x1f]+$')
MAX_SEARCH_QUERY_LENGTH = 500
MAX_FOLDER_NAME_LENGTH = 255
MIN_FOLDER_NAME_LENGTH = 1

# 保留的文件夹名称（系统文件夹）
RESERVED_FOLDER_NAMES = frozenset([
    'inbox', 'sent', 'drafts', 'trash', 'spam',
    'starred', 'important', 'all'
])

# 危险的路径字符
DANGEROUS_PATH_PATTERNS = ['..', '/', '\\', '\x00', '~']


class ValidationRules:
    """验证规则集合"""

    @staticmethod
    def is_valid_email_id(email_id: Any) -> bool:
        """验证邮件ID格式"""
        if not email_id or not isinstance(email_id, str):
            return False
        if len(email_id) > 128:
            return False
        return bool(EMAIL_ID_PATTERN.match(email_id))

    @staticmethod
    def is_valid_folder_name(folder_name: Any,
                             allow_system: bool = True) -> Tuple[bool, str]:
        """
        验证文件夹名称

        Args:
            folder_name: 文件夹名称
            allow_system: 是否允许系统文件夹名称

        Returns:
            (是否有效, 错误原因)
        """
        if not folder_name or not isinstance(folder_name, str):
            return False, "文件夹名称不能为空"

        folder_name = folder_name.strip()

        if len(folder_name) < MIN_FOLDER_NAME_LENGTH:
            return False, f"文件夹名称至少{MIN_FOLDER_NAME_LENGTH}个字符"

        if len(folder_name) > MAX_FOLDER_NAME_LENGTH:
            return False, f"文件夹名称不能超过{MAX_FOLDER_NAME_LENGTH}个字符"

        # 检查危险字符（防止路径遍历）
        for pattern in DANGEROUS_PATH_PATTERNS:
            if pattern in folder_name:
                return False, f"文件夹名称包含非法字符: '{pattern}'"

        if not FOLDER_NAME_PATTERN.match(folder_name):
            return False, "文件夹名称包含非法字符"

        if not allow_system and folder_name.lower() in RESERVED_FOLDER_NAMES:
            return False, f"'{folder_name}' 是保留的系统文件夹名称"

        return True, ""

    @staticmethod
    def is_valid_search_query(query: Any) -> Tuple[bool, str]:
        """
        验证搜索查询

        Returns:
            (是否有效, 错误原因)
        """
        if query is None:
            return True, ""  # None 是有效的（表示无搜索条件）

        if not isinstance(query, str):
            return False, "搜索查询必须是字符串"

        if len(query) > MAX_SEARCH_QUERY_LENGTH:
            return False, f"搜索查询不能超过{MAX_SEARCH_QUERY_LENGTH}个字符"

        return True, ""

    @staticmethod
    def is_valid_page(page: Any) -> Tuple[bool, str]:
        """验证页码"""
        if not isinstance(page, int):
            return False, "页码必须是整数"
        if page < 1:
            return False, "页码必须大于0"
        return True, ""

    @staticmethod
    def is_valid_page_size(page_size: Any, max_size: int = 1000) -> Tuple[bool, str]:
        """验证每页数量"""
        if not isinstance(page_size, int):
            return False, "每页数量必须是整数"
        if page_size < 1:
            return False, "每页数量必须大于0"
        if page_size > max_size:
            return False, f"每页数量不能超过{max_size}"
        return True, ""


F = TypeVar('F', bound=Callable[..., Any])


def _get_param_value(func: Callable, param_name: str, args: tuple, kwargs: dict) -> Any:
    """从函数参数中获取指定参数的值"""
    # 先从 kwargs 中获取
    if param_name in kwargs:
        return kwargs[param_name]

    # 从位置参数获取
    sig = inspect.signature(func)
    params = list(sig.parameters.keys())
    if param_name in params:
        idx = params.index(param_name)
        if idx < len(args):
            return args[idx]

    return None


def validate_email_id(param_name: str = 'email_id',
                      use_result: bool = False) -> Callable[[F], F]:
    """
    验证邮件ID参数的装饰器

    Args:
        param_name: 参数名称
        use_result: 是否返回Result类型（而非抛出异常）

    使用示例:
        @validate_email_id('email_id')
        def get_email(self, email_id: str) -> Optional[Email]:
            ...
    """
    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            email_id = _get_param_value(func, param_name, args, kwargs)

            if not ValidationRules.is_valid_email_id(email_id):
                error = ValidationError(
                    field=param_name,
                    value=email_id,
                    reason="无效的邮件ID格式"
                )
                if use_result:
                    return Result.fail(str(error), error)
                raise error

            return func(*args, **kwargs)
        return wrapper  # type: ignore
    return decorator


def validate_folder_name(param_name: str = 'folder_name',
                         allow_system: bool = True,
                         use_result: bool = False,
                         optional: bool = False) -> Callable[[F], F]:
    """
    验证文件夹名称参数的装饰器

    Args:
        param_name: 参数名称
        allow_system: 是否允许系统文件夹名称
        use_result: 是否返回Result类型
        optional: 参数是否可选（None时跳过验证）
    """
    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            folder_name = _get_param_value(func, param_name, args, kwargs)

            # 如果参数可选且为 None，跳过验证
            if optional and folder_name is None:
                return func(*args, **kwargs)

            is_valid, reason = ValidationRules.is_valid_folder_name(
                folder_name, allow_system
            )
            if not is_valid:
                error = ValidationError(
                    field=param_name,
                    value=folder_name,
                    reason=reason
                )
                if use_result:
                    return Result.fail(str(error), error)
                raise error

            return func(*args, **kwargs)
        return wrapper  # type: ignore
    return decorator


def validate_search_query(param_name: str = 'keyword',
                          use_result: bool = False) -> Callable[[F], F]:
    """验证搜索查询参数的装饰器"""
    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            query = _get_param_value(func, param_name, args, kwargs)

            is_valid, reason = ValidationRules.is_valid_search_query(query)
            if not is_valid:
                error = ValidationError(
                    field=param_name,
                    value=query,
                    reason=reason
                )
                if use_result:
                    return Result.fail(str(error), error)
                raise error

            return func(*args, **kwargs)
        return wrapper  # type: ignore
    return decorator


def validate_pagination(page_param: str = 'page',
                        size_param: str = 'page_size',
                        max_size: int = 1000) -> Callable[[F], F]:
    """验证分页参数的装饰器"""
    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            page = _get_param_value(func, page_param, args, kwargs)
            page_size = _get_param_value(func, size_param, args, kwargs)

            # 验证页码（如果提供）
            if page is not None:
                is_valid, reason = ValidationRules.is_valid_page(page)
                if not is_valid:
                    raise ValidationError(field=page_param, value=page, reason=reason)

            # 验证每页数量（如果提供）
            if page_size is not None:
                is_valid, reason = ValidationRules.is_valid_page_size(page_size, max_size)
                if not is_valid:
                    raise ValidationError(field=size_param, value=page_size, reason=reason)

            return func(*args, **kwargs)
        return wrapper  # type: ignore
    return decorator


# 便捷函数（不使用装饰器时）
def ensure_valid_email_id(email_id: str) -> str:
    """确保邮件ID有效，无效则抛出异常"""
    if not ValidationRules.is_valid_email_id(email_id):
        raise ValidationError(
            field="email_id",
            value=email_id,
            reason="无效的邮件ID格式"
        )
    return email_id


def ensure_valid_folder_name(folder_name: str,
                             allow_system: bool = True) -> str:
    """确保文件夹名称有效，无效则抛出异常"""
    is_valid, reason = ValidationRules.is_valid_folder_name(folder_name, allow_system)
    if not is_valid:
        raise ValidationError(
            field="folder_name",
            value=folder_name,
            reason=reason
        )
    return folder_name


def ensure_valid_search_query(query: str) -> str:
    """确保搜索查询有效，无效则抛出异常"""
    is_valid, reason = ValidationRules.is_valid_search_query(query)
    if not is_valid:
        raise ValidationError(
            field="query",
            value=query,
            reason=reason
        )
    return query
