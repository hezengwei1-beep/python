# -*- coding: utf-8 -*-
"""
邮件分类器测试模块

测试 EmailClassifier 的分类功能
"""

import unittest
import sys
from pathlib import Path
from unittest.mock import Mock, patch

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils import load_categories


class TestEmailClassifier(unittest.TestCase):
    """邮件分类器测试类"""

    @classmethod
    def setUpClass(cls):
        """测试类初始化"""
        # 加载分类配置
        cls.categories = load_categories()

    def test_categories_loaded(self):
        """测试分类配置加载"""
        self.assertIn("categories", self.categories)
        self.assertGreater(len(self.categories["categories"]), 0)

    def test_category_structure(self):
        """测试分类结构完整性"""
        required_fields = ["name", "code", "keywords"]
        for cat in self.categories["categories"]:
            for field in required_fields:
                self.assertIn(
                    field, cat,
                    f"分类 {cat.get('name', 'unknown')} 缺少字段: {field}"
                )

    def test_category_codes(self):
        """测试分类代码"""
        expected_codes = ["NA_BIZ", "SERVICE_CENTER", "PARTS", "FINANCE", "OVERSEAS_WH"]
        actual_codes = [cat["code"] for cat in self.categories["categories"]]

        for code in expected_codes:
            self.assertIn(code, actual_codes, f"缺少分类代码: {code}")

    def test_global_priority_keywords(self):
        """测试全局优先级关键词"""
        self.assertIn("global_priority_keywords", self.categories)
        keywords = self.categories["global_priority_keywords"]
        self.assertGreater(len(keywords), 0)

        # 检查是否包含常见紧急关键词
        keywords_lower = [k.lower() for k in keywords]
        self.assertIn("urgent", keywords_lower)
        self.assertIn("紧急", keywords)


class TestQuickCategorize(unittest.TestCase):
    """快速分类测试"""

    @classmethod
    def setUpClass(cls):
        """测试类初始化"""
        cls.categories = load_categories()

    def _quick_categorize(self, subject: str, body: str) -> str:
        """模拟快速分类逻辑"""
        text = f"{subject} {body}".lower()

        for cat in self.categories.get("categories", []):
            keywords = cat.get("keywords", [])
            for keyword in keywords:
                if keyword.lower() in text:
                    return cat["code"]

        return "OTHER"

    def test_na_biz_classification(self):
        """测试北美业务分类"""
        result = self._quick_categorize(
            "North America Sales Report",
            "This is the monthly sales report for USA region."
        )
        self.assertEqual(result, "NA_BIZ")

    def test_service_center_classification(self):
        """测试服务中心分类"""
        result = self._quick_categorize(
            "RMA 申请审批",
            "客户送修笔记本电脑，需要更换主板。"
        )
        self.assertEqual(result, "SERVICE_CENTER")

    def test_parts_classification(self):
        """测试零配件分类"""
        result = self._quick_categorize(
            "库存补货申请",
            "SKU-12345 电池库存不足，请尽快采购。"
        )
        self.assertEqual(result, "PARTS")

    def test_finance_classification(self):
        """测试财务分类"""
        result = self._quick_categorize(
            "月度财务报表",
            "请审核本月发票和付款记录。"
        )
        self.assertEqual(result, "FINANCE")

    def test_overseas_wh_classification(self):
        """测试海外仓分类"""
        result = self._quick_categorize(
            "海外仓发货通知",
            "订单已从仓库发出，物流单号 1234567890。"
        )
        self.assertEqual(result, "OVERSEAS_WH")

    def test_other_classification(self):
        """测试其他分类"""
        result = self._quick_categorize(
            "午餐聚会通知",
            "周五中午团队聚餐。"
        )
        self.assertEqual(result, "OTHER")


class TestPriorityCheck(unittest.TestCase):
    """优先级检查测试"""

    @classmethod
    def setUpClass(cls):
        """测试类初始化"""
        cls.categories = load_categories()

    def _check_priority(self, subject: str, body: str) -> str:
        """模拟优先级检查逻辑"""
        text = f"{subject} {body}".lower()

        # 检查全局紧急关键词
        global_keywords = self.categories.get("global_priority_keywords", [])
        for keyword in global_keywords:
            if keyword.lower() in text:
                return "high"

        # 检查各分类的优先级关键词
        for cat in self.categories.get("categories", []):
            priority_keywords = cat.get("priority_keywords", [])
            for keyword in priority_keywords:
                if keyword.lower() in text:
                    return "high"

        return "medium"

    def test_urgent_keyword(self):
        """测试 urgent 关键词"""
        result = self._check_priority(
            "URGENT: System Down",
            "Production server is not responding."
        )
        self.assertEqual(result, "high")

    def test_chinese_urgent_keyword(self):
        """测试中文紧急关键词"""
        result = self._check_priority(
            "紧急：客户投诉",
            "请立即处理此问题。"
        )
        self.assertEqual(result, "high")

    def test_normal_email(self):
        """测试普通邮件"""
        result = self._check_priority(
            "Weekly Report",
            "Here is the weekly status report."
        )
        self.assertEqual(result, "medium")

    def test_complaint_keyword(self):
        """测试投诉关键词"""
        result = self._check_priority(
            "Customer Complaint",
            "This is a formal complaint about the service."
        )
        self.assertEqual(result, "high")


class TestDatabaseOperations(unittest.TestCase):
    """数据库操作测试"""

    def setUp(self):
        """每个测试前初始化"""
        from src.database import Database
        import tempfile

        # 使用临时数据库
        self.temp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.db = Database(self.temp_db.name)

    def tearDown(self):
        """每个测试后清理"""
        import os
        if hasattr(self, 'temp_db'):
            os.unlink(self.temp_db.name)

    def test_save_and_check_processed(self):
        """测试保存和检查处理状态"""
        email_data = {
            "message_id": "<test123@example.com>",
            "subject": "Test Email",
            "from_addr": "test@example.com",
            "category": "OTHER",
            "priority": "medium",
            "summary": "Test summary"
        }

        # 检查未处理状态
        self.assertFalse(self.db.is_processed(email_data["message_id"]))

        # 保存邮件
        self.db.save_email(email_data)

        # 检查已处理状态
        self.assertTrue(self.db.is_processed(email_data["message_id"]))

    def test_get_high_priority(self):
        """测试获取高优先级邮件"""
        # 添加高优先级邮件
        self.db.save_email({
            "message_id": "<high1@example.com>",
            "subject": "High Priority",
            "from_addr": "test@example.com",
            "date": "2025-01-31",
            "category": "NA_BIZ",
            "priority": "high",
            "summary": "Urgent issue"
        })

        # 添加普通邮件
        self.db.save_email({
            "message_id": "<normal1@example.com>",
            "subject": "Normal Email",
            "from_addr": "test@example.com",
            "date": "2025-01-31",
            "category": "OTHER",
            "priority": "medium",
            "summary": "Regular update"
        })

        high_priority = self.db.get_high_priority_emails(days=7)
        self.assertEqual(len(high_priority), 1)
        self.assertEqual(high_priority[0]["subject"], "High Priority")


if __name__ == "__main__":
    unittest.main(verbosity=2)
