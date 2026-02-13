# -*- coding: utf-8 -*-
"""
邮件处理系统源代码包

本包包含以下模块：
- email_fetcher: 邮件获取模块
- email_classifier: AI 分类模块
- email_summarizer: 摘要生成模块
- report_generator: 报告生成模块
- database: 数据库操作模块
- utils: 工具函数模块
"""

from .email_fetcher import EmailFetcher
from .email_classifier import EmailClassifier
from .email_summarizer import EmailSummarizer
from .report_generator import ReportGenerator
from .database import Database
from .utils import load_config, setup_logging

__version__ = "1.0.0"
__author__ = "Your Name"

__all__ = [
    "EmailFetcher",
    "EmailClassifier",
    "EmailSummarizer",
    "ReportGenerator",
    "Database",
    "load_config",
    "setup_logging",
]
