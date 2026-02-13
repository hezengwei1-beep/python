"""依赖注入容器单元测试"""

import pytest
from unittest.mock import Mock, MagicMock

from src.infrastructure.container import Container, ServiceDescriptor, resolve_or_default
from src.interfaces.protocols import ILogger, IConfig, IEmailCache


class MockLogger:
    """Mock 日志记录器"""
    def __init__(self):
        self.messages = []

    def debug(self, message: str) -> None:
        self.messages.append(('debug', message))

    def info(self, message: str) -> None:
        self.messages.append(('info', message))

    def warning(self, message: str) -> None:
        self.messages.append(('warning', message))

    def error(self, message: str) -> None:
        self.messages.append(('error', message))


class TestServiceDescriptor:
    """服务描述符测试"""

    def test_create_descriptor(self):
        """测试创建服务描述符"""
        factory = lambda c: "test"
        descriptor = ServiceDescriptor(
            service_type=str,
            factory=factory,
            singleton=True
        )

        assert descriptor.service_type == str
        assert descriptor.factory == factory
        assert descriptor.singleton is True


class TestContainer:
    """依赖注入容器测试"""

    def setup_method(self):
        """每个测试前重置容器"""
        Container.reset()

    def teardown_method(self):
        """每个测试后重置容器"""
        Container.reset()

    def test_register_and_resolve(self):
        """测试注册和解析服务"""
        Container.register(ILogger, lambda c: MockLogger(), singleton=True)

        logger = Container.resolve(ILogger)

        assert logger is not None
        assert isinstance(logger, MockLogger)

    def test_singleton_returns_same_instance(self):
        """测试单例模式返回相同实例"""
        Container.register(ILogger, lambda c: MockLogger(), singleton=True)

        logger1 = Container.resolve(ILogger)
        logger2 = Container.resolve(ILogger)

        assert logger1 is logger2

    def test_transient_returns_different_instances(self):
        """测试瞬态模式返回不同实例"""
        Container.register(ILogger, lambda c: MockLogger(), singleton=False)

        logger1 = Container.resolve(ILogger)
        logger2 = Container.resolve(ILogger)

        assert logger1 is not logger2

    def test_resolve_unregistered_raises(self):
        """测试解析未注册服务抛出异常"""
        with pytest.raises(KeyError) as exc_info:
            Container.resolve(ILogger)

        assert "ILogger" in str(exc_info.value)

    def test_try_resolve_returns_none_for_unregistered(self):
        """测试 try_resolve 对未注册服务返回 None"""
        result = Container.try_resolve(ILogger)

        assert result is None

    def test_try_resolve_returns_instance_for_registered(self):
        """测试 try_resolve 对已注册服务返回实例"""
        Container.register(ILogger, lambda c: MockLogger(), singleton=True)

        result = Container.try_resolve(ILogger)

        assert result is not None
        assert isinstance(result, MockLogger)

    def test_is_registered(self):
        """测试 is_registered 方法"""
        assert Container.is_registered(ILogger) is False

        Container.register(ILogger, lambda c: MockLogger())

        assert Container.is_registered(ILogger) is True

    def test_reset_clears_all(self):
        """测试 reset 清除所有服务"""
        Container.register(ILogger, lambda c: MockLogger())
        Container.resolve(ILogger)  # 创建实例

        Container.reset()

        assert Container.is_registered(ILogger) is False
        assert Container.try_resolve(ILogger) is None

    def test_configure_default(self):
        """测试默认配置"""
        Container.configure_default()

        # 验证核心服务已注册
        assert Container.is_registered(ILogger) is True
        assert Container.is_registered(IConfig) is True
        assert Container.is_registered(IEmailCache) is True

        # 验证可以解析
        logger = Container.resolve(ILogger)
        config = Container.resolve(IConfig)
        cache = Container.resolve(IEmailCache)

        assert logger is not None
        assert config is not None
        assert cache is not None

    def test_configure_default_idempotent(self):
        """测试多次调用 configure_default 是幂等的"""
        Container.configure_default()
        logger1 = Container.resolve(ILogger)

        Container.configure_default()  # 再次调用
        logger2 = Container.resolve(ILogger)

        assert logger1 is logger2  # 应该是同一个实例

    def test_re_register_clears_instance(self):
        """测试重新注册会清除已缓存的实例"""
        Container.register(ILogger, lambda c: MockLogger(), singleton=True)
        logger1 = Container.resolve(ILogger)

        # 重新注册
        Container.register(ILogger, lambda c: MockLogger(), singleton=True)
        logger2 = Container.resolve(ILogger)

        assert logger1 is not logger2  # 应该是不同实例

    def test_get_registered_services(self):
        """测试获取已注册服务列表"""
        Container.register(ILogger, lambda c: MockLogger(), singleton=True)
        Container.register(IConfig, lambda c: Mock(), singleton=False)

        services = Container.get_registered_services()

        assert 'ILogger' in services
        assert 'IConfig' in services
        assert services['ILogger'] is True  # singleton
        assert services['IConfig'] is False  # transient

    def test_factory_receives_container(self):
        """测试工厂函数接收容器引用"""
        received_container = []

        def factory(c):
            received_container.append(c)
            return MockLogger()

        Container.register(ILogger, factory)
        Container.resolve(ILogger)

        assert len(received_container) == 1
        assert received_container[0] is Container

    def test_nested_resolution(self):
        """测试嵌套解析（服务依赖其他服务）"""
        Container.register(ILogger, lambda c: MockLogger(), singleton=True)

        # 创建一个依赖 ILogger 的服务
        class ServiceWithDependency:
            def __init__(self, logger):
                self.logger = logger

        Container.register(
            ServiceWithDependency,
            lambda c: ServiceWithDependency(c.resolve(ILogger)),
            singleton=True
        )

        service = Container.resolve(ServiceWithDependency)

        assert service is not None
        assert service.logger is Container.resolve(ILogger)


class TestResolveOrDefault:
    """resolve_or_default 辅助函数测试"""

    def setup_method(self):
        Container.reset()

    def teardown_method(self):
        Container.reset()

    def test_returns_registered_service(self):
        """测试返回已注册的服务"""
        Container.register(ILogger, lambda c: MockLogger())

        result = resolve_or_default(ILogger, lambda: "default")

        assert isinstance(result, MockLogger)

    def test_returns_default_when_not_registered(self):
        """测试未注册时返回默认值"""
        result = resolve_or_default(ILogger, MockLogger)

        assert isinstance(result, MockLogger)


class TestDependencyInjectionIntegration:
    """依赖注入集成测试"""

    def setup_method(self):
        Container.reset()

    def teardown_method(self):
        Container.reset()

    def test_mock_injection_in_email_manager(self):
        """测试在 EmailManager 中注入 mock"""
        from src.core import EmailManager

        mock_logger = MockLogger()
        manager = EmailManager(logger=mock_logger)

        # 触发一个会记录日志的操作
        manager.logger.info("test message")

        assert ('info', 'test message') in mock_logger.messages

    def test_mock_injection_in_folder_manager(self):
        """测试在 FolderManager 中注入 mock"""
        from src.core import FolderManager

        mock_logger = MockLogger()
        manager = FolderManager(logger=mock_logger)

        # 验证 logger 被正确注入
        assert manager.logger is mock_logger

    def test_mock_injection_in_email_search(self):
        """测试在 EmailSearch 中注入 mock"""
        from src.core import EmailSearch

        mock_logger = MockLogger()
        search = EmailSearch(logger=mock_logger)

        assert search.logger is mock_logger

    def test_mock_injection_in_email_analytics(self):
        """测试在 EmailAnalytics 中注入 mock"""
        from src.core import EmailAnalytics

        mock_logger = MockLogger()
        analytics = EmailAnalytics(logger=mock_logger)

        assert analytics.logger is mock_logger

    def test_protocol_compliance(self):
        """测试实现类符合 Protocol"""
        from src.utils.logger import Logger
        from src.utils.config import Config
        from src.core.indexed_cache import IndexedEmailCache

        # 验证实现类是 Protocol 的实例
        assert isinstance(Logger(), ILogger)
        assert isinstance(Config(), IConfig)
        # IndexedEmailCache 实现了 IEmailCache 的所有方法
        cache = IndexedEmailCache()
        assert hasattr(cache, 'add')
        assert hasattr(cache, 'get')
        assert hasattr(cache, 'remove')
        assert hasattr(cache, 'update')
        assert hasattr(cache, 'search')
