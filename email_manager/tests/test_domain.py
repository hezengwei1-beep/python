"""领域层单元测试"""

import pytest
from src.domain.enums import FolderType, ExportFormat, FOLDER_TYPES, SYSTEM_FOLDERS
from src.domain.result import Result
from src.domain.exceptions import (
    EmailError, EmailNotFoundError, FolderNotFoundError,
    FolderExistsError, ValidationError
)


class TestFolderType:
    """FolderType 枚举测试"""

    def test_folder_type_values(self):
        """测试枚举值"""
        assert FolderType.INBOX.value == "inbox"
        assert FolderType.SENT.value == "sent"
        assert FolderType.DRAFTS.value == "drafts"
        assert FolderType.TRASH.value == "trash"
        assert FolderType.SPAM.value == "spam"

    def test_display_name(self):
        """测试中文显示名称"""
        assert FolderType.INBOX.display_name == "收件箱"
        assert FolderType.SENT.display_name == "已发送"
        assert FolderType.DRAFTS.display_name == "草稿箱"
        assert FolderType.TRASH.display_name == "废纸篓"
        assert FolderType.SPAM.display_name == "垃圾邮件"

    def test_icon(self):
        """测试图标名称"""
        assert FolderType.INBOX.icon == "inbox"
        assert FolderType.DRAFTS.icon == "edit"
        assert FolderType.TRASH.icon == "trash"

    def test_is_system(self):
        """测试系统文件夹标识"""
        assert FolderType.INBOX.is_system is True
        assert FolderType.SENT.is_system is True
        assert FolderType.CUSTOM.is_system is False

    def test_from_string(self):
        """测试从字符串创建枚举"""
        assert FolderType.from_string("inbox") == FolderType.INBOX
        assert FolderType.from_string("INBOX") == FolderType.INBOX
        assert FolderType.from_string("Inbox") == FolderType.INBOX
        assert FolderType.from_string("unknown") == FolderType.CUSTOM
        assert FolderType.from_string("") == FolderType.CUSTOM

    def test_backward_compatible_dict(self):
        """测试向后兼容的字典格式"""
        assert "inbox" in FOLDER_TYPES
        assert FOLDER_TYPES["inbox"]["name"] == "收件箱"
        assert FOLDER_TYPES["inbox"]["icon"] == "inbox"
        assert FOLDER_TYPES["inbox"]["is_system"] is True

    def test_system_folders_list(self):
        """测试系统文件夹列表"""
        assert len(SYSTEM_FOLDERS) == 5
        assert FolderType.INBOX in SYSTEM_FOLDERS
        assert FolderType.SENT in SYSTEM_FOLDERS
        assert FolderType.DRAFTS in SYSTEM_FOLDERS
        assert FolderType.TRASH in SYSTEM_FOLDERS
        assert FolderType.SPAM in SYSTEM_FOLDERS


class TestExportFormat:
    """ExportFormat 枚举测试"""

    def test_export_format_values(self):
        """测试枚举值"""
        assert ExportFormat.CSV.value == "csv"
        assert ExportFormat.JSON.value == "json"
        assert ExportFormat.TXT.value == "txt"

    def test_extension(self):
        """测试文件扩展名"""
        assert ExportFormat.CSV.extension == ".csv"
        assert ExportFormat.JSON.extension == ".json"
        assert ExportFormat.TXT.extension == ".txt"

    def test_mime_type(self):
        """测试MIME类型"""
        assert ExportFormat.CSV.mime_type == "text/csv"
        assert ExportFormat.JSON.mime_type == "application/json"
        assert ExportFormat.TXT.mime_type == "text/plain"

    def test_from_string(self):
        """测试从字符串创建枚举"""
        assert ExportFormat.from_string("csv") == ExportFormat.CSV
        assert ExportFormat.from_string("CSV") == ExportFormat.CSV
        assert ExportFormat.from_string("json") == ExportFormat.JSON
        assert ExportFormat.from_string("unknown") == ExportFormat.CSV  # 默认CSV


class TestResult:
    """Result 类型测试"""

    def test_ok_result(self):
        """测试成功结果"""
        result = Result.ok(42)
        assert result.is_ok is True
        assert result.is_fail is False
        assert result.value == 42
        assert bool(result) is True

    def test_fail_result(self):
        """测试失败结果"""
        result = Result.fail("错误消息")
        assert result.is_ok is False
        assert result.is_fail is True
        assert result.error_message == "错误消息"
        assert bool(result) is False

    def test_fail_with_exception(self):
        """测试带异常的失败结果"""
        error = EmailNotFoundError("test-id")
        result = Result.fail("邮件不存在", error)
        assert result.is_fail is True
        assert result.error == error
        assert result.error_message == "邮件不存在"  # 使用传入的消息
        assert "test-id" in str(result.error)  # 异常中包含ID

    def test_value_or(self):
        """测试默认值"""
        ok_result = Result.ok(42)
        fail_result = Result.fail("error")

        assert ok_result.value_or(0) == 42
        assert fail_result.value_or(0) == 0

    def test_value_or_none(self):
        """测试返回None"""
        ok_result = Result.ok(42)
        fail_result = Result.fail("error")

        assert ok_result.value_or_none == 42
        assert fail_result.value_or_none is None

    def test_map(self):
        """测试映射"""
        result = Result.ok(5)
        mapped = result.map(lambda x: x * 2)
        assert mapped.value == 10

    def test_map_on_fail(self):
        """测试失败结果的映射"""
        result = Result.fail("error")
        mapped = result.map(lambda x: x * 2)
        assert mapped.is_fail is True

    def test_from_optional(self):
        """测试从可选值创建"""
        result1 = Result.from_optional(42, "not found")
        result2 = Result.from_optional(None, "not found")

        assert result1.is_ok is True
        assert result1.value == 42
        assert result2.is_fail is True
        assert result2.error_message == "not found"

    def test_try_execute_success(self):
        """测试成功执行"""
        result = Result.try_execute(lambda: 42)
        assert result.is_ok is True
        assert result.value == 42

    def test_try_execute_failure(self):
        """测试执行失败"""
        def raise_error():
            raise ValueError("test error")

        result = Result.try_execute(raise_error, "操作失败")
        assert result.is_fail is True
        assert "操作失败" in result.error_message

    def test_bool_conversion(self):
        """测试布尔转换（向后兼容）"""
        ok = Result.ok(42)
        fail = Result.fail("error")

        # 支持 if result: 语法
        if ok:
            passed = True
        else:
            passed = False
        assert passed is True

        if fail:
            passed = True
        else:
            passed = False
        assert passed is False


class TestExceptions:
    """自定义异常测试"""

    def test_email_error(self):
        """测试基础异常"""
        error = EmailError("测试错误", code="TEST_ERROR")
        assert error.message == "测试错误"
        assert error.code == "TEST_ERROR"
        assert "[TEST_ERROR]" in str(error)

    def test_email_not_found_error(self):
        """测试邮件未找到异常"""
        error = EmailNotFoundError("test-id")
        assert error.email_id == "test-id"
        assert error.code == "EMAIL_NOT_FOUND"
        assert "test-id" in str(error)

    def test_folder_not_found_error(self):
        """测试文件夹未找到异常"""
        error = FolderNotFoundError(folder_name="工作")
        assert error.folder_name == "工作"
        assert error.code == "FOLDER_NOT_FOUND"

    def test_folder_exists_error(self):
        """测试文件夹已存在异常"""
        error = FolderExistsError("我的文件夹")
        assert error.folder_name == "我的文件夹"
        assert error.code == "FOLDER_EXISTS"

    def test_validation_error(self):
        """测试验证错误异常"""
        error = ValidationError(
            field="email_id",
            value="invalid",
            reason="格式错误"
        )
        assert error.field == "email_id"
        assert error.code == "VALIDATION_ERROR"
        assert "格式错误" in str(error)

    def test_error_to_dict(self):
        """测试异常转字典"""
        error = EmailNotFoundError("test-id")
        data = error.to_dict()

        assert data["code"] == "EMAIL_NOT_FOUND"
        assert "email_id" in data["details"]
        assert data["details"]["email_id"] == "test-id"
