"""邮件客户端模块"""

import re
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any, Tuple, TYPE_CHECKING
import json
import pickle
import importlib

from ..models.email import Email
from ..models.folder import Folder
from ..domain.enums import FolderType, ExportFormat, SYSTEM_FOLDERS
from ..utils.config import Config
from ..utils.logger import Logger
from ..utils.helpers import Helpers
from ..utils.validators import validate_email_id, validate_folder_name, validate_search_query
from .indexed_cache import IndexedEmailCache
from .batch_operations import BatchOperations

if TYPE_CHECKING:
    from ..interfaces.protocols import ILogger, IConfig, IEmailCache


class EmailManager:
    """邮件管理类

    使用 IndexedEmailCache 实现高效的邮件查询：
    - O(1) 按文件夹、发件人查询
    - 倒排索引支持关键词搜索
    - 延迟保存减少 I/O

    支持依赖注入：可通过构造函数注入 config、logger 和 cache。
    """

    def __init__(
        self,
        config: Optional['IConfig'] = None,
        logger: Optional['ILogger'] = None,
        cache: Optional['IEmailCache'] = None
    ):
        """初始化邮件管理器

        Args:
            config: 可选的配置对象，不提供则使用默认 Config
            logger: 可选的日志记录器，不提供则使用默认 Logger
            cache: 可选的邮件缓存，不提供则使用默认 IndexedEmailCache
        """
        self.config = config or Config()
        self.logger = logger or Logger()
        self._emails: Dict[str, Email] = {}

        # 使用索引缓存替代简单字典（支持注入）
        # 注意：类型标注为 IndexedEmailCache 以支持访问 _emails 私有属性
        self._indexed_cache: IndexedEmailCache = cache if isinstance(cache, IndexedEmailCache) else (cache or IndexedEmailCache(logger=self.logger))  # type: ignore
        self._last_sync: Optional[datetime] = None

        self._setup_directories()
        self._load_cache()

        # 初始化批量操作（需要在加载缓存后，传递 logger）
        self._batch_ops = BatchOperations(
            self._indexed_cache,
            self._save_cache,
            logger=self.logger
        )

    @property
    def _email_cache(self) -> Dict[str, Email]:
        """向后兼容：返回邮件字典视图"""
        return self._indexed_cache._emails
    
    def _setup_directories(self) -> None:
        """设置目录"""
        self.config.ensure_directories()
        self.email_cache_dir = self.config.cache_directory
        self.email_cache_dir.mkdir(parents=True, exist_ok=True)
    
    def _load_cache(self) -> None:
        """加载缓存"""
        if not self.config.get('email_client.cache_enabled', True):
            return

        cache_file = self.email_cache_dir / "email_cache.pkl"
        if cache_file.exists():
            try:
                with open(cache_file, 'rb') as f:
                    data = pickle.load(f)
                    emails = data.get('emails', [])
                    # 批量加载到索引缓存
                    self._indexed_cache.add_batch(emails)
                    self._last_sync = data.get('last_sync')
                self.logger.info(f"加载了 {self._indexed_cache.get_count()} 封邮件缓存")
            except Exception as e:
                self.logger.error(f"加载邮件缓存失败: {e}")

    def _save_cache(self) -> None:
        """保存缓存"""
        if not self.config.get('email_client.cache_enabled', True):
            return

        cache_file = self.email_cache_dir / "email_cache.pkl"
        try:
            data = {
                'emails': list(self._indexed_cache._emails.values()),
                'last_sync': self._last_sync
            }
            with open(cache_file, 'wb') as f:
                pickle.dump(data, f)
            self.logger.debug("邮件缓存已保存")
        except Exception as e:
            self.logger.error(f"保存邮件缓存失败: {e}")
    
    def connect(self) -> bool:
        """连接到邮件存储"""
        data_dir = self.config.data_directory
        
        if not data_dir.exists():
            self.logger.warning(f"邮件数据目录不存在: {data_dir}")
            self.logger.info("请在 config.yaml 中设置正确的 data_directory")
            return False
        
        self.logger.info(f"邮件数据目录: {data_dir}")
        return True
    
    def get_folders(self) -> List[Folder]:
        """获取所有文件夹"""
        folders = self._detect_folders()
        
        for folder in folders:
            self._update_folder_stats(folder)
        
        return folders
    
    def _detect_folders(self) -> List[Folder]:
        """检测文件夹结构"""
        folders = []

        # 使用枚举创建系统文件夹
        system_folders = [
            Folder(
                name=ft.value,
                folder_type=ft.value,
                icon=ft.icon,
                is_system=True,
                sort_order=i
            )
            for i, ft in enumerate(SYSTEM_FOLDERS)
        ]

        folders.extend(system_folders)
        
        custom_folders = self._load_custom_folders()
        folders.extend(custom_folders)
        
        return folders
    
    def _load_custom_folders(self) -> List[Folder]:
        """加载自定义文件夹"""
        custom_folders = []
        
        folders_file = self.config.cache_directory / "custom_folders.json"
        if folders_file.exists():
            try:
                with open(folders_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for folder_data in data:
                        custom_folders.append(Folder.from_dict(folder_data))
            except Exception as e:
                self.logger.error(f"加载自定义文件夹失败: {e}")
        
        return custom_folders
    
    def _update_folder_stats(self, folder: Folder) -> None:
        """更新文件夹统计信息（使用索引 O(1)）"""
        folder_emails = self._indexed_cache.get_by_folder(folder.name)
        folder.email_count = len(folder_emails)
        folder.unread_count = self._indexed_cache.get_unread_count(folder.name)

    def get_emails(self, folder_name: Optional[str] = None,
                  page: int = 1,
                  page_size: Optional[int] = None) -> Tuple[List[Email], int]:
        """获取邮件列表（使用索引 O(1)）"""
        if page_size is None:
            page_size = self.config.get('display.page_size', 25) or 25

        if folder_name:
            # 使用文件夹索引 O(1)
            emails, total = self._indexed_cache.get_by_folder_paginated(
                folder_name, page, page_size
            )
            return emails, total
        else:
            # 获取所有邮件（已按日期排序）
            emails = self._indexed_cache.get_all()
            total = len(emails)
            start = (page - 1) * page_size
            end = start + page_size
            return emails[start:end], total

    @validate_email_id('email_id')
    def get_email(self, email_id: str) -> Optional[Email]:
        """获取邮件详情 O(1)"""
        return self._indexed_cache.get(email_id)

    @validate_search_query('keyword')
    def search_emails(self, keyword: str,
                     folder: Optional[str] = None,
                     page: int = 1,
                     page_size: Optional[int] = None) -> Tuple[List[Email], int]:
        """搜索邮件（使用倒排索引）"""
        if page_size is None:
            page_size = self.config.get('search.default_page_size', 50)

        # 使用索引搜索
        emails = self._indexed_cache.search(
            keyword=keyword,
            folder=folder
        )

        total = len(emails)
        start = (page - 1) * page_size
        end = start + page_size

        return emails[start:end], total
    
    @validate_email_id('email_id')
    @validate_folder_name('target_folder')
    def move_email(self, email_id: str, target_folder: str) -> bool:
        """移动邮件到目标文件夹（使用批量操作，延迟保存）"""
        return self._batch_ops.move_email(email_id, target_folder)

    @validate_email_id('email_id')
    def delete_email(self, email_id: str, permanent: bool = False) -> bool:
        """删除邮件（使用批量操作，延迟保存）"""
        return self._batch_ops.delete_email(email_id, permanent)

    def mark_as_read(self, email_id: str) -> bool:
        """标记为已读（使用批量操作，延迟保存）"""
        return self._batch_ops.mark_as_read(email_id)

    def mark_as_unread(self, email_id: str) -> bool:
        """标记为未读（使用批量操作，延迟保存）"""
        return self._batch_ops.mark_as_unread(email_id)

    def toggle_star(self, email_id: str) -> bool:
        """切换星标状态（使用批量操作，延迟保存）"""
        return self._batch_ops.toggle_star(email_id)

    def toggle_important(self, email_id: str) -> bool:
        """切换重要状态（使用批量操作，延迟保存）"""
        return self._batch_ops.toggle_important(email_id)

    def sync_emails(self, full_sync: bool = False) -> int:
        """同步邮件

        Args:
            full_sync: True=全量同步，False=增量同步（默认）

        Returns:
            同步的邮件数量
        """
        self.logger.info("开始同步邮件...")

        if not self.connect():
            return 0

        # 增量同步：只加载新邮件
        if not full_sync and self._last_sync is not None:
            new_emails = self._load_emails_since(self._last_sync)
        else:
            new_emails = self._load_emails_from_storage()

        # 使用批量添加
        synced_count = self._indexed_cache.add_batch(new_emails)

        self._last_sync = datetime.now()
        self._save_cache()

        self.logger.info(f"同步完成: 新增 {synced_count} 封邮件")
        return synced_count

    def _load_emails_since(self, since: datetime) -> List[Email]:
        """从数据库加载指定时间后的邮件（增量同步）"""
        emails = []
        data_dir = self.config.data_directory

        import sqlite3
        import json as json_module

        since_timestamp = int(since.timestamp() * 1000)

        for account_dir in data_dir.iterdir():
            if not account_dir.is_dir():
                continue

            mail_db_path = account_dir / "mail.db"
            if not mail_db_path.exists():
                continue

            try:
                conn = sqlite3.connect(str(mail_db_path))
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()

                # 增量查询：只获取新邮件
                cursor.execute("""
                    SELECT LocalId, RemoteId, OrigDate, ReceivedDate, DeleteDate,
                           Size, HasAttachments, Starred, Unread, Deleted,
                           Mailbox, Subject, Summary, Froms, Sender,
                           Tos, Ccs, Bccs, ReplyTos, MessageId, Topicid
                    FROM MailMeta
                    WHERE Deleted = 0 AND ReceivedDate > ?
                    ORDER BY ReceivedDate DESC
                """, (since_timestamp,))

                for row in cursor.fetchall():
                    email = self._parse_email_row(row, json_module)
                    if email:
                        emails.append(email)

                conn.close()

            except Exception as e:
                self.logger.warning(f"增量读取邮箱数据库失败: {account_dir.name}, {e}")

        return emails
    
    def _load_emails_from_storage(self) -> List[Email]:
        """从SQLite数据库加载邮件"""
        emails = []
        data_dir = self.config.data_directory

        import sqlite3
        import json as json_module

        for account_dir in data_dir.iterdir():
            if not account_dir.is_dir():
                continue

            mail_db_path = account_dir / "mail.db"
            if not mail_db_path.exists():
                continue

            try:
                conn = sqlite3.connect(str(mail_db_path))
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT LocalId, RemoteId, OrigDate, ReceivedDate, DeleteDate,
                           Size, HasAttachments, Starred, Unread, Deleted,
                           Mailbox, Subject, Summary, Froms, Sender,
                           Tos, Ccs, Bccs, ReplyTos, MessageId, Topicid
                    FROM MailMeta
                    WHERE Deleted = 0
                    ORDER BY ReceivedDate DESC
                """)

                for row in cursor.fetchall():
                    email = self._parse_email_row(row, json_module)
                    if email:
                        emails.append(email)

                conn.close()

            except Exception as e:
                self.logger.warning(f"读取邮箱数据库失败: {account_dir.name}, {e}")

        return emails

    def _parse_email_row(self, row, json_module) -> Optional[Email]:
        """解析数据库行为 Email 对象"""
        try:
            email = Email()
            email.email_id = str(row['LocalId'])
            email.message_id = row['RemoteId']
            email.subject = row['Subject'] or ""
            email.size = row['Size'] or 0
            email.folder_name = row['Mailbox'] or "inbox"
            email.is_read = not bool(row['Unread'])
            email.is_starred = bool(row['Starred'])
            email.has_attachments = bool(row['HasAttachments'])

            if row['ReceivedDate']:
                email.received_date = datetime.fromtimestamp(row['ReceivedDate'] / 1000)

            if row['OrigDate']:
                email.sent_date = datetime.fromtimestamp(row['OrigDate'] / 1000)

            froms = row['Froms']
            if froms:
                try:
                    from_data = json_module.loads(froms)
                    email.sender_email = from_data.get('mail', '')
                    email.sender_name = from_data.get('name', '')
                except (json_module.JSONDecodeError, TypeError, AttributeError) as e:
                    self.logger.debug(f"解析发件人数据失败: {e}")

            tos = row['Tos']
            if tos:
                try:
                    tos_data = json_module.loads(tos)
                    email.recipients = [t.get('mail', t.get('name', '')) for t in tos_data]
                except (json_module.JSONDecodeError, TypeError, AttributeError) as e:
                    self.logger.debug(f"解析收件人数据失败: {e}")

            ccs = row['Ccs']
            if ccs:
                try:
                    ccs_data = json_module.loads(ccs)
                    email.cc = [c.get('mail', c.get('name', '')) for c in ccs_data]
                except (json_module.JSONDecodeError, TypeError, AttributeError) as e:
                    self.logger.debug(f"解析抄送数据失败: {e}")

            email.body_text = row['Summary'] or ""
            email.preview = Helpers.truncate_text(email.body_text, 100)

            return email

        except Exception as e:
            self.logger.warning(f"解析邮件数据失败: {e}")
            return None
    
    def _parse_email_file(self, file_path: Path) -> Optional[Email]:
        """解析邮件文件"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            email = Email()
            email.email_id = Helpers.generate_hash(file_path.read_bytes())
            email.raw_body = content
            
            subject_match = re.search(r'^Subject:\s*(.+)$', content, re.MULTILINE | re.IGNORECASE)
            if subject_match:
                email.subject = Helpers.clean_text(subject_match.group(1))
            
            from_match = re.search(r'^From:\s*(.+)$', content, re.MULTILINE | re.IGNORECASE)
            if from_match:
                sender = from_match.group(1)
                name, addr = Helpers.extract_names_from_email(sender)
                email.sender_name = name
                email.sender_email = addr
            
            to_match = re.search(r'^To:\s*(.+)$', content, re.MULTILINE | re.IGNORECASE)
            if to_match:
                email.recipients = [e.strip() for e in to_match.group(1).split(',')]
            
            date_match = re.search(r'^Date:\s*(.+)$', content, re.MULTILINE | re.IGNORECASE)
            if date_match:
                email.received_date = Helpers.parse_date(date_match.group(1))
            
            body_match = re.search(r'\n\n(.+)$', content, re.DOTALL)
            if body_match:
                email.body_text = body_match.group(1)[:1000]
                email.preview = Helpers.truncate_text(email.body_text, 100)
            
            return email
            
        except Exception as e:
            self.logger.error(f"解析邮件文件失败: {file_path}, {e}")
            return None
    
    def get_email_stats(self) -> Dict[str, Any]:
        """获取邮件统计信息"""
        # 使用索引缓存统计（O(1) 获取大部分统计）
        cache_stats = self._indexed_cache.get_stats()
        emails = list(self._indexed_cache._emails.values())

        stats = {
            'total_count': cache_stats['total_emails'],
            'unread_count': cache_stats['unread_count'],
            'starred_count': cache_stats['starred_count'],
            'important_count': cache_stats['important_count'],
            'has_attachment_count': cache_stats['has_attachments_count'],
            'total_size': sum(e.size for e in emails),
            'avg_size': 0,
            'by_folder': {},
            'by_sender': {},
        }

        if stats['total_count'] > 0:
            stats['avg_size'] = stats['total_size'] / stats['total_count']

        for email in emails:
            folder = email.folder_name
            stats['by_folder'][folder] = stats['by_folder'].get(folder, 0) + 1

            domain = email.sender_email.split('@')[-1] if '@' in email.sender_email else 'unknown'
            stats['by_sender'][domain] = stats['by_sender'].get(domain, 0) + 1

        return stats
    
    def export_emails(self, folder: Optional[str] = None,
                     format: str = 'csv',
                     output: str = 'emails') -> bool:
        """导出邮件

        Args:
            folder: 文件夹名称（可选）
            format: 导出格式，支持 'csv', 'json', 'txt' 或 ExportFormat 枚举
            output: 输出文件名（不含扩展名）
        """
        if folder:
            # 使用文件夹索引
            emails = self._indexed_cache.get_by_folder(folder)
        else:
            emails = self._indexed_cache.get_all()

        export_dir = self.config.export_directory
        export_dir.mkdir(parents=True, exist_ok=True)

        # 向后兼容：支持字符串和枚举两种格式
        if isinstance(format, str):
            export_format = ExportFormat.from_string(format)
        else:
            export_format = format

        # 使用枚举的扩展名属性
        output_path = export_dir / f"{output}{export_format.extension}"

        exporters = {
            ExportFormat.CSV: self._export_to_csv,
            ExportFormat.JSON: self._export_to_json,
            ExportFormat.TXT: self._export_to_txt,
        }

        exporter = exporters[export_format]
        return exporter(emails, output_path)
    
    def _export_to_csv(self, emails: List[Email], output_path: Path) -> bool:
        """导出为CSV格式"""
        try:
            import csv
            
            with open(output_path, 'w', encoding='utf-8-sig', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=[
                    'email_id', 'subject', 'sender_name', 'sender_email',
                    'received_date', 'folder_name', 'is_read', 'is_starred',
                    'is_important', 'has_attachments', 'size', 'preview'
                ])
                writer.writeheader()
                
                for email in emails:
                    writer.writerow({
                        'email_id': email.email_id,
                        'subject': email.subject,
                        'sender_name': email.sender_name,
                        'sender_email': email.sender_email,
                        'received_date': Helpers.format_date(email.received_date),
                        'folder_name': email.folder_name,
                        'is_read': email.is_read,
                        'is_starred': email.is_starred,
                        'is_important': email.is_important,
                        'has_attachments': email.has_attachments,
                        'size': email.size,
                        'preview': email.preview
                    })
            
            self.logger.info(f"已导出CSV: {output_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"导出CSV失败: {e}")
            return False
    
    def _export_to_json(self, emails: List[Email], output_path: Path) -> bool:
        """导出为JSON格式"""
        try:
            data = [email.to_dict() for email in emails]
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            self.logger.info(f"已导出JSON: {output_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"导出JSON失败: {e}")
            return False
    
    def _export_to_txt(self, emails: List[Email], output_path: Path) -> bool:
        """导出为TXT格式"""
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                for email in emails:
                    f.write("=" * 50 + "\n")
                    f.write(f"主题: {email.subject}\n")
                    f.write(f"发件人: {email.display_sender}\n")
                    f.write(f"收件人: {', '.join(email.recipients)}\n")
                    f.write(f"日期: {email.date_str}\n")
                    f.write(f"文件夹: {email.folder_name}\n")
                    f.write("-" * 50 + "\n")
                    f.write(f"{email.body_text}\n")
                    f.write("\n")
            
            self.logger.info(f"已导出TXT: {output_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"导出TXT失败: {e}")
            return False
    
    def batch_mark_as_read(self, email_ids: List[str]) -> int:
        """批量标记为已读（使用批量操作，单次保存）"""
        return self._batch_ops.mark_as_read_batch(email_ids)

    def batch_mark_as_unread(self, email_ids: List[str]) -> int:
        """批量标记为未读（使用批量操作，单次保存）"""
        return self._batch_ops.mark_as_unread_batch(email_ids)

    def batch_move(self, email_ids: List[str], target_folder: str) -> int:
        """批量移动邮件（使用批量操作，单次保存）"""
        return self._batch_ops.move_emails_batch(email_ids, target_folder)

    def batch_delete(self, email_ids: List[str], permanent: bool = False) -> int:
        """批量删除邮件（使用批量操作，单次保存）"""
        return self._batch_ops.delete_batch(email_ids, permanent)

    def batch_star(self, email_ids: List[str], starred: bool = True) -> int:
        """批量设置星标（使用批量操作，单次保存）"""
        return self._batch_ops.star_batch(email_ids, starred)

    def batch_important(self, email_ids: List[str], important: bool = True) -> int:
        """批量设置重要标记（使用批量操作，单次保存）"""
        return self._batch_ops.important_batch(email_ids, important)

    def empty_trash(self) -> int:
        """清空废纸篓"""
        return self._batch_ops.empty_trash()

    def flush_changes(self) -> None:
        """立即保存所有待处理的变更"""
        self._batch_ops.flush()

    def clear_cache(self) -> None:
        """清除缓存"""
        self._indexed_cache.clear()
        self._last_sync = None

        cache_file = self.email_cache_dir / "email_cache.pkl"
        if cache_file.exists():
            cache_file.unlink()

        self.logger.info("邮件缓存已清除")

    def rebuild_indexes(self) -> None:
        """重建索引"""
        self._indexed_cache.rebuild_indexes()

    def get_cache_stats(self) -> Dict[str, Any]:
        """获取缓存统计信息"""
        return self._indexed_cache.get_stats()
