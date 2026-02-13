# -*- coding: utf-8 -*-
"""
数据库操作模块

使用 SQLite 存储邮件处理记录，避免重复处理
"""

import sqlite3
import logging
from pathlib import Path
from datetime import datetime
from typing import Any, Dict, List, Optional
from contextlib import contextmanager

logger = logging.getLogger("email_processor.database")


class Database:
    """
    邮件数据库管理类

    负责存储和查询邮件处理记录
    """

    def __init__(self, db_path: str | Path):
        """
        初始化数据库连接

        Args:
            db_path: 数据库文件路径
        """
        self.db_path = Path(db_path)

        # 确保目录存在
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        # 初始化数据库
        self._init_db()
        logger.info(f"数据库已初始化: {self.db_path}")

    def _init_db(self) -> None:
        """创建数据库表结构"""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # 创建邮件表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS emails (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    message_id TEXT UNIQUE NOT NULL,
                    subject TEXT,
                    from_addr TEXT,
                    to_addr TEXT,
                    date TEXT,
                    folder TEXT,
                    category TEXT,
                    priority TEXT,
                    summary TEXT,
                    key_points TEXT,
                    suggested_action TEXT,
                    needs_reply INTEGER DEFAULT 0,
                    deadline TEXT,
                    raw_body TEXT,
                    processed_at TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # 创建索引
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_message_id
                ON emails(message_id)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_date
                ON emails(date)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_category
                ON emails(category)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_priority
                ON emails(priority)
            """)

            conn.commit()

    @contextmanager
    def _get_connection(self):
        """
        获取数据库连接的上下文管理器

        Yields:
            sqlite3.Connection 对象
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # 支持按列名访问
        try:
            yield conn
        finally:
            conn.close()

    def is_processed(self, message_id: str) -> bool:
        """
        检查邮件是否已处理

        Args:
            message_id: 邮件的 Message-ID

        Returns:
            如果已处理返回 True
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT 1 FROM emails WHERE message_id = ?",
                (message_id,)
            )
            return cursor.fetchone() is not None

    def save_email(self, email_data: Dict[str, Any]) -> int:
        """
        保存邮件记录

        Args:
            email_data: 邮件数据字典，包含以下字段：
                - message_id: 邮件唯一标识
                - subject: 主题
                - from_addr: 发件人
                - to_addr: 收件人
                - date: 日期
                - folder: 文件夹
                - category: 分类
                - priority: 优先级
                - summary: 摘要
                - key_points: 要点（JSON 字符串）
                - suggested_action: 建议操作
                - needs_reply: 是否需要回复
                - deadline: 截止日期
                - raw_body: 原始正文

        Returns:
            插入记录的 ID
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # 转换 key_points 列表为字符串
            key_points = email_data.get("key_points", [])
            if isinstance(key_points, list):
                import json
                key_points = json.dumps(key_points, ensure_ascii=False)

            cursor.execute("""
                INSERT OR REPLACE INTO emails (
                    message_id, subject, from_addr, to_addr, date, folder,
                    category, priority, summary, key_points, suggested_action,
                    needs_reply, deadline, raw_body, processed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                email_data.get("message_id"),
                email_data.get("subject"),
                email_data.get("from_addr"),
                email_data.get("to_addr"),
                email_data.get("date"),
                email_data.get("folder"),
                email_data.get("category"),
                email_data.get("priority"),
                email_data.get("summary"),
                key_points,
                email_data.get("suggested_action"),
                1 if email_data.get("needs_reply") else 0,
                email_data.get("deadline"),
                email_data.get("raw_body"),
                datetime.now().isoformat()
            ))

            conn.commit()
            logger.debug(f"已保存邮件: {email_data.get('subject', 'N/A')}")
            return cursor.lastrowid or 0

    def get_emails_by_date_range(
        self,
        start_date: str,
        end_date: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        获取指定日期范围内的邮件

        Args:
            start_date: 开始日期 (YYYY-MM-DD)
            end_date: 结束日期 (YYYY-MM-DD)，默认为今天

        Returns:
            邮件记录列表
        """
        if end_date is None:
            end_date = datetime.now().strftime("%Y-%m-%d")

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM emails
                WHERE date(date) BETWEEN ? AND ?
                ORDER BY date DESC
            """, (start_date, end_date))

            return [dict(row) for row in cursor.fetchall()]

    def get_emails_by_category(self, category: str) -> List[Dict[str, Any]]:
        """
        获取指定分类的邮件

        Args:
            category: 分类代码

        Returns:
            邮件记录列表
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM emails WHERE category = ? ORDER BY date DESC",
                (category,)
            )
            return [dict(row) for row in cursor.fetchall()]

    def get_high_priority_emails(
        self,
        days: int = 7
    ) -> List[Dict[str, Any]]:
        """
        获取高优先级邮件

        Args:
            days: 最近多少天

        Returns:
            高优先级邮件列表
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM emails
                WHERE priority = 'high'
                AND date(date) >= date('now', ?)
                ORDER BY date DESC
            """, (f"-{days} days",))

            return [dict(row) for row in cursor.fetchall()]

    def get_emails_needing_reply(
        self,
        days: int = 7
    ) -> List[Dict[str, Any]]:
        """
        获取需要回复的邮件

        Args:
            days: 最近多少天

        Returns:
            需要回复的邮件列表
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM emails
                WHERE needs_reply = 1
                AND date(date) >= date('now', ?)
                ORDER BY
                    CASE priority
                        WHEN 'high' THEN 1
                        WHEN 'medium' THEN 2
                        ELSE 3
                    END,
                    date DESC
            """, (f"-{days} days",))

            return [dict(row) for row in cursor.fetchall()]

    def get_category_summary(
        self,
        days: int = 7
    ) -> List[Dict[str, Any]]:
        """
        获取分类统计摘要

        Args:
            days: 最近多少天

        Returns:
            各分类的邮件数量
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT
                    category,
                    COUNT(*) as count,
                    SUM(CASE WHEN priority = 'high' THEN 1 ELSE 0 END) as high_priority,
                    SUM(CASE WHEN needs_reply = 1 THEN 1 ELSE 0 END) as needs_reply
                FROM emails
                WHERE date(date) >= date('now', ?)
                GROUP BY category
                ORDER BY count DESC
            """, (f"-{days} days",))

            return [dict(row) for row in cursor.fetchall()]

    def get_recent_emails(self, limit: int = 50) -> List[Dict[str, Any]]:
        """
        获取最近处理的邮件

        Args:
            limit: 返回数量限制

        Returns:
            邮件记录列表
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM emails
                ORDER BY processed_at DESC
                LIMIT ?
            """, (limit,))

            return [dict(row) for row in cursor.fetchall()]

    def get_total_count(self, days: Optional[int] = None) -> int:
        """
        获取邮件总数

        Args:
            days: 最近多少天，None 表示全部

        Returns:
            邮件总数
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()

            if days is not None:
                cursor.execute("""
                    SELECT COUNT(*) FROM emails
                    WHERE date(date) >= date('now', ?)
                """, (f"-{days} days",))
            else:
                cursor.execute("SELECT COUNT(*) FROM emails")

            result = cursor.fetchone()
            return result[0] if result else 0

    def delete_old_records(self, days: int = 90) -> int:
        """
        删除旧记录

        Args:
            days: 保留最近多少天的记录

        Returns:
            删除的记录数
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                DELETE FROM emails
                WHERE date(processed_at) < date('now', ?)
            """, (f"-{days} days",))

            deleted = cursor.rowcount
            conn.commit()

            if deleted > 0:
                logger.info(f"已删除 {deleted} 条旧记录")

            return deleted

    def export_to_dict(self, days: int = 7) -> Dict[str, Any]:
        """
        导出数据为字典格式

        Args:
            days: 最近多少天

        Returns:
            包含所有数据的字典
        """
        return {
            "total_count": self.get_total_count(days),
            "category_summary": self.get_category_summary(days),
            "high_priority": self.get_high_priority_emails(days),
            "needs_reply": self.get_emails_needing_reply(days),
            "recent_emails": self.get_recent_emails(100)
        }
