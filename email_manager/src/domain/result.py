"""
Result 类型定义 - 统一错误处理

提供函数式的错误处理机制，避免异常传播带来的复杂性。
"""

from dataclasses import dataclass
from typing import TypeVar, Generic, Optional, Callable, Union

T = TypeVar('T')
U = TypeVar('U')


@dataclass(frozen=True)
class Result(Generic[T]):
    """
    Result 类型，用于统一处理成功/失败结果

    使用示例:
        # 返回成功结果
        return Result.ok(email)

        # 返回失败结果
        return Result.fail("邮件不存在", EmailNotFoundError("id-123"))

        # 使用结果
        result = email_manager.get_email("id-123")
        if result.is_ok:
            print(result.value.subject)
        else:
            print(result.error_message)

        # 向后兼容的布尔判断
        if result:
            print("成功")
    """
    _value: Optional[T] = None
    _error: Optional[Exception] = None
    _error_message: Optional[str] = None

    @property
    def is_ok(self) -> bool:
        """是否成功"""
        return self._error is None

    @property
    def is_fail(self) -> bool:
        """是否失败"""
        return self._error is not None

    @property
    def value(self) -> T:
        """获取成功值（失败时抛出异常）"""
        if self._error is not None:
            raise self._error
        return self._value  # type: ignore

    @property
    def value_or_none(self) -> Optional[T]:
        """获取成功值或None"""
        return self._value if self.is_ok else None

    @property
    def error(self) -> Optional[Exception]:
        """获取错误"""
        return self._error

    @property
    def error_message(self) -> str:
        """获取错误消息"""
        if self._error_message:
            return self._error_message
        if self._error:
            return str(self._error)
        return ""

    def value_or(self, default: T) -> T:
        """获取成功值或默认值"""
        return self._value if self.is_ok else default  # type: ignore

    def map(self, func: Callable[[T], U]) -> 'Result[U]':
        """映射成功值"""
        if self.is_ok:
            try:
                return Result.ok(func(self._value))  # type: ignore
            except Exception as e:
                return Result.fail(str(e), e)
        return Result(_error=self._error, _error_message=self._error_message)

    def flat_map(self, func: Callable[[T], 'Result[U]']) -> 'Result[U]':
        """扁平映射"""
        if self.is_ok:
            return func(self._value)  # type: ignore
        return Result(_error=self._error, _error_message=self._error_message)

    def on_success(self, func: Callable[[T], None]) -> 'Result[T]':
        """成功时执行回调"""
        if self.is_ok:
            func(self._value)  # type: ignore
        return self

    def on_failure(self, func: Callable[[Exception], None]) -> 'Result[T]':
        """失败时执行回调"""
        if self.is_fail and self._error:
            func(self._error)
        return self

    def recover(self, func: Callable[[Exception], T]) -> 'Result[T]':
        """失败时恢复"""
        if self.is_fail and self._error:
            try:
                return Result.ok(func(self._error))
            except Exception as e:
                return Result.fail(str(e), e)
        return self

    @classmethod
    def ok(cls, value: T) -> 'Result[T]':
        """创建成功结果"""
        return cls(_value=value)

    @classmethod
    def fail(cls, message: str, error: Optional[Exception] = None) -> 'Result[T]':
        """创建失败结果"""
        if error is None:
            from .exceptions import EmailError
            error = EmailError(message)
        return cls(_error=error, _error_message=message)

    @classmethod
    def from_optional(cls, value: Optional[T], error_message: str) -> 'Result[T]':
        """从可选值创建Result"""
        if value is not None:
            return cls.ok(value)
        return cls.fail(error_message)

    @classmethod
    def try_execute(cls, func: Callable[[], T], error_message: str = "操作失败") -> 'Result[T]':
        """尝试执行函数，捕获异常"""
        try:
            return cls.ok(func())
        except Exception as e:
            return cls.fail(f"{error_message}: {e}", e)

    # 向后兼容：支持布尔转换
    def __bool__(self) -> bool:
        """支持 if result: 语法，向后兼容"""
        return self.is_ok

    def __repr__(self) -> str:
        if self.is_ok:
            return f"Result.ok({self._value!r})"
        return f"Result.fail({self._error_message!r})"
