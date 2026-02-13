"""邮件数据模型"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List
import uuid


@dataclass
class Email:
    """邮件模型类"""
    
    email_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    message_id: Optional[str] = None
    subject: str = ""
    sender_name: str = ""
    sender_email: str = ""
    recipients: List[str] = field(default_factory=list)
    cc: List[str] = field(default_factory=list)
    bcc: List[str] = field(default_factory=list)
    
    received_date: Optional[datetime] = None
    sent_date: Optional[datetime] = None
    size: int = 0
    
    is_read: bool = False
    is_starred: bool = False
    is_important: bool = False
    is_draft: bool = False
    is_sent: bool = False
    
    folder_id: Optional[str] = None
    folder_name: str = "inbox"
    
    has_attachments: bool = False
    attachments: List[dict] = field(default_factory=list)
    
    body_text: str = ""
    body_html: str = ""
    preview: str = ""
    
    raw_headers: Optional[str] = None
    raw_body: Optional[str] = None
    
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    def __str__(self) -> str:
        return f"[{self.email_id}] {self.subject}"
    
    def __repr__(self) -> str:
        return f"Email(id={self.email_id}, subject='{self.subject}', sender='{self.sender_email}')"
    
    @property
    def display_sender(self) -> str:
        """获取显示的发送者名称"""
        if self.sender_name:
            return f"{self.sender_name} <{self.sender_email}>"
        return self.sender_email
    
    @property
    def date_str(self) -> str:
        """获取格式化的日期字符串"""
        if self.received_date:
            return self.received_date.strftime("%Y-%m-%d %H:%M")
        return "未知"
    
    @property
    def size_str(self) -> str:
        """获取格式化的邮件大小"""
        if self.size < 1024:
            return f"{self.size} B"
        elif self.size < 1024 * 1024:
            return f"{self.size / 1024:.1f} KB"
        else:
            return f"{self.size / (1024 * 1024):.1f} MB"
    
    @property
    def attachment_count(self) -> int:
        """获取附件数量"""
        return len(self.attachments)
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            'email_id': self.email_id,
            'message_id': self.message_id,
            'subject': self.subject,
            'sender_name': self.sender_name,
            'sender_email': self.sender_email,
            'recipients': self.recipients,
            'cc': self.cc,
            'bcc': self.bcc,
            'received_date': self.received_date.isoformat() if self.received_date else None,
            'sent_date': self.sent_date.isoformat() if self.sent_date else None,
            'size': self.size,
            'is_read': self.is_read,
            'is_starred': self.is_starred,
            'is_important': self.is_important,
            'is_draft': self.is_draft,
            'is_sent': self.is_sent,
            'folder_id': self.folder_id,
            'folder_name': self.folder_name,
            'has_attachments': self.has_attachments,
            'attachments': self.attachments,
            'body_text': self.body_text,
            'body_html': self.body_html,
            'preview': self.preview,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Email':
        """从字典创建实例"""
        from datetime import datetime
        
        received_date = None
        sent_date = None
        created_at = datetime.now()
        updated_at = datetime.now()
        
        if data.get('received_date'):
            received_date = datetime.fromisoformat(data['received_date'])
        if data.get('sent_date'):
            sent_date = datetime.fromisoformat(data['sent_date'])
        if data.get('created_at'):
            created_at = datetime.fromisoformat(data['created_at'])
        if data.get('updated_at'):
            updated_at = datetime.fromisoformat(data['updated_at'])
        
        return cls(
            email_id=data.get('email_id', str(uuid.uuid4())),
            message_id=data.get('message_id'),
            subject=data.get('subject', ''),
            sender_name=data.get('sender_name', ''),
            sender_email=data.get('sender_email', ''),
            recipients=data.get('recipients', []),
            cc=data.get('cc', []),
            bcc=data.get('bcc', []),
            received_date=received_date,
            sent_date=sent_date,
            size=data.get('size', 0),
            is_read=data.get('is_read', False),
            is_starred=data.get('is_starred', False),
            is_important=data.get('is_important', False),
            is_draft=data.get('is_draft', False),
            is_sent=data.get('is_sent', False),
            folder_id=data.get('folder_id'),
            folder_name=data.get('folder_name', 'inbox'),
            has_attachments=data.get('has_attachments', False),
            attachments=data.get('attachments', []),
            body_text=data.get('body_text', ''),
            body_html=data.get('body_html', ''),
            preview=data.get('preview', ''),
            raw_headers=data.get('raw_headers'),
            raw_body=data.get('raw_body'),
            created_at=created_at,
            updated_at=updated_at,
        )
