"""测试邮件模型"""

import pytest
from datetime import datetime, timedelta

from src.models.email import Email
from src.utils.helpers import Helpers


class TestEmail:
    """邮件模型测试类"""

    def test_email_creation(self):
        """测试邮件创建"""
        email = Email(
            subject="测试邮件",
            sender_name="张三",
            sender_email="zhangsan@example.com",
            recipients=["test@example.com"],
            body_text="这是邮件正文"
        )

        assert email.subject == "测试邮件"
        assert email.sender_name == "张三"
        assert email.sender_email == "zhangsan@example.com"
        assert email.recipients == ["test@example.com"]
        assert email.body_text == "这是邮件正文"
        assert email.email_id is not None

    def test_email_with_all_fields(self):
        """测试完整字段邮件"""
        now = datetime.now()

        email = Email(
            email_id="test-id-123",
            message_id="<message-id@example.com>",
            subject="完整测试邮件",
            sender_name="李四",
            sender_email="lisi@example.com",
            recipients=["王五<wangwu@example.com>", "赵六<zhaoliu@example.com>"],
            cc=["cc@example.com"],
            bcc=["bcc@example.com"],
            received_date=now,
            sent_date=now - timedelta(hours=1),
            size=10240,
            is_read=True,
            is_starred=True,
            is_important=False,
            is_draft=False,
            is_sent=False,
            folder_id="folder-123",
            folder_name="inbox",
            has_attachments=True,
            attachments=[{"filename": "test.pdf", "size": 1024}],
            body_text="邮件正文内容",
            body_html="<html><body>邮件正文内容</body></html>",
            preview="邮件正文内容..."
        )

        assert email.email_id == "test-id-123"
        assert email.message_id == "<message-id@example.com>"
        assert len(email.recipients) == 2
        assert len(email.cc) == 1
        assert email.size == 10240
        assert email.is_read == True
        assert email.is_starred == True
        assert email.has_attachments == True
        assert email.attachment_count == 1

    def test_email_str_repr(self):
        """测试邮件字符串表示"""
        email = Email(
            email_id="test-id",
            subject="测试主题"
        )

        assert str(email) == "[test-id] 测试主题"
        assert repr(email) == "Email(id=test-id, subject='测试主题')"

    def test_email_display_sender(self):
        """测试显示发件人"""
        email1 = Email(
            sender_name="张三",
            sender_email="zhangsan@example.com"
        )
        assert email1.display_sender == "张三 <zhangsan@example.com>"

        email2 = Email(sender_email="test@example.com")
        assert email2.display_sender == "test@example.com"

    def test_email_date_str(self):
        """测试日期字符串格式化"""
        email = Email(
            received_date=datetime(2024, 1, 15, 14, 30)
        )
        assert email.date_str == "2024-01-15 14:30"

        email2 = Email()
        assert email2.date_str == "未知"

    def test_email_size_str(self):
        """测试大小字符串格式化"""
        email1 = Email(size=500)
        assert email1.size_str == "500 B"

        email2 = Email(size=2048)
        assert email2.size_str == "2.0 KB"

        email3 = Email(size=1048576)
        assert email3.size_str == "1.0 MB"

        email4 = Email(size=1073741824)
        assert email4.size_str == "1.0 GB"

    def test_email_attachment_count(self):
        """测试附件数量"""
        email1 = Email()
        assert email1.attachment_count == 0

        email2 = Email(attachments=[
            {"filename": "file1.pdf"},
            {"filename": "file2.pdf"},
            {"filename": "file3.pdf"}
        ])
        assert email2.attachment_count == 3

    def test_email_to_dict(self):
        """测试转换为字典"""
        now = datetime.now()
        email = Email(
            email_id="test-id",
            subject="测试",
            sender_email="test@example.com",
            received_date=now
        )

        data = email.to_dict()

        assert isinstance(data, dict)
        assert data['email_id'] == "test-id"
        assert data['subject'] == "测试"
        assert data['sender_email'] == "test@example.com"
        assert 'received_date' in data

    def test_email_from_dict(self):
        """测试从字典创建"""
        now = datetime.now()
        data = {
            'email_id': 'from-dict-id',
            'subject': '从字典创建',
            'sender_email': 'from@example.com',
            'received_date': now.isoformat(),
            'is_read': True,
            'folder_name': 'inbox'
        }

        email = Email.from_dict(data)

        assert email.email_id == 'from-dict-id'
        assert email.subject == '从字典创建'
        assert email.is_read == True
        assert email.folder_name == 'inbox'

    def test_email_from_dict_with_children(self):
        """测试从字典创建带子对象的邮件"""
        data = {
            'email_id': 'child-test',
            'subject': '带附件的邮件',
            'attachments': [
                {'filename': 'doc1.pdf', 'size': 1024},
                {'filename': 'doc2.pdf', 'size': 2048}
            ]
        }

        email = Email.from_dict(data)

        assert len(email.attachments) == 2
        assert email.attachments[0]['filename'] == 'doc1.pdf'

    def test_email_roundtrip(self):
        """测试邮件数据往返"""
        original = Email(
            email_id="roundtrip-id",
            subject="往返测试",
            sender_name="测试用户",
            sender_email="test@往返.com",
            recipients=["recipient1@example.com", "recipient2@example.com"],
            cc=["cc@example.com"],
            body_text="这是测试往返数据的完整性",
            is_read=False,
            is_starred=True,
            is_important=True,
            folder_name="work"
        )

        data = original.to_dict()
        restored = Email.from_dict(data)

        assert restored.email_id == original.email_id
        assert restored.subject == original.subject
        assert restored.sender_name == original.sender_name
        assert restored.sender_email == original.sender_email
        assert restored.recipients == original.recipients
        assert restored.cc == original.cc
        assert restored.body_text == original.body_text
        assert restored.is_read == original.is_read
        assert restored.is_starred == original.is_starred
        assert restored.is_important == original.is_important
        assert restored.folder_name == original.folder_name

    def test_email_default_values(self):
        """测试邮件默认值"""
        email = Email()

        assert email.email_id is not None
        assert email.subject == ""
        assert email.sender_name == ""
        assert email.sender_email == ""
        assert email.recipients == []
        assert email.cc == []
        assert email.bcc == []
        assert email.received_date is None
        assert email.sent_date is None
        assert email.size == 0
        assert email.is_read == False
        assert email.is_starred == False
        assert email.is_important == False
        assert email.is_draft == False
        assert email.is_sent == False
        assert email.folder_id is None
        assert email.folder_name == "inbox"
        assert email.has_attachments == False
        assert email.attachments == []
        assert email.body_text == ""
        assert email.body_html == ""
        assert email.preview == ""

    def test_email_with_html_body(self):
        """测试带HTML正文的邮件"""
        email = Email(
            subject="HTML邮件",
            body_html="<html><body><h1>标题</h1><p>段落</p></body></html>"
        )

        assert "html" in email.body_html.lower()
        assert "h1" in email.body_html.lower()

    def test_email_preview_extraction(self):
        """测试邮件预览提取"""
        email = Email(
            subject="重要通知",
            body_text="这是一封很长的邮件，内容包括多个段落和详细信息。"
        )

        preview = Helpers.truncate_text(email.body_text, 50)
        assert len(preview) <= 53
        assert "..." in preview or len(email.body_text) <= 50

    def test_email_flags(self):
        """测试邮件标记"""
        email = Email()

        assert email.is_read == False
        assert email.is_starred == False
        assert email.is_important == False
        assert email.is_draft == False
        assert email.is_sent == False

        email.is_read = True
        email.is_starred = True
        email.is_important = True

        assert email.is_read == True
        assert email.is_starred == True
        assert email.is_important == True
