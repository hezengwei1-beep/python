"""验证器单元测试"""

import pytest
from src.utils.validators import (
    ValidationRules,
    validate_email_id,
    validate_folder_name,
    validate_search_query,
    ensure_valid_email_id,
    ensure_valid_folder_name,
)
from src.domain.exceptions import ValidationError
from src.domain.result import Result


class TestValidationRules:
    """验证规则测试"""

    def test_valid_email_id(self):
        """测试有效的邮件ID"""
        assert ValidationRules.is_valid_email_id("abc123") is True
        assert ValidationRules.is_valid_email_id("abc-123_def") is True
        assert ValidationRules.is_valid_email_id("ABC123") is True
        assert ValidationRules.is_valid_email_id("a" * 100) is True

    def test_invalid_email_id(self):
        """测试无效的邮件ID"""
        assert ValidationRules.is_valid_email_id("") is False
        assert ValidationRules.is_valid_email_id(None) is False
        assert ValidationRules.is_valid_email_id("abc@123") is False  # 包含@
        assert ValidationRules.is_valid_email_id("abc 123") is False  # 包含空格
        assert ValidationRules.is_valid_email_id("a" * 200) is False  # 太长

    def test_valid_folder_name(self):
        """测试有效的文件夹名称"""
        is_valid, reason = ValidationRules.is_valid_folder_name("工作文件夹")
        assert is_valid is True
        assert reason == ""

        is_valid, _ = ValidationRules.is_valid_folder_name("My Folder")
        assert is_valid is True

        is_valid, _ = ValidationRules.is_valid_folder_name("文件夹-2024")
        assert is_valid is True

    def test_invalid_folder_name_empty(self):
        """测试空文件夹名称"""
        is_valid, reason = ValidationRules.is_valid_folder_name("")
        assert is_valid is False
        assert "不能为空" in reason

        is_valid, reason = ValidationRules.is_valid_folder_name(None)
        assert is_valid is False

    def test_invalid_folder_name_too_long(self):
        """测试过长的文件夹名称"""
        is_valid, reason = ValidationRules.is_valid_folder_name("a" * 300)
        assert is_valid is False
        assert "不能超过" in reason

    def test_invalid_folder_name_dangerous_chars(self):
        """测试包含危险字符的文件夹名称"""
        is_valid, reason = ValidationRules.is_valid_folder_name("../parent")
        assert is_valid is False
        assert "非法字符" in reason

        is_valid, reason = ValidationRules.is_valid_folder_name("folder/sub")
        assert is_valid is False

        is_valid, reason = ValidationRules.is_valid_folder_name("folder\\sub")
        assert is_valid is False

    def test_reserved_folder_names(self):
        """测试保留的系统文件夹名称"""
        is_valid, reason = ValidationRules.is_valid_folder_name(
            "inbox", allow_system=False
        )
        assert is_valid is False
        assert "保留" in reason

        is_valid, reason = ValidationRules.is_valid_folder_name(
            "INBOX", allow_system=False
        )
        assert is_valid is False

        # 允许系统名称时应该通过
        is_valid, reason = ValidationRules.is_valid_folder_name(
            "inbox", allow_system=True
        )
        assert is_valid is True

    def test_valid_search_query(self):
        """测试有效的搜索查询"""
        is_valid, _ = ValidationRules.is_valid_search_query("测试")
        assert is_valid is True

        is_valid, _ = ValidationRules.is_valid_search_query(None)
        assert is_valid is True  # None是有效的

        is_valid, _ = ValidationRules.is_valid_search_query("")
        assert is_valid is True

    def test_invalid_search_query(self):
        """测试无效的搜索查询"""
        is_valid, reason = ValidationRules.is_valid_search_query("a" * 600)
        assert is_valid is False
        assert "不能超过" in reason

        is_valid, reason = ValidationRules.is_valid_search_query(123)
        assert is_valid is False
        assert "字符串" in reason

    def test_valid_page(self):
        """测试有效的页码"""
        is_valid, _ = ValidationRules.is_valid_page(1)
        assert is_valid is True

        is_valid, _ = ValidationRules.is_valid_page(100)
        assert is_valid is True

    def test_invalid_page(self):
        """测试无效的页码"""
        is_valid, reason = ValidationRules.is_valid_page(0)
        assert is_valid is False
        assert "大于0" in reason

        is_valid, reason = ValidationRules.is_valid_page(-1)
        assert is_valid is False

        is_valid, reason = ValidationRules.is_valid_page("1")
        assert is_valid is False
        assert "整数" in reason

    def test_valid_page_size(self):
        """测试有效的每页数量"""
        is_valid, _ = ValidationRules.is_valid_page_size(10)
        assert is_valid is True

        is_valid, _ = ValidationRules.is_valid_page_size(1000)
        assert is_valid is True

    def test_invalid_page_size(self):
        """测试无效的每页数量"""
        is_valid, reason = ValidationRules.is_valid_page_size(0)
        assert is_valid is False

        is_valid, reason = ValidationRules.is_valid_page_size(2000)
        assert is_valid is False
        assert "不能超过" in reason


class TestValidateDecorators:
    """验证装饰器测试"""

    def test_validate_email_id_decorator_success(self):
        """测试邮件ID验证装饰器 - 成功"""
        @validate_email_id('email_id')
        def get_email(email_id: str):
            return f"found: {email_id}"

        result = get_email(email_id="abc123")
        assert result == "found: abc123"

    def test_validate_email_id_decorator_failure(self):
        """测试邮件ID验证装饰器 - 失败"""
        @validate_email_id('email_id')
        def get_email(email_id: str):
            return f"found: {email_id}"

        with pytest.raises(ValidationError) as exc_info:
            get_email(email_id="")

        assert exc_info.value.field == "email_id"

    def test_validate_email_id_with_result(self):
        """测试邮件ID验证装饰器 - 返回Result"""
        @validate_email_id('email_id', use_result=True)
        def get_email(email_id: str) -> Result:
            return Result.ok(f"found: {email_id}")

        result = get_email(email_id="")
        assert result.is_fail is True
        assert "email_id" in result.error_message

    def test_validate_folder_name_decorator_success(self):
        """测试文件夹名称验证装饰器 - 成功"""
        @validate_folder_name('name')
        def create_folder(name: str):
            return f"created: {name}"

        result = create_folder(name="我的文件夹")
        assert result == "created: 我的文件夹"

    def test_validate_folder_name_decorator_reserved(self):
        """测试文件夹名称验证装饰器 - 保留名称"""
        @validate_folder_name('name', allow_system=False)
        def create_folder(name: str):
            return f"created: {name}"

        with pytest.raises(ValidationError) as exc_info:
            create_folder(name="inbox")

        assert "保留" in exc_info.value.reason

    def test_validate_folder_name_optional(self):
        """测试文件夹名称验证装饰器 - 可选参数"""
        @validate_folder_name('folder', optional=True)
        def get_emails(folder: str = None):
            return f"folder: {folder}"

        # None应该跳过验证
        result = get_emails(folder=None)
        assert result == "folder: None"

    def test_validate_search_query_decorator(self):
        """测试搜索查询验证装饰器"""
        @validate_search_query('keyword')
        def search(keyword: str):
            return f"searching: {keyword}"

        result = search(keyword="测试")
        assert result == "searching: 测试"

        # 过长的查询应该失败
        with pytest.raises(ValidationError):
            search(keyword="a" * 600)


class TestEnsureFunctions:
    """便捷验证函数测试"""

    def test_ensure_valid_email_id_success(self):
        """测试确保邮件ID有效 - 成功"""
        result = ensure_valid_email_id("abc123")
        assert result == "abc123"

    def test_ensure_valid_email_id_failure(self):
        """测试确保邮件ID有效 - 失败"""
        with pytest.raises(ValidationError) as exc_info:
            ensure_valid_email_id("")

        assert exc_info.value.field == "email_id"

    def test_ensure_valid_folder_name_success(self):
        """测试确保文件夹名称有效 - 成功"""
        result = ensure_valid_folder_name("工作")
        assert result == "工作"

    def test_ensure_valid_folder_name_reserved(self):
        """测试确保文件夹名称有效 - 保留名称"""
        with pytest.raises(ValidationError) as exc_info:
            ensure_valid_folder_name("inbox", allow_system=False)

        assert "保留" in exc_info.value.reason

    def test_ensure_valid_folder_name_dangerous(self):
        """测试确保文件夹名称有效 - 危险字符"""
        with pytest.raises(ValidationError):
            ensure_valid_folder_name("../parent")


class TestPositionalArguments:
    """位置参数测试"""

    def test_validate_with_positional_args(self):
        """测试装饰器处理位置参数"""
        @validate_email_id('email_id')
        def get_email(self, email_id: str):
            return email_id

        class MockManager:
            pass

        manager = MockManager()
        # 使用位置参数调用
        result = get_email(manager, "abc123")
        assert result == "abc123"

    def test_validate_with_mixed_args(self):
        """测试装饰器处理混合参数"""
        @validate_folder_name('folder')
        def get_emails(self, folder: str, page: int = 1):
            return f"{folder}:{page}"

        class MockManager:
            pass

        manager = MockManager()
        result = get_emails(manager, "我的文件夹", page=2)
        assert result == "我的文件夹:2"
