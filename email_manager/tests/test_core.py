"""测试用例"""

import pytest
from datetime import datetime, timedelta
from src import Email, Folder, EmailManager, FolderManager, EmailSearch, Config, Logger, Helpers
from src.core.email_search import SearchCriteria


def test_email_creation():
    """测试邮件创建"""
    email = Email(
        subject="测试邮件",
        sender_name="张三",
        sender_email="zhangsan@example.com"
    )

    assert email.subject == "测试邮件"
    assert email.sender_name == "张三"
    assert email.sender_email == "zhangsan@example.com"
    assert email.email_id is not None


def test_folder_creation():
    """测试文件夹创建"""
    folder = Folder(
        name="工作",
        folder_type="custom"
    )

    assert folder.name == "工作"
    assert folder.folder_type == "custom"
    assert folder.is_system == False


def test_helpers_format_size():
    """测试大小格式化"""
    assert Helpers.format_size(500) == "500 B"
    assert Helpers.format_size(2048) == "2.0 KB"
    assert Helpers.format_size(1048576) == "1.0 MB"


def test_helpers_format_date():
    """测试日期格式化"""
    date = datetime(2024, 1, 15, 10, 30)
    formatted = Helpers.format_date(date, "%Y-%m-%d")

    assert formatted == "2024-01-15"


def test_helpers_truncate_text():
    """测试文本截断"""
    text = "这是一个很长的文本，需要被截断"

    truncated = Helpers.truncate_text(text, 10, "...")
    assert len(truncated) <= 13
    assert truncated.endswith("...")


def test_helpers_extract_email():
    """测试邮箱提取"""
    email = Helpers.extract_email_address("张三 <zhangsan@example.com>")
    assert email == "zhangsan@example.com"


def test_helpers_is_valid_email():
    """测试邮箱验证"""
    assert Helpers.is_valid_email("test@example.com") == True
    assert Helpers.is_valid_email("invalid-email") == False


def test_helpers_generate_hash():
    """测试哈希生成"""
    hash1 = Helpers.generate_hash("test data")
    hash2 = Helpers.generate_hash("test data")

    assert hash1 == hash2
    assert len(hash1) == 32


def test_email_to_dict():
    """测试邮件转字典"""
    email = Email(
        subject="测试",
        sender_email="test@example.com"
    )

    data = email.to_dict()

    assert isinstance(data, dict)
    assert data['subject'] == "测试"
    assert data['sender_email'] == "test@example.com"


def test_email_from_dict():
    """测试从字典创建邮件"""
    data = {
        'email_id': 'test-id',
        'subject': '测试邮件',
        'sender_email': 'test@example.com',
        'is_read': True,
        'folder_name': 'inbox'
    }

    email = Email.from_dict(data)

    assert email.email_id == 'test-id'
    assert email.subject == '测试邮件'
    assert email.is_read == True


def test_folder_to_dict():
    """测试文件夹转字典"""
    folder = Folder(
        name="工作",
        folder_type="custom",
        email_count=10
    )

    data = folder.to_dict()

    assert isinstance(data, dict)
    assert data['name'] == "工作"
    assert data['email_count'] == 10


def test_folder_add_child():
    """测试添加子文件夹"""
    parent = Folder(name="父文件夹")
    child = Folder(name="子文件夹")

    parent.add_child(child)

    assert len(parent.children) == 1
    assert child.parent_id == parent.folder_id


def test_email_display_sender():
    """测试邮件显示发件人"""
    email = Email(
        sender_name="张三",
        sender_email="zhangsan@example.com"
    )

    assert email.display_sender == "张三 <zhangsan@example.com>"

    email2 = Email(sender_email="test@example.com")
    assert email2.display_sender == "test@example.com"


def test_email_date_str():
    """测试邮件日期字符串"""
    email = Email(
        received_date=datetime(2024, 1, 15, 10, 30)
    )

    assert email.date_str == "2024-01-15 10:30"


def test_email_size_str():
    """测试邮件大小字符串"""
    email = Email(size=2048)
    assert email.size_str == "2.0 KB"

    email2 = Email(size=1048576)
    assert email2.size_str == "1.0 MB"


def test_email_attachment_count():
    """测试邮件附件数量"""
    email = Email(
        attachments=[
            {'filename': 'file1.pdf'},
            {'filename': 'file2.pdf'}
        ]
    )

    assert email.attachment_count == 2


def test_folder_is_root():
    """测试文件夹是否为根"""
    root = Folder(name="根文件夹")
    child = Folder(name="子文件夹")

    assert root.is_root == True
    assert child.is_root == True

    child.parent_id = root.folder_id
    assert child.is_root == False


def test_folder_has_children():
    """测试文件夹是否有子文件夹"""
    folder = Folder(name="空文件夹")
    assert folder.has_children == False

    folder.children.append(Folder(name="子文件夹"))
    assert folder.has_children == True


def test_helpers_get_relative_time():
    """测试相对时间"""
    now = datetime.now()

    assert Helpers.get_relative_time(now) == "刚刚"
    assert Helpers.get_relative_time(now - timedelta(minutes=5)) == "5分钟前"
    assert Helpers.get_relative_time(now - timedelta(hours=3)) == "3小时前"


def test_helpers_escape_markdown():
    """测试Markdown转义"""
    text = "*重要* 文本"
    escaped = Helpers.escape_markdown(text)

    assert "\\*" in escaped


def test_helpers_highlight_text():
    """测试文本高亮"""
    text = "这是一个测试文本"
    highlighted = Helpers.highlight_text(text, "测试")

    assert "*测试*" in highlighted


def test_helpers_batch_process():
    """测试分批处理"""
    items = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    batches = Helpers.batch_process(items, batch_size=3)

    assert len(batches) == 4
    assert batches[0][1] == [1, 2, 3]
    assert batches[-1][1] == [10]


def test_helpers_calculate_percentages():
    """测试百分比计算"""
    values = [25, 25, 50]
    percentages = Helpers.calculate_percentages(values)

    assert percentages[0] == 25.0
    assert percentages[1] == 25.0
    assert percentages[2] == 50.0


def test_helpers_create_safe_filename():
    """测试安全文件名创建"""
    filename = Helpers.create_safe_filename("test<>:|?*.txt")

    assert "<" not in filename
    assert ">" not in filename
    assert ":" not in filename


def test_helpers_format_duration():
    """测试时长格式化"""
    assert Helpers.format_duration(30) == "30.0秒"
    assert Helpers.format_duration(90) == "1.5分钟"
    assert Helpers.format_duration(7200) == "2.0小时"


def test_email_empty_to_dict():
    """测试空邮件转字典"""
    email = Email()
    data = email.to_dict()

    assert data['subject'] == ""
    assert data['sender_email'] == ""
    assert data['recipients'] == []


def test_folder_empty_to_dict():
    """测试空文件夹转字典"""
    folder = Folder()
    data = folder.to_dict()

    assert data['name'] == ""
    assert data['children'] == []


def test_search_criteria_is_empty():
    """测试搜索条件是否为空"""
    from src.core.email_search import SearchCriteria

    criteria = SearchCriteria()
    assert criteria.is_empty() == True

    criteria.keyword = "测试"
    assert criteria.is_empty() == False
