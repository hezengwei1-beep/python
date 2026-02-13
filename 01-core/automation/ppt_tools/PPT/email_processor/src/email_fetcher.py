# -*- coding: utf-8 -*-
"""
邮件获取模块

通过 IMAP 协议连接邮箱服务器，获取和解析邮件
"""

import imaplib
import email
import logging
from email.header import decode_header
from email.utils import parsedate_to_datetime
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from pathlib import Path

logger = logging.getLogger("email_processor.fetcher")


class EmailFetcher:
    """
    邮件获取类

    负责连接 IMAP 服务器并获取邮件
    """

    def __init__(self, config: Dict[str, Any]):
        """
        初始化邮件获取器

        Args:
            config: 配置字典，包含邮箱服务器信息
        """
        self.config = config
        email_config = config.get("email", {})

        self.imap_server = email_config.get("imap_server", "")
        self.imap_port = email_config.get("imap_port", 993)
        self.use_ssl = email_config.get("use_ssl", True)
        self.username = email_config.get("username", "")
        self.password = email_config.get("password", "")
        self.folders = email_config.get("folders", ["INBOX"])

        self.connection: Optional[imaplib.IMAP4_SSL | imaplib.IMAP4] = None
        self._connected = False

        # 处理参数
        processing = config.get("processing", {})
        self.max_body_length = processing.get("max_body_length", 5000)

    def connect(self) -> bool:
        """
        连接到 IMAP 服务器

        Returns:
            连接成功返回 True
        """
        try:
            if self.use_ssl:
                self.connection = imaplib.IMAP4_SSL(
                    self.imap_server,
                    self.imap_port
                )
            else:
                self.connection = imaplib.IMAP4(
                    self.imap_server,
                    self.imap_port
                )

            # 登录
            self.connection.login(self.username, self.password)
            self._connected = True

            logger.info(f"已连接到邮箱服务器: {self.imap_server}")
            return True

        except imaplib.IMAP4.error as e:
            logger.error(f"IMAP 连接失败: {e}")
            return False
        except Exception as e:
            logger.error(f"连接邮箱时发生错误: {e}")
            return False

    def close(self) -> None:
        """关闭 IMAP 连接"""
        if self.connection and self._connected:
            try:
                self.connection.logout()
                logger.info("已断开邮箱连接")
            except Exception as e:
                logger.warning(f"断开连接时发生错误: {e}")
            finally:
                self._connected = False
                self.connection = None

    def fetch_recent(self, days: int = 7) -> List[Dict[str, Any]]:
        """
        获取最近 N 天的邮件

        Args:
            days: 获取最近多少天的邮件

        Returns:
            邮件列表，每封邮件为一个字典
        """
        if not self._connected:
            if not self.connect():
                return []

        all_emails: List[Dict[str, Any]] = []

        # 计算日期范围
        since_date = (datetime.now() - timedelta(days=days)).strftime("%d-%b-%Y")

        for folder in self.folders:
            try:
                folder_emails = self._fetch_from_folder(folder, since_date)
                all_emails.extend(folder_emails)
                logger.info(f"从 {folder} 获取了 {len(folder_emails)} 封邮件")
            except Exception as e:
                logger.error(f"从 {folder} 获取邮件失败: {e}")

        logger.info(f"共获取 {len(all_emails)} 封邮件")
        return all_emails

    def fetch_by_folder(self, folder: str, days: int = 7) -> List[Dict[str, Any]]:
        """
        从指定文件夹获取邮件

        Args:
            folder: 文件夹名称
            days: 获取最近多少天的邮件

        Returns:
            邮件列表
        """
        if not self._connected:
            if not self.connect():
                return []

        since_date = (datetime.now() - timedelta(days=days)).strftime("%d-%b-%Y")
        return self._fetch_from_folder(folder, since_date)

    def _fetch_from_folder(
        self,
        folder: str,
        since_date: str
    ) -> List[Dict[str, Any]]:
        """
        从指定文件夹获取邮件的内部方法

        Args:
            folder: 文件夹名称
            since_date: 起始日期

        Returns:
            邮件列表
        """
        if not self.connection:
            return []

        emails: List[Dict[str, Any]] = []

        try:
            # 选择文件夹
            status, _ = self.connection.select(folder, readonly=True)
            if status != "OK":
                logger.warning(f"无法选择文件夹: {folder}")
                return []

            # 搜索邮件
            search_criteria = f'(SINCE {since_date})'
            status, message_ids = self.connection.search(None, search_criteria)

            if status != "OK":
                logger.warning(f"搜索邮件失败: {folder}")
                return []

            # 解析邮件 ID 列表
            id_list = message_ids[0].split()
            logger.debug(f"在 {folder} 中找到 {len(id_list)} 封邮件")

            for msg_id in id_list:
                try:
                    email_data = self._fetch_email(msg_id, folder)
                    if email_data:
                        emails.append(email_data)
                except Exception as e:
                    logger.warning(f"解析邮件 {msg_id} 失败: {e}")

        except Exception as e:
            logger.error(f"获取文件夹 {folder} 中的邮件时出错: {e}")

        return emails

    def _fetch_email(
        self,
        msg_id: bytes,
        folder: str
    ) -> Optional[Dict[str, Any]]:
        """
        获取单封邮件详情

        Args:
            msg_id: 邮件 ID
            folder: 文件夹名称

        Returns:
            邮件数据字典
        """
        if not self.connection:
            return None

        status, msg_data = self.connection.fetch(msg_id, "(RFC822)")
        if status != "OK":
            return None

        for response_part in msg_data:
            if isinstance(response_part, tuple):
                msg = email.message_from_bytes(response_part[1])
                return self._parse_email(msg, folder)

        return None

    def _parse_email(
        self,
        msg: email.message.Message,
        folder: str
    ) -> Dict[str, Any]:
        """
        解析邮件对象

        Args:
            msg: email.message.Message 对象
            folder: 文件夹名称

        Returns:
            解析后的邮件数据字典
        """
        # 解析发件人
        from_header = msg.get("From", "")
        from_addr = self._decode_header(from_header)

        # 解析收件人
        to_header = msg.get("To", "")
        to_addr = self._decode_header(to_header)

        # 解析主题
        subject = self._decode_header(msg.get("Subject", ""))

        # 解析日期
        date_str = msg.get("Date", "")
        try:
            date = parsedate_to_datetime(date_str)
        except Exception:
            date = datetime.now()

        # 获取 Message-ID
        message_id = msg.get("Message-ID", f"<{hash(subject + from_addr)}>")

        # 解析正文
        body = self._get_email_body(msg)

        return {
            "message_id": message_id,
            "subject": subject,
            "from_addr": from_addr,
            "to_addr": to_addr,
            "date": date.isoformat() if date else "",
            "folder": folder,
            "body": body,
            "raw_body": body  # 保存原始正文用于数据库
        }

    def _decode_header(self, header: str) -> str:
        """
        解码邮件头

        支持多种编码格式，包括 UTF-8、GBK 等

        Args:
            header: 原始邮件头字符串

        Returns:
            解码后的字符串
        """
        if not header:
            return ""

        try:
            decoded_parts = decode_header(header)
            result = []

            for content, charset in decoded_parts:
                if isinstance(content, bytes):
                    # 尝试使用指定编码或常见编码
                    encodings = [charset] if charset else []
                    encodings.extend(["utf-8", "gbk", "gb2312", "iso-8859-1"])

                    decoded = None
                    for enc in encodings:
                        if enc:
                            try:
                                decoded = content.decode(enc)
                                break
                            except (UnicodeDecodeError, LookupError):
                                continue

                    if decoded is None:
                        decoded = content.decode("utf-8", errors="replace")

                    result.append(decoded)
                else:
                    result.append(content)

            return "".join(result)

        except Exception as e:
            logger.warning(f"解码邮件头失败: {e}")
            return str(header)

    def _get_email_body(self, msg: email.message.Message) -> str:
        """
        获取邮件正文

        处理 multipart 邮件，优先获取纯文本内容

        Args:
            msg: email.message.Message 对象

        Returns:
            邮件正文文本
        """
        body = ""

        if msg.is_multipart():
            # 处理 multipart 邮件
            for part in msg.walk():
                content_type = part.get_content_type()
                content_disposition = str(part.get("Content-Disposition", ""))

                # 跳过附件
                if "attachment" in content_disposition:
                    continue

                # 优先获取纯文本
                if content_type == "text/plain":
                    try:
                        payload = part.get_payload(decode=True)
                        if payload:
                            charset = part.get_content_charset() or "utf-8"
                            body = self._decode_payload(payload, charset)
                            break
                    except Exception as e:
                        logger.warning(f"解析纯文本正文失败: {e}")

                # 如果没有纯文本，使用 HTML
                elif content_type == "text/html" and not body:
                    try:
                        payload = part.get_payload(decode=True)
                        if payload:
                            charset = part.get_content_charset() or "utf-8"
                            body = self._decode_payload(payload, charset)
                            # 简单去除 HTML 标签
                            import re
                            body = re.sub(r'<[^>]+>', '', body)
                    except Exception as e:
                        logger.warning(f"解析 HTML 正文失败: {e}")
        else:
            # 非 multipart 邮件
            try:
                payload = msg.get_payload(decode=True)
                if payload:
                    charset = msg.get_content_charset() or "utf-8"
                    body = self._decode_payload(payload, charset)
            except Exception as e:
                logger.warning(f"解析邮件正文失败: {e}")

        # 截断过长的正文
        if len(body) > self.max_body_length:
            body = body[:self.max_body_length] + "...(内容已截断)"

        return body.strip()

    def _decode_payload(self, payload: bytes, charset: str) -> str:
        """
        解码邮件载荷

        Args:
            payload: 原始字节内容
            charset: 字符编码

        Returns:
            解码后的字符串
        """
        encodings = [charset, "utf-8", "gbk", "gb2312", "iso-8859-1"]

        for enc in encodings:
            try:
                return payload.decode(enc)
            except (UnicodeDecodeError, LookupError):
                continue

        return payload.decode("utf-8", errors="replace")

    def list_folders(self) -> List[str]:
        """
        列出邮箱中的所有文件夹

        Returns:
            文件夹名称列表
        """
        if not self._connected:
            if not self.connect():
                return []

        if not self.connection:
            return []

        folders = []
        try:
            status, folder_list = self.connection.list()
            if status == "OK":
                for folder_data in folder_list:
                    if folder_data:
                        # 解析文件夹名称
                        parts = folder_data.decode().split(' "/" ')
                        if len(parts) >= 2:
                            folder_name = parts[-1].strip('"')
                            folders.append(folder_name)
        except Exception as e:
            logger.error(f"获取文件夹列表失败: {e}")

        return folders

    def __enter__(self):
        """上下文管理器入口"""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器退出"""
        self.close()
        return False
