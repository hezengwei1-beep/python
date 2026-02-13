"""
自定义异常类定义

提供结构化的异常层次，便于错误处理和日志记录。
"""

from typing import Optional, Any, Dict


class EmailError(Exception):
    """邮件操作基础异常"""

    def __init__(self, message: str, code: Optional[str] = None,
                 details: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.message = message
        self.code = code or "EMAIL_ERROR"
        self.details = details or {}

    def __str__(self) -> str:
        return f"[{self.code}] {self.message}"

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典（便于日志记录和API响应）"""
        return {
            "code": self.code,
            "message": self.message,
            "details": self.details
        }


class EmailNotFoundError(EmailError):
    """邮件未找到异常"""

    def __init__(self, email_id: str, message: Optional[str] = None):
        super().__init__(
            message or f"邮件不存在: {email_id}",
            code="EMAIL_NOT_FOUND",
            details={"email_id": email_id}
        )
        self.email_id = email_id


class FolderNotFoundError(EmailError):
    """文件夹未找到异常"""

    def __init__(self, folder_id: Optional[str] = None,
                 folder_name: Optional[str] = None,
                 message: Optional[str] = None):
        identifier = folder_id or folder_name or "unknown"
        super().__init__(
            message or f"文件夹不存在: {identifier}",
            code="FOLDER_NOT_FOUND",
            details={"folder_id": folder_id, "folder_name": folder_name}
        )
        self.folder_id = folder_id
        self.folder_name = folder_name


class FolderExistsError(EmailError):
    """文件夹已存在异常"""

    def __init__(self, folder_name: str, message: Optional[str] = None):
        super().__init__(
            message or f"文件夹已存在: {folder_name}",
            code="FOLDER_EXISTS",
            details={"folder_name": folder_name}
        )
        self.folder_name = folder_name


class SystemFolderError(EmailError):
    """系统文件夹操作异常"""

    def __init__(self, operation: str, folder_name: str,
                 message: Optional[str] = None):
        super().__init__(
            message or f"无法{operation}系统文件夹: {folder_name}",
            code="SYSTEM_FOLDER_ERROR",
            details={"operation": operation, "folder_name": folder_name}
        )
        self.operation = operation
        self.folder_name = folder_name


class ValidationError(EmailError):
    """验证错误异常"""

    def __init__(self, field: str, value: Any, reason: str,
                 message: Optional[str] = None):
        super().__init__(
            message or f"验证失败 [{field}]: {reason}",
            code="VALIDATION_ERROR",
            details={"field": field, "value": str(value)[:100], "reason": reason}
        )
        self.field = field
        self.value = value
        self.reason = reason


class ExportError(EmailError):
    """导出错误异常"""

    def __init__(self, format: str, reason: str,
                 message: Optional[str] = None):
        super().__init__(
            message or f"导出失败 [{format}]: {reason}",
            code="EXPORT_ERROR",
            details={"format": format, "reason": reason}
        )
        self.format = format
        self.reason = reason


class StorageConnectionError(EmailError):
    """存储连接错误异常"""

    def __init__(self, target: str, reason: str,
                 message: Optional[str] = None):
        super().__init__(
            message or f"连接失败 [{target}]: {reason}",
            code="CONNECTION_ERROR",
            details={"target": target, "reason": reason}
        )
        self.target = target
        self.reason = reason


class CacheError(EmailError):
    """缓存错误异常"""

    def __init__(self, operation: str, reason: str,
                 message: Optional[str] = None):
        super().__init__(
            message or f"缓存{operation}失败: {reason}",
            code="CACHE_ERROR",
            details={"operation": operation, "reason": reason}
        )
        self.operation = operation
        self.reason = reason


class SearchError(EmailError):
    """搜索错误异常"""

    def __init__(self, query: str, reason: str,
                 message: Optional[str] = None):
        super().__init__(
            message or f"搜索失败: {reason}",
            code="SEARCH_ERROR",
            details={"query": query[:100], "reason": reason}
        )
        self.query = query
        self.reason = reason
