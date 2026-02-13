"""基础设施层 - 依赖注入容器和跨切面关注点"""

from .container import Container, ServiceDescriptor

__all__ = [
    'Container',
    'ServiceDescriptor',
]
