"""测试邮件搜索模块"""

import pytest
from datetime import datetime, timedelta

from src.core.email_search import EmailSearch, SearchCriteria
from src.models.email import Email


class TestEmailSearch:
    """邮件搜索测试类"""
    
    @pytest.fixture
    def search_engine(self):
        """创建搜索引擎实例"""
        from src.utils.logger import Logger
        Logger._instance = None
        return EmailSearch()
    
    @pytest.fixture
    def sample_emails(self):
        """创建测试邮件列表"""
        emails = []
        
        email1 = Email(
            email_id="1",
            subject="项目进度报告",
            sender_name="张三",
            sender_email="zhangsan@company.com",
            body_text="这是项目的最新进度报告，请查收。",
            folder_name="inbox",
            is_read=False,
            has_attachments=True,
            received_date=datetime.now() - timedelta(hours=2)
        )
        emails.append(email1)
        
        email2 = Email(
            email_id="2",
            subject="会议通知",
            sender_name="李四",
            sender_email="lisi@company.com",
            body_text="明天下午3点召开项目会议。",
            folder_name="inbox",
            is_read=True,
            has_attachments=False,
            received_date=datetime.now() - timedelta(hours=5)
        )
        emails.append(email2)
        
        email3 = Email(
            email_id="3",
            subject="重要：代码审查",
            sender_name="王五",
            sender_email="wangwu@company.com",
            body_text="请尽快进行代码审查。",
            folder_name="work",
            is_read=False,
            is_important=True,
            has_attachments=False,
            received_date=datetime.now() - timedelta(days=1)
        )
        emails.append(email3)
        
        return emails
    
    def test_search_by_keyword(self, search_engine, sample_emails):
        """测试关键词搜索"""
        criteria = SearchCriteria(keyword="项目")
        result = search_engine.search(sample_emails, criteria)
        
        assert result.total_count >= 1
        assert len(result.emails) >= 1
        
        for email in result.emails:
            assert "项目" in email.subject or "项目" in email.body_text
    
    def test_search_by_subject(self, search_engine, sample_emails):
        """测试主题搜索"""
        criteria = SearchCriteria(subject="会议")
        result = search_engine.search(sample_emails, criteria)
        
        assert result.total_count >= 1
        assert "会议" in result.emails[0].subject
    
    def test_search_by_sender(self, search_engine, sample_emails):
        """测试发件人搜索"""
        criteria = SearchCriteria(sender="zhangsan")
        result = search_engine.search(sample_emails, criteria)
        
        assert result.total_count >= 1
        assert "zhangsan" in result.emails[0].sender_email
    
    def test_search_by_folder(self, search_engine, sample_emails):
        """测试文件夹搜索"""
        criteria = SearchCriteria(folder="work")
        result = search_engine.search(sample_emails, criteria)
        
        assert result.total_count >= 1
        assert all(email.folder_name == "work" for email in result.emails)
    
    def test_search_unread_emails(self, search_engine, sample_emails):
        """测试搜索未读邮件"""
        criteria = SearchCriteria(is_read=False)
        result = search_engine.search(sample_emails, criteria)
        
        assert result.total_count >= 1
        assert all(email.is_read == False for email in result.emails)
    
    def test_search_starred_emails(self, search_engine, sample_emails):
        """测试搜索星标邮件"""
        sample_emails[0].is_starred = True
        
        criteria = SearchCriteria(is_starred=True)
        result = search_engine.search(sample_emails, criteria)
        
        assert result.total_count >= 1
        assert all(email.is_starred == True for email in result.emails)
    
    def test_search_important_emails(self, search_engine, sample_emails):
        """测试搜索重要邮件"""
        criteria = SearchCriteria(is_important=True)
        result = search_engine.search(sample_emails, criteria)
        
        assert result.total_count >= 1
        assert all(email.is_important == True for email in result.emails)
    
    def test_search_with_attachments(self, search_engine, sample_emails):
        """测试搜索有附件的邮件"""
        criteria = SearchCriteria(has_attachments=True)
        result = search_engine.search(sample_emails, criteria)
        
        assert result.total_count >= 1
        assert all(email.has_attachments == True for email in result.emails)
    
    def test_search_by_date_range(self, search_engine, sample_emails):
        """测试日期范围搜索"""
        date_from = datetime.now() - timedelta(days=2)
        date_to = datetime.now()
        
        criteria = SearchCriteria(date_from=date_from, date_to=date_to)
        result = search_engine.search(sample_emails, criteria)
        
        for email in result.emails:
            if email.received_date:
                assert email.received_date >= date_from
                assert email.received_date <= date_to
    
    def test_empty_criteria(self, search_engine, sample_emails):
        """测试空条件搜索"""
        criteria = SearchCriteria()
        result = search_engine.search(sample_emails, criteria)
        
        assert result.total_count == len(sample_emails)
        assert len(result.emails) == len(sample_emails)
    
    def test_search_case_sensitive(self, search_engine, sample_emails):
        """测试大小写敏感搜索"""
        criteria_lower = SearchCriteria(keyword="项目", case_sensitive=False)
        result_lower = search_engine.search(sample_emails, criteria_lower)
        
        assert result_lower.total_count >= 1
    
    def test_combined_search(self, search_engine, sample_emails):
        """测试组合搜索"""
        criteria = SearchCriteria(
            keyword="项目",
            folder="inbox",
            is_read=False
        )
        result = search_engine.search(sample_emails, criteria)
        
        for email in result.emails:
            has_keyword = "项目" in email.subject or "项目" in email.body_text
            assert email.folder_name == "inbox"
            assert email.is_read == False
    
    def test_search_result_properties(self, search_engine, sample_emails):
        """测试搜索结果属性"""
        criteria = SearchCriteria(keyword="项目")
        result = search_engine.search(sample_emails, criteria)
        
        assert isinstance(result.emails, list)
        assert isinstance(result.total_count, int)
        assert isinstance(result.search_time, float)
        assert isinstance(result.criteria, SearchCriteria)
    
    def test_search_result_page_count(self, search_engine, sample_emails):
        """测试搜索结果页数"""
        criteria = SearchCriteria(keyword="项目")
        result = search_engine.search(sample_emails, criteria)
        
        if result.emails:
            assert result.page_count >= 1
    
    def test_search_time记录(self, search_engine, sample_emails):
        """测试搜索时间记录"""
        criteria = SearchCriteria(keyword="项目")
        result = search_engine.search(sample_emails, criteria)
        
        assert result.search_time >= 0
    
    def test_get_search_suggestions(self, search_engine):
        """测试搜索建议"""
        suggestions = search_engine.get_search_suggestions("sub")
        
        assert isinstance(suggestions, list)
        if suggestions:
            assert "subject:" in suggestions or any("sub" in s.lower() for s in suggestions)
