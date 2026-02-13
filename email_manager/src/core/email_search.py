"""邮件搜索模块"""

from datetime import datetime
from typing import Optional, List, Dict, Any, Callable, TYPE_CHECKING
from dataclasses import dataclass
from enum import Enum
import re

from ..models.email import Email
from ..utils.logger import Logger

if TYPE_CHECKING:
    from ..interfaces.protocols import ILogger


class SearchCondition(Enum):
    """搜索条件类型"""
    SUBJECT = "subject"
    SENDER = "sender"
    RECIPIENT = "recipient"
    BODY = "body"
    DATE_RANGE = "date_range"
    HAS_ATTACHMENTS = "has_attachments"
    IS_READ = "is_read"
    IS_STARRED = "is_starred"
    IS_IMPORTANT = "is_important"
    FOLDER = "folder"
    SIZE_RANGE = "size_range"
    KEYWORD = "keyword"


@dataclass
class SearchCriteria:
    """搜索条件类"""
    keyword: Optional[str] = None
    subject: Optional[str] = None
    sender: Optional[str] = None
    recipient: Optional[str] = None
    body: Optional[str] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    has_attachments: Optional[bool] = None
    is_read: Optional[bool] = None
    is_starred: Optional[bool] = None
    is_important: Optional[bool] = None
    folder: Optional[str] = None
    size_min: Optional[int] = None
    size_max: Optional[int] = None
    case_sensitive: bool = False
    use_regex: bool = False

    def is_empty(self) -> bool:
        """检查是否为空条件"""
        return all(v is None for v in [
            self.keyword, self.subject, self.sender, self.recipient,
            self.body, self.date_from, self.date_to, self.has_attachments,
            self.is_read, self.is_starred, self.is_important, self.folder,
            self.size_min, self.size_max
        ])


@dataclass
class SearchResult:
    """搜索结果类"""
    emails: List[Email]
    total_count: int
    search_time: float
    criteria: SearchCriteria

    @property
    def page_count(self) -> int:
        """获取页数"""
        return (self.total_count + len(self.emails) - 1) // len(self.emails) if self.emails else 0


class EmailSearch:
    """邮件搜索类

    支持依赖注入：可通过构造函数注入 logger。
    """

    def __init__(self, logger: Optional['ILogger'] = None):
        """初始化邮件搜索

        Args:
            logger: 可选的日志记录器，不提供则使用默认 Logger
        """
        self.logger = logger or Logger()
        self._filters: Dict[str, Callable] = {}
        self._register_default_filters()

    def _register_default_filters(self) -> None:
        """注册默认过滤器"""
        self._filters['keyword'] = self._filter_keyword
        self._filters['subject'] = self._filter_subject
        self._filters['sender'] = self._filter_sender
        self._filters['recipient'] = self._filter_recipient
        self._filters['body'] = self._filter_body
        self._filters['date_range'] = self._filter_date_range
        self._filters['has_attachments'] = self._filter_has_attachments
        self._filters['is_read'] = self._filter_is_read
        self._filters['is_starred'] = self._filter_is_starred
        self._filters['is_important'] = self._filter_is_important
        self._filters['folder'] = self._filter_folder
        self._filters['size_range'] = self._filter_size_range

    def add_filter(self, name: str, func: Callable) -> None:
        """添加自定义过滤器"""
        self._filters[name] = func

    def remove_filter(self, name: str) -> bool:
        """移除过滤器"""
        if name in self._filters and name not in ['keyword', 'subject', 'sender',
                                                   'recipient', 'body', 'date_range',
                                                   'has_attachments', 'is_read',
                                                   'is_starred', 'is_important',
                                                   'folder', 'size_range']:
            del self._filters[name]
            return True
        return False

    def search(self, emails: List[Email], criteria: SearchCriteria) -> SearchResult:
        """搜索邮件"""
        import time
        start_time = time.time()

        if criteria.is_empty():
            return SearchResult(
                emails=emails,
                total_count=len(emails),
                search_time=time.time() - start_time,
                criteria=criteria
            )

        filtered_emails = emails

        if criteria.keyword:
            filtered_emails = self._filter_keyword(filtered_emails, criteria.keyword, criteria.case_sensitive)

        if criteria.subject:
            filtered_emails = self._filter_subject(filtered_emails, criteria.subject, criteria.case_sensitive)

        if criteria.sender:
            filtered_emails = self._filter_sender(filtered_emails, criteria.sender, criteria.case_sensitive)

        if criteria.recipient:
            filtered_emails = self._filter_recipient(filtered_emails, criteria.recipient, criteria.case_sensitive)

        if criteria.body:
            filtered_emails = self._filter_body(filtered_emails, criteria.body, criteria.case_sensitive)

        if criteria.date_from or criteria.date_to:
            filtered_emails = self._filter_date_range(filtered_emails, criteria.date_from, criteria.date_to)

        if criteria.has_attachments is not None:
            filtered_emails = self._filter_has_attachments(filtered_emails, criteria.has_attachments)

        if criteria.is_read is not None:
            filtered_emails = self._filter_is_read(filtered_emails, criteria.is_read)

        if criteria.is_starred is not None:
            filtered_emails = self._filter_is_starred(filtered_emails, criteria.is_starred)

        if criteria.is_important is not None:
            filtered_emails = self._filter_is_important(filtered_emails, criteria.is_important)

        if criteria.folder:
            filtered_emails = self._filter_folder(filtered_emails, criteria.folder)

        if criteria.size_min is not None or criteria.size_max is not None:
            filtered_emails = self._filter_size_range(filtered_emails, criteria.size_min, criteria.size_max)

        search_time = time.time() - start_time
        self.logger.info(f"搜索完成: 找到 {len(filtered_emails)} 封邮件，耗时 {search_time:.3f}秒")

        return SearchResult(
            emails=filtered_emails,
            total_count=len(filtered_emails),
            search_time=search_time,
            criteria=criteria
        )

    def _filter_keyword(self, emails: List[Email], keyword: str, case_sensitive: bool = False) -> List[Email]:
        """关键词过滤"""
        if not keyword:
            return emails

        flags = 0 if case_sensitive else re.IGNORECASE
        pattern = re.compile(re.escape(keyword), flags)

        def match(email: Email) -> bool:
            return bool(
                pattern.search(email.subject) or
                pattern.search(email.sender_email) or
                pattern.search(email.sender_name) or
                pattern.search(email.body_text) or
                pattern.search(email.preview)
            )

        return [e for e in emails if match(e)]

    def _filter_subject(self, emails: List[Email], keyword: str, case_sensitive: bool = False) -> List[Email]:
        """主题过滤"""
        flags = 0 if case_sensitive else re.IGNORECASE
        pattern = re.compile(re.escape(keyword), flags)

        return [e for e in emails if pattern.search(e.subject)]

    def _filter_sender(self, emails: List[Email], keyword: str, case_sensitive: bool = False) -> List[Email]:
        """发件人过滤"""
        flags = 0 if case_sensitive else re.IGNORECASE
        pattern = re.compile(re.escape(keyword), flags)

        def match(email: Email) -> bool:
            return bool(
                pattern.search(email.sender_email) or
                pattern.search(email.sender_name)
            )

        return [e for e in emails if match(e)]

    def _filter_recipient(self, emails: List[Email], keyword: str, case_sensitive: bool = False) -> List[Email]:
        """收件人过滤"""
        flags = 0 if case_sensitive else re.IGNORECASE
        pattern = re.compile(re.escape(keyword), flags)

        return [e for e in emails if any(pattern.search(r) for r in e.recipients)]

    def _filter_body(self, emails: List[Email], keyword: str, case_sensitive: bool = False) -> List[Email]:
        """正文过滤"""
        flags = 0 if case_sensitive else re.IGNORECASE
        pattern = re.compile(re.escape(keyword), flags)

        return [e for e in emails if pattern.search(e.body_text)]

    def _filter_date_range(self, emails: List[Email], date_from: Optional[datetime],
                          date_to: Optional[datetime]) -> List[Email]:
        """日期范围过滤"""
        def in_range(email: Email) -> bool:
            email_date = email.received_date
            if not email_date:
                return False

            if date_from and email_date < date_from:
                return False
            if date_to and email_date > date_to:
                return False
            return True

        return [e for e in emails if in_range(e)]

    def _filter_has_attachments(self, emails: List[Email], has_attachments: bool) -> List[Email]:
        """附件过滤"""
        return [e for e in emails if e.has_attachments == has_attachments]

    def _filter_is_read(self, emails: List[Email], is_read: bool) -> List[Email]:
        """已读状态过滤"""
        return [e for e in emails if e.is_read == is_read]

    def _filter_is_starred(self, emails: List[Email], is_starred: bool) -> List[Email]:
        """星标状态过滤"""
        return [e for e in emails if e.is_starred == is_starred]

    def _filter_is_important(self, emails: List[Email], is_important: bool) -> List[Email]:
        """重要状态过滤"""
        return [e for e in emails if e.is_important == is_important]

    def _filter_folder(self, emails: List[Email], folder_name: str) -> List[Email]:
        """文件夹过滤"""
        return [e for e in emails if e.folder_name == folder_name]

    def _filter_size_range(self, emails: List[Email], size_min: Optional[int],
                          size_max: Optional[int]) -> List[Email]:
        """大小范围过滤"""
        def in_range(email: Email) -> bool:
            if size_min is not None and email.size < size_min:
                return False
            if size_max is not None and email.size > size_max:
                return False
            return True

        return [e for e in emails if in_range(e)]

    def advanced_search(self, emails: List[Email], query: str) -> SearchResult:
        """高级搜索（解析搜索查询字符串）"""
        import time
        start_time = time.time()

        criteria = self._parse_query(query)
        return self.search(emails, criteria)

    def _parse_query(self, query: str) -> SearchCriteria:
        """解析搜索查询字符串"""
        criteria = SearchCriteria()

        import re
        patterns = {
            r'subject:(\S+)': 'subject',
            r'sender:(\S+)': 'sender',
            r'from:(\S+)': 'sender',
            r'recipient:(\S+)': 'recipient',
            r'to:(\S+)': 'recipient',
            'has:attachment': 'has_attachments',
            'is:read': 'is_read',
            'is:unread': 'is_read',
            'is:starred': 'is_starred',
            'is:important': 'is_important',
            r'folder:(\S+)': 'folder',
        }

        remaining = query
        for pattern, field in patterns.items():
            match = re.search(pattern, remaining, re.IGNORECASE)
            if match:
                value = match.group(1)
                remaining = remaining.replace(match.group(0), '').strip()

                if field == 'has_attachments':
                    criteria.has_attachments = True
                elif field == 'is_read':
                    criteria.is_read = True
                elif field == 'is_unread':
                    criteria.is_read = False
                elif field == 'is_starred':
                    criteria.is_starred = True
                elif field == 'is_important':
                    criteria.is_important = True
                elif field == 'subject':
                    criteria.subject = value
                elif field == 'sender':
                    criteria.sender = value
                elif field == 'recipient':
                    criteria.recipient = value
                elif field == 'folder':
                    criteria.folder = value

        if remaining.strip():
            criteria.keyword = remaining.strip()

        return criteria

    def get_search_suggestions(self, partial: str) -> List[str]:
        """获取搜索建议"""
        suggestions = []
        keywords = ['subject:', 'sender:', 'from:', 'recipient:', 'to:',
                    'has:attachment', 'is:read', 'is:unread', 'is:starred',
                    'is:important', 'folder:']

        for keyword in keywords:
            if keyword.lower().startswith(partial.lower()):
                suggestions.append(keyword)

        return suggestions
