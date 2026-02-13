"""依赖注入容器

提供简单但功能完整的依赖注入容器实现。

特性:
    - 单例和瞬态生命周期支持
    - 工厂函数注册
    - 类型安全的解析
    - 默认服务配置
    - 测试友好的重置机制

使用示例:
    # 注册服务
    Container.register(ILogger, lambda c: Logger(), singleton=True)

    # 解析服务
    logger = Container.resolve(ILogger)

    # 测试时重置
    Container.reset()
"""

from typing import Type, TypeVar, Dict, Any, Callable, Optional
from dataclasses import dataclass, field

T = TypeVar('T')


@dataclass
class ServiceDescriptor:
    """服务描述符

    描述一个已注册服务的元数据。

    Attributes:
        service_type: 服务类型（接口类型）
        factory: 创建服务实例的工厂函数
        singleton: 是否为单例（默认 True）
    """
    service_type: Type
    factory: Callable[['Container'], Any]
    singleton: bool = True


class Container:
    """依赖注入容器

    简单的 IoC 容器，支持服务注册、解析和生命周期管理。

    类级别的服务注册表和实例缓存，支持全局访问。

    Methods:
        register: 注册服务
        resolve: 解析服务
        try_resolve: 尝试解析服务（不抛异常）
        is_registered: 检查服务是否已注册
        configure_default: 配置默认服务
        reset: 重置容器
    """

    _services: Dict[Type, ServiceDescriptor] = {}
    _instances: Dict[Type, Any] = {}
    _configured: bool = False

    @classmethod
    def register(
        cls,
        service_type: Type[T],
        factory: Callable[['Container'], T],
        singleton: bool = True
    ) -> None:
        """注册服务

        Args:
            service_type: 服务类型（通常是 Protocol 接口）
            factory: 工厂函数，接收 Container 参数，返回服务实例
            singleton: 是否单例（默认 True）

        Example:
            Container.register(ILogger, lambda c: Logger())
            Container.register(IConfig, lambda c: Config(), singleton=True)
        """
        cls._services[service_type] = ServiceDescriptor(
            service_type=service_type,
            factory=factory,
            singleton=singleton
        )
        # 注册新服务时清除该类型的缓存实例
        if service_type in cls._instances:
            del cls._instances[service_type]

    @classmethod
    def resolve(cls, service_type: Type[T]) -> T:
        """解析服务

        Args:
            service_type: 要解析的服务类型

        Returns:
            服务实例

        Raises:
            KeyError: 服务未注册
        """
        descriptor = cls._services.get(service_type)
        if not descriptor:
            raise KeyError(f"Service not registered: {service_type.__name__}")

        if descriptor.singleton:
            if service_type not in cls._instances:
                cls._instances[service_type] = descriptor.factory(cls)
            return cls._instances[service_type]

        return descriptor.factory(cls)

    @classmethod
    def try_resolve(cls, service_type: Type[T]) -> Optional[T]:
        """尝试解析服务

        与 resolve 不同，如果服务未注册则返回 None 而非抛出异常。

        Args:
            service_type: 要解析的服务类型

        Returns:
            服务实例，未注册则返回 None
        """
        try:
            return cls.resolve(service_type)
        except KeyError:
            return None

    @classmethod
    def is_registered(cls, service_type: Type) -> bool:
        """检查服务是否已注册

        Args:
            service_type: 服务类型

        Returns:
            是否已注册
        """
        return service_type in cls._services

    @classmethod
    def configure_default(cls) -> None:
        """配置默认服务

        注册应用所需的默认服务实现。
        此方法应在应用启动时调用一次。

        默认注册:
            - IConfig -> Config
            - ILogger -> Logger
            - IEmailCache -> IndexedEmailCache
        """
        if cls._configured:
            return

        # 延迟导入避免循环依赖
        from ..utils.config import Config
        from ..utils.logger import Logger
        from ..core.indexed_cache import IndexedEmailCache
        from ..interfaces.protocols import ILogger, IConfig, IEmailCache

        # 注册核心服务
        cls.register(IConfig, lambda c: Config(), singleton=True)
        cls.register(ILogger, lambda c: Logger(), singleton=True)
        cls.register(IEmailCache, lambda c: IndexedEmailCache(), singleton=True)

        cls._configured = True

    @classmethod
    def reset(cls) -> None:
        """重置容器

        清除所有注册的服务和缓存的实例。
        主要用于测试场景，确保测试隔离。

        Warning:
            调用此方法后，所有单例实例将被销毁，
            需要重新调用 configure_default() 或手动注册服务。
        """
        cls._services.clear()
        cls._instances.clear()
        cls._configured = False

    @classmethod
    def get_registered_services(cls) -> Dict[str, bool]:
        """获取已注册服务列表（调试用）

        Returns:
            字典，键为服务类型名，值为是否单例
        """
        return {
            svc_type.__name__: desc.singleton
            for svc_type, desc in cls._services.items()
        }


def resolve_or_default(service_type: Type[T], default_factory: Callable[[], T]) -> T:
    """解析服务或使用默认值

    便捷函数，用于在服务可能未注册时提供回退。

    Args:
        service_type: 服务类型
        default_factory: 默认值工厂函数

    Returns:
        服务实例或默认值

    Example:
        logger = resolve_or_default(ILogger, Logger)
    """
    instance = Container.try_resolve(service_type)
    if instance is not None:
        return instance
    return default_factory()
