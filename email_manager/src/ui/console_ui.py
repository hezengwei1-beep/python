"""控制台用户界面"""

import sys
import time
from datetime import datetime, timedelta
from typing import Optional, List, Tuple, Dict, Any, TYPE_CHECKING

from ..models.email import Email
from ..models.folder import Folder
from ..core.email_client import EmailManager
from ..core.folder_manager import FolderManager
from ..core.email_search import EmailSearch, SearchCriteria
from ..core.email_analytics import EmailAnalytics
from ..core.auto_organizer import AutoOrganizer
from ..core.rule_parser import RuleDSLError
from ..utils.config import Config
from ..utils.logger import Logger
from ..utils.helpers import Helpers

if TYPE_CHECKING:
    from ..interfaces.protocols import ILogger, IConfig


class ConsoleUI:
    """控制台用户界面类

    支持依赖注入：可通过构造函数注入所有管理器。
    自动处理循环依赖（FolderManager 需要 EmailManager 引用）。
    """

    def __init__(
        self,
        config: Optional['IConfig'] = None,
        logger: Optional['ILogger'] = None,
        email_manager: Optional[EmailManager] = None,
        folder_manager: Optional[FolderManager] = None,
        search_engine: Optional[EmailSearch] = None,
        analytics: Optional[EmailAnalytics] = None,
        auto_organizer: Optional[AutoOrganizer] = None
    ):
        """初始化控制台界面

        Args:
            config: 可选的配置对象
            logger: 可选的日志记录器
            email_manager: 可选的邮件管理器
            folder_manager: 可选的文件夹管理器
            search_engine: 可选的搜索引擎
            analytics: 可选的分析引擎
            auto_organizer: 可选的自动分类器
        """
        self.config = config or Config()
        self.logger = logger or Logger()

        # 创建管理器（支持注入或使用默认实例）
        self.email_manager = email_manager or EmailManager(
            config=self.config,
            logger=self.logger
        )
        self.folder_manager = folder_manager or FolderManager(
            config=self.config,
            logger=self.logger
        )
        self.search_engine = search_engine or EmailSearch(logger=self.logger)
        self.analytics = analytics or EmailAnalytics(logger=self.logger)

        # 解决循环依赖：注入 email_manager 到 folder_manager
        self.folder_manager.set_email_manager(self.email_manager)

        # 自动分类器（延迟初始化，需要 email_manager 的缓存）
        self.auto_organizer = auto_organizer or AutoOrganizer(
            cache=self.email_manager._indexed_cache,
            config=self.config,
            logger=self.logger,
        )

        self.current_folder: Optional[str] = None
        self.current_page: int = 1
        self.running: bool = False

    def start(self) -> None:
        """启动界面"""
        self.running = True

        if not self.email_manager.connect():
            print("无法连接到邮件存储，请检查配置文件中的 data_directory 设置")
            return

        self._sync_data()
        self._main_loop()

    def _main_loop(self) -> None:
        """主循环"""
        while self.running:
            try:
                self._display_status()
                command = input("\n请输入命令 (help 查看帮助): ").strip()

                if command:
                    self._execute_command(command)
            except KeyboardInterrupt:
                print("\n\n检测到中断信号，正在退出...")
                self.running = False
            except Exception as e:
                self.logger.error(f"执行命令时出错: {e}")
                print(f"错误: {e}")

    def _display_status(self) -> None:
        """显示状态信息"""
        print("\n" + "=" * 60)
        print("网易邮箱大师邮件管理工具")
        print("=" * 60)

        if self.current_folder:
            print(f"当前文件夹: {self.current_folder}")

        stats = self.email_manager.get_email_stats()
        print(f"邮件总数: {stats['total_count']} | 未读: {stats['unread_count']}")
        print("-" * 60)

    def _execute_command(self, command: str) -> None:
        """执行命令"""
        parts = command.split()
        cmd = parts[0].lower()
        args = parts[1:]

        commands = {
            'help': self._cmd_help,
            'exit': self._cmd_exit,
            'quit': self._cmd_exit,
            'list': self._cmd_list,
            'ls': self._cmd_list,
            'show': self._cmd_show,
            'view': self._cmd_show,
            'search': self._cmd_search,
            'find': self._cmd_search,
            'sync': self._cmd_sync,
            'move': self._cmd_move,
            'mv': self._cmd_move,
            'delete': self._cmd_delete,
            'rm': self._cmd_delete,
            'read': self._cmd_mark_read,
            'unread': self._cmd_mark_unread,
            'star': self._cmd_toggle_star,
            'important': self._cmd_toggle_important,
            'stats': self._cmd_stats,
            'folder': self._cmd_folder,
            'cd': self._cmd_cd,
            'export': self._cmd_export,
            'clear': self._cmd_clear_cache,
            'analytics': self._cmd_analytics,
            'top': self._cmd_top_senders,
            'trends': self._cmd_trends,
            'domains': self._cmd_domains,
            'batch': self._cmd_batch,
            'smart': self._cmd_smart_sort,
            'unread-list': self._cmd_list_unread,
            'starred-list': self._cmd_list_starred,
            'clean': self._cmd_clean_old,
            'classify': self._cmd_classify,
            'cls': self._cmd_classify,
        }

        if cmd in commands:
            commands[cmd](args)
        else:
            print(f"未知命令: {cmd}")
            print("输入 'help' 查看可用命令")

    def _cmd_help(self, args: List[str]) -> None:
        """显示帮助"""
        help_text = """
可用命令:
---------
help          - 显示此帮助信息
exit/quit     - 退出程序

邮件列表:
---------
list [folder]  - 列出邮件 (可选: 指定文件夹)
show <id>      - 显示邮件详情
search <词>    - 搜索邮件

邮件操作:
---------
read <id>      - 标记为已读
unread <id>    - 标记为未读
star <id>      - 切换星标
important <id> - 切换重要标记
move <id> <文件夹> - 移动邮件到文件夹
delete <id>    - 删除邮件

快捷列表:
---------
unread-list    - 列出所有未读邮件
starred-list   - 列出所有星标邮件

高级分析:
---------
analytics      - 邮件高级分析报告
top [n]        - TOP发件人排行榜 (默认10)
trends         - 邮件趋势统计
domains [n]    - 域名分布分析 (默认15)
smart          - 智能邮件分类

批量操作:
---------
batch read <文件夹>    - 文件夹全部标记为已读
batch unread <id列表>  - 批量标记为未读
batch star <id列表>    - 批量星标
batch delete <id列表>  - 批量删除
batch move <id列表> <文件夹> - 批量移动

系统操作:
---------
sync           - 同步邮件
stats          - 显示统计信息
export [格式]  - 导出邮件 (csv/json/txt)
clean [天数]   - 清理旧邮件 (默认365天)
clear          - 清除缓存

文件夹操作:
---------
folder list    - 列出所有文件夹
folder create <名称> - 创建文件夹
folder rename <id> <新名称> - 重命名文件夹
folder delete <id> - 删除文件夹
cd <文件夹>    - 切换到指定文件夹

自动分类:
---------
classify run [folder]       - 运行自动分类 (默认当前文件夹或inbox)
classify all                - 分类所有邮件
classify rules              - 查看所有分类规则
classify add <DSL>          - 添加 DSL 规则
classify remove <id>        - 删除规则
classify presets            - 查看预设分类
classify enable <id>        - 启用规则
classify disable <id>       - 禁用规则
classify realtime [on/off]  - 开关实时分类
classify work <域名列表>    - 设置工作域名
classify stats              - 查看分类统计
classify test <DSL>         - 测试规则（不执行动作）

分页操作:
---------
page <n>       - 跳转到指定页
prev           - 上一页
next           - 下一页
"""
        print(help_text)

    def _cmd_exit(self, args: List[str]) -> None:
        """退出"""
        print("正在退出...")
        self.running = False

    def _cmd_list(self, args: List[str]) -> None:
        """列出邮件"""
        folder = args[0] if args else self.current_folder

        page = self.current_page
        for i, arg in enumerate(args):
            if arg.isdigit():
                page = int(arg)
                if i > 0 and args[i-1] == 'page':
                    continue
                break

        emails, total = self.email_manager.get_emails(
            folder_name=folder,
            page=page
        )

        page_size = self.config.get('display.page_size', 25)
        total_pages = (total + page_size - 1) // page_size if total > 0 else 1

        print(f"\n文件夹: {folder or '所有邮件'} (第 {page}/{total_pages} 页, 共 {total} 封)")
        print("-" * 100)

        if not emails:
            print("没有邮件")
            return

        header = f"{'状态':<8} {'主题':<35} {'发件人':<20} {'日期':<12} {'大小':<8}"
        print(header)
        print("-" * 100)

        for email in emails:
            status = ""
            if not email.is_read:
                status += "未读"
            if email.is_starred:
                status += "★"
            if email.is_important:
                status += "!"
            if email.has_attachments:
                status += "📎"

            subject = Helpers.truncate_text(email.subject, 32)
            sender = Helpers.truncate_text(email.sender_name or email.sender_email, 18)
            date_str = email.date_str
            size_str = email.size_str

            print(f"{status:<8} {subject:<35} {sender:<20} {date_str:<12} {size_str:<8}")

        print("-" * 100)

        self.current_folder = folder
        self.current_page = page

        if total_pages > 1:
            print(f"页码: {page}/{total_pages}")
            print("使用 'page <n>' 切换页面")

    def _cmd_show(self, args: List[str]) -> None:
        """显示邮件详情"""
        if not args:
            print("请指定邮件ID")
            return

        email_id = args[0]
        email = self.email_manager.get_email(email_id)

        if not email:
            print(f"邮件不存在: {email_id}")
            return

        print("\n" + "=" * 80)
        print(f"主题: {email.subject}")
        print("=" * 80)
        print(f"发件人: {email.display_sender}")
        print(f"收件人: {', '.join(email.recipients)}")

        if email.cc:
            print(f"抄送: {', '.join(email.cc)}")

        print(f"日期: {email.date_str}")
        print(f"大小: {email.size_str}")
        print(f"文件夹: {email.folder_name}")

        status = []
        if email.is_read:
            status.append("已读")
        else:
            status.append("未读")
        if email.is_starred:
            status.append("星标")
        if email.is_important:
            status.append("重要")
        if email.has_attachments:
            status.append(f"附件({email.attachment_count})")

        print(f"状态: {', '.join(status)}")

        print("-" * 80)
        print("邮件正文:")
        print("-" * 80)
        print(email.body_text[:2000])

        if email.attachment_count > 0:
            print("-" * 80)
            print("附件:")
            for i, att in enumerate(email.attachments, 1):
                print(f"  {i}. {att.get('filename', '未知')} ({att.get('size', 0)} bytes)")

    def _cmd_search(self, args: List[str]) -> None:
        """搜索邮件"""
        if not args:
            print("请指定搜索关键词")
            return

        keyword = ' '.join(args)
        folder = self.current_folder

        emails, total = self.email_manager.search_emails(
            keyword=keyword,
            folder=folder
        )

        print(f"\n搜索结果: '{keyword}' (共 {total} 封)")
        print("-" * 100)

        if not emails:
            print("没有找到匹配的邮件")
            return

        header = f"{'状态':<8} {'主题':<35} {'发件人':<20} {'日期':<12} {'大小':<8}"
        print(header)
        print("-" * 100)

        for email in emails[:50]:
            status = ""
            if not email.is_read:
                status += "未读"
            if email.is_starred:
                status += "★"
            if email.is_important:
                status += "!"

            subject = Helpers.truncate_text(email.subject, 32)
            sender = Helpers.truncate_text(email.sender_name or email.sender_email, 18)
            date_str = email.date_str
            size_str = email.size_str

            print(f"{status:<8} {subject:<35} {sender:<20} {date_str:<12} {size_str:<8}")

        if total > 50:
            print(f"... 还有 {total - 50} 封邮件未显示")

    def _cmd_sync(self, args: List[str]) -> None:
        """同步邮件"""
        print("正在同步邮件...")
        count = self.email_manager.sync_emails()
        print(f"同步完成，新增 {count} 封邮件")

    def _cmd_move(self, args: List[str]) -> None:
        """移动邮件"""
        if len(args) < 2:
            print("用法: move <邮件ID> <目标文件夹>")
            return

        email_id = args[0]
        target_folder = args[1]

        if self.email_manager.move_email(email_id, target_folder):
            print(f"邮件已移动到: {target_folder}")
        else:
            print(f"移动失败: {email_id}")

    def _cmd_delete(self, args: List[str]) -> None:
        """删除邮件"""
        if not args:
            print("请指定邮件ID")
            return

        email_id = args[0]
        permanent = '-p' in args or '--permanent' in args

        if self.email_manager.delete_email(email_id, permanent):
            print("邮件已删除")
        else:
            print(f"删除失败: {email_id}")

    def _cmd_mark_read(self, args: List[str]) -> None:
        """标记为已读"""
        if not args:
            print("请指定邮件ID")
            return

        for email_id in args:
            if self.email_manager.mark_as_read(email_id):
                print(f"邮件已标记为已读: {email_id}")

    def _cmd_mark_unread(self, args: List[str]) -> None:
        """标记为未读"""
        if not args:
            print("请指定邮件ID")
            return

        for email_id in args:
            if self.email_manager.mark_as_unread(email_id):
                print(f"邮件已标记为未读: {email_id}")

    def _cmd_toggle_star(self, args: List[str]) -> None:
        """切换星标"""
        if not args:
            print("请指定邮件ID")
            return

        email_id = args[0]
        email = self.email_manager.get_email(email_id)

        if email:
            self.email_manager.toggle_star(email_id)
            status = "星标" if email.is_starred else "取消星标"
            print(f"邮件{status}: {email.subject}")

    def _cmd_toggle_important(self, args: List[str]) -> None:
        """切换重要标记"""
        if not args:
            print("请指定邮件ID")
            return

        email_id = args[0]
        email = self.email_manager.get_email(email_id)

        if email:
            self.email_manager.toggle_important(email_id)
            status = "重要" if email.is_important else "取消重要"
            print(f"邮件{status}: {email.subject}")

    def _cmd_stats(self, args: List[str]) -> None:
        """显示统计信息"""
        email_stats = self.email_manager.get_email_stats()
        folder_stats = self.folder_manager.get_folder_stats()

        print("\n邮件统计")
        print("=" * 40)
        print(f"总邮件数: {email_stats['total_count']}")
        print(f"未读邮件: {email_stats['unread_count']}")
        print(f"星标邮件: {email_stats['starred_count']}")
        print(f"重要邮件: {email_stats['important_count']}")
        print(f"有附件: {email_stats['has_attachment_count']}")
        print(f"总大小: {Helpers.format_size(email_stats['total_size'])}")
        print(f"平均大小: {Helpers.format_size(email_stats['avg_size'])}")

        print("\n文件夹统计")
        print("=" * 40)
        print(f"文件夹总数: {folder_stats['total_count']}")
        print(f"系统文件夹: {folder_stats['system_count']}")
        print(f"自定义文件夹: {folder_stats['custom_count']}")
        print(f"总邮件数: {folder_stats['total_emails']}")
        print(f"总未读: {folder_stats['total_unread']}")

    def _cmd_folder(self, args: List[str]) -> None:
        """文件夹操作"""
        if not args:
            self._cmd_folder(['list'])
            return

        subcmd = args[0].lower()

        if subcmd == 'list':
            folders = self.folder_manager.get_all_folders()

            print("\n文件夹列表")
            print("-" * 60)
            print(f"{'ID':<8} {'名称':<20} {'类型':<10} {'邮件数':<8} {'未读':<6}")
            print("-" * 60)

            for folder in folders:
                name = folder.display_name
                ftype = "系统" if folder.is_system else "自定义"
                print(f"{folder.folder_id[:8]:<8} {name:<20} {ftype:<10} {folder.email_count:<8} {folder.unread_count:<6}")

        elif subcmd == 'create':
            if len(args) < 2:
                print("用法: folder create <文件夹名>")
                return

            name = args[1]
            try:
                folder = self.folder_manager.create_folder(name)
                print(f"文件夹已创建: {name} (ID: {folder.folder_id})")
            except ValueError as e:
                print(f"创建失败: {e}")

        elif subcmd == 'rename':
            if len(args) < 3:
                print("用法: folder rename <文件夹ID> <新名称>")
                return

            folder_id = args[1]
            new_name = args[2]

            if self.folder_manager.rename_folder(folder_id, new_name):
                print(f"文件夹已重命名: {new_name}")
            else:
                print("重命名失败")

        elif subcmd == 'delete':
            if len(args) < 2:
                print("用法: folder delete <文件夹ID>")
                return

            folder_id = args[1]

            if self.folder_manager.delete_folder(folder_id):
                print("文件夹已删除")
            else:
                print("删除失败")

        else:
            print(f"未知子命令: {subcmd}")

    def _cmd_cd(self, args: List[str]) -> None:
        """切换文件夹"""
        if not args:
            self.current_folder = None
            print("已切换到根目录")
            return

        folder_name = args[0]

        if folder_name == '..':
            self.current_folder = None
            print("已切换到根目录")
            return

        folder = self.folder_manager.get_folder_by_name(folder_name)
        if folder:
            self.current_folder = folder_name
            self.current_page = 1
            print(f"已切换到文件夹: {folder.display_name}")
        else:
            print(f"文件夹不存在: {folder_name}")

    def _cmd_export(self, args: List[str]) -> None:
        """导出邮件"""
        format_type = args[0].lower() if args else 'csv'

        if format_type not in ['csv', 'json', 'txt']:
            print("不支持的格式，请使用: csv, json, txt")
            return

        folder = self.current_folder
        filename = f"emails_{folder}" if folder else "emails_all"

        if self.email_manager.export_emails(folder=folder, format=format_type, output=filename):
            print(f"邮件已导出: {filename}.{format_type}")
        else:
            print("导出失败")

    def _cmd_clear_cache(self, args: List[str]) -> None:
        """清除缓存"""
        confirm = input("确定要清除所有缓存吗? (y/n): ").lower()

        if confirm == 'y':
            self.email_manager.clear_cache()
            self.folder_manager.refresh_folders()
            print("缓存已清除")

    def _cmd_analytics(self, args: List[str]) -> None:
        """高级邮件分析"""
        print("\n" + "=" * 60)
        print("邮件高级分析")
        print("=" * 60)

        emails = list(self.email_manager._email_cache.values())
        if not emails:
            print("没有邮件数据")
            return

        analysis = self.analytics.analyze_emails(emails)

        overview = analysis.get('overview', {})
        print(f"\n📊 总览")
        print("-" * 40)
        print(f"总邮件数: {overview.get('total_count', 0)}")
        print(f"未读邮件: {overview.get('unread_count', 0)}")
        print(f"星标邮件: {overview.get('starred_count', 0)}")
        print(f"重要邮件: {overview.get('important_count', 0)}")
        print(f"有附件: {overview.get('has_attachment_count', 0)}")
        print(f"总大小: {overview.get('total_size_formatted', '0 B')}")
        print(f"平均大小: {overview.get('avg_size_formatted', '0 B')}")
        print(f"阅读率: {overview.get('read_rate', 0):.1f}%")

        read_rate = analysis.get('read_rate', {})
        print(f"\n📖 阅读状态")
        print("-" * 40)
        print(f"已读: {read_rate.get('read', 0)} ({read_rate.get('read_rate', 0):.1f}%)")
        print(f"未读: {read_rate.get('unread', 0)} ({read_rate.get('unread_rate', 0):.1f}%)")

        attachment_stats = analysis.get('attachment_stats', {})
        print(f"\n📎 附件统计")
        print("-" * 40)
        print(f"有附件邮件: {attachment_stats.get('total_with_attachments', 0)}")
        print(f"无附件邮件: {attachment_stats.get('total_without_attachments', 0)}")
        print(f"附件总大小: {attachment_stats.get('total_size_formatted', '0 B')}")

        by_folder = analysis.get('by_folder', [])
        print(f"\n📁 文件夹分布 (Top 5)")
        print("-" * 40)
        for i, folder in enumerate(by_folder[:5], 1):
            print(f"{i}. {folder.get('folder', '未知')}: {folder.get('total_count', 0)} 封 ({folder.get('percentage', 0):.1f}%)")

        by_domain = analysis.get('by_domain', [])[:5]
        if by_domain:
            print(f"\n🌐 域名分布 (Top 5)")
            print("-" * 40)
            for i, domain in enumerate(by_domain, 1):
                print(f"{i}. {domain.get('domain', '未知')}: {domain.get('count', 0)} 封")

    def _cmd_top_senders(self, args: List[str]) -> None:
        """显示TOP发件人"""
        n = int(args[0]) if args and args[0].isdigit() else 10

        emails = list(self.email_manager._email_cache.values())
        if not emails:
            print("没有邮件数据")
            return

        top_senders = self.analytics.get_top_senders(emails, n)

        print(f"\n🏆 TOP {n} 发件人")
        print("-" * 80)
        print(f"{'排名':<6} {'发件人':<35} {'邮件数':<8} {'未读':<6} {'占比':<8}")
        print("-" * 80)

        for i, sender in enumerate(top_senders, 1):
            email = sender.get('email', '')
            name = sender.get('name', '')
            display_name = name if name else email.split('@')[0]
            display_name = Helpers.truncate_text(display_name, 30)
            count = sender.get('count', 0)
            unread = sender.get('unread', 0)
            percentage = sender.get('percentage', 0)

            print(f"{i:<6} {display_name:<35} {count:<8} {unread:<6} {percentage:.1f}%")

    def _cmd_trends(self, args: List[str]) -> None:
        """显示邮件趋势"""
        emails = list(self.email_manager._email_cache.values())
        if not emails:
            print("没有邮件数据")
            return

        trends = self.analytics._analyze_trends(emails)

        print(f"\n📈 邮件趋势")
        print("=" * 50)

        period_names = {
            'today': '今天',
            'yesterday': '昨天',
            'this_week': '本周',
            'last_week': '上周',
            'this_month': '本月',
            'last_month': '上月',
            'older': '更早'
        }

        for period, data in trends.items():
            name = period_names.get(period, period)
            count = data.get('count', 0)
            unread = data.get('unread', 0)
            size = data.get('size_formatted', '0 B')
            print(f"{name:<10}: {count:>5} 封 | 未读: {unread:>3} | 大小: {size}")

    def _cmd_domains(self, args: List[str]) -> None:
        """显示域名分析"""
        n = int(args[0]) if args and args[0].isdigit() else 15

        emails = list(self.email_manager._email_cache.values())
        if not emails:
            print("没有邮件数据")
            return

        domains = self.analytics._analyze_domains(emails, n)

        print(f"\n🌐 域名分布 (Top {n})")
        print("-" * 60)
        print(f"{'排名':<6} {'域名':<30} {'邮件数':<8} {'未读':<6} {'发件人数':<8}")
        print("-" * 60)

        for i, domain in enumerate(domains, 1):
            name = domain.get('domain', '')
            count = domain.get('count', 0)
            unread = domain.get('unread', 0)
            senders = domain.get('unique_senders', 0)

            print(f"{i:<6} {name:<30} {count:<8} {unread:<6} {senders:<8}")

    def _cmd_batch(self, args: List[str]) -> None:
        """批量操作"""
        if not args:
            print("""
批量操作命令:
-----------
batch read <folder>   - 将文件夹所有邮件标记为已读
batch unread <ids>    - 批量标记为未读 (用逗号分隔ID)
batch star <ids>      - 批量星标 (用逗号分隔ID)
batch delete <ids>    - 批量删除 (用逗号分隔ID)
batch move <ids> <folder> - 批量移动到文件夹
""")
            return

        subcmd = args[0].lower()

        if subcmd == 'read' and len(args) > 1:
            folder = args[1]
            emails = [e for e in self.email_manager._email_cache.values()
                     if e.folder_name == folder]

            count = 0
            for email in emails:
                if not email.is_read:
                    self.email_manager.mark_as_read(email.email_id)
                    count += 1

            print(f"已将 {count} 封邮件标记为已读")

        elif subcmd in ['unread', 'star', 'delete'] and len(args) > 1:
            ids = args[1].split(',')

            count = 0
            for email_id in ids:
                email_id = email_id.strip()
                if subcmd == 'unread':
                    if self.email_manager.mark_as_unread(email_id):
                        count += 1
                elif subcmd == 'star':
                    email = self.email_manager.get_email(email_id)
                    if email:
                        self.email_manager.toggle_star(email_id)
                        count += 1
                elif subcmd == 'delete':
                    if self.email_manager.delete_email(email_id):
                        count += 1

            print(f"已处理 {count} 封邮件")

        elif subcmd == 'move' and len(args) > 2:
            ids = args[1].split(',')
            target_folder = args[2]

            count = 0
            for email_id in ids:
                email_id = email_id.strip()
                if self.email_manager.move_email(email_id, target_folder):
                    count += 1

            print(f"已将 {count} 封邮件移动到 {target_folder}")

        else:
            print("用法不正确，请查看 'batch' 命令帮助")

    def _cmd_smart_sort(self, args: List[str]) -> None:
        """智能分类"""
        emails = list(self.email_manager._email_cache.values())
        if not emails:
            print("没有邮件数据")
            return

        categories = {
            'newsletter': [],
            'social': [],
            'promotions': [],
            'work': [],
            'personal': [],
            'other': []
        }

        newsletter_domains = ['newsletter', 'mailchimp', 'substack', 'medium.com']
        social_domains = ['facebook', 'twitter', 'linkedin', 'weibo', 'zhihu']
        promotion_keywords = ['优惠', '促销', 'sale', 'discount', '免费', '限时']

        for email in emails:
            domain = email.sender_email.split('@')[-1].lower() if '@' in email.sender_email else ''
            subject = email.subject.lower()

            categorized = False

            for nd in newsletter_domains:
                if nd in domain:
                    categories['newsletter'].append(email)
                    categorized = True
                    break

            if not categorized:
                for sd in social_domains:
                    if sd in domain:
                        categories['social'].append(email)
                        categorized = True
                        break

            if not categorized:
                for kw in promotion_keywords:
                    if kw in subject:
                        categories['promotions'].append(email)
                        categorized = True
                        break

            if not categorized:
                if '工作' in email.subject or '项目' in email.subject or 'task' in subject:
                    categories['work'].append(email)
                elif '个人' in email.subject or '家人' in email.subject or '朋友' in email.subject:
                    categories['personal'].append(email)
                else:
                    categories['other'].append(email)

        print(f"\n🧠 智能分类结果")
        print("=" * 50)
        print(f"📰 Newsletter: {len(categories['newsletter'])} 封")
        print(f"👥 社交媒体: {len(categories['social'])} 封")
        print(f"🏷️ 促销优惠: {len(categories['promotions'])} 封")
        print(f"💼 工作相关: {len(categories['work'])} 封")
        print(f"👤 个人邮件: {len(categories['personal'])} 封")
        print(f"📧 其他邮件: {len(categories['other'])} 封")

    def _cmd_list_unread(self, args: List[str]) -> None:
        """列出未读邮件"""
        page = int(args[0]) if args and args[0].isdigit() else 1
        page_size = self.config.get('display.page_size', 25)

        emails = [e for e in self.email_manager._email_cache.values() if not e.is_read]
        emails.sort(key=lambda e: e.received_date or datetime.min, reverse=True)

        total = len(emails)
        total_pages = (total + page_size - 1) // page_size if total > 0 else 1

        start = (page - 1) * page_size
        end = start + page_size
        page_emails = emails[start:end]

        print(f"\n未读邮件 (第 {page}/{total_pages} 页, 共 {total} 封)")
        print("-" * 100)

        if not page_emails:
            print("没有未读邮件")
            return

        header = f"{'ID':<8} {'主题':<35} {'发件人':<20} {'日期':<12}"
        print(header)
        print("-" * 100)

        for email in page_emails:
            subject = Helpers.truncate_text(email.subject, 32)
            sender = Helpers.truncate_text(email.sender_name or email.sender_email, 18)
            date_str = email.date_str

            print(f"{email.email_id[:8]:<8} {subject:<35} {sender:<20} {date_str:<12}")

    def _cmd_list_starred(self, args: List[str]) -> None:
        """列出星标邮件"""
        page = int(args[0]) if args and args[0].isdigit() else 1
        page_size = self.config.get('display.page_size', 25)

        emails = [e for e in self.email_manager._email_cache.values() if e.is_starred]
        emails.sort(key=lambda e: e.received_date or datetime.min, reverse=True)

        total = len(emails)
        total_pages = (total + page_size - 1) // page_size if total > 0 else 1

        start = (page - 1) * page_size
        end = start + page_size
        page_emails = emails[start:end]

        print(f"\n星标邮件 (第 {page}/{total_pages} 页, 共 {total} 封)")
        print("-" * 100)

        if not page_emails:
            print("没有星标邮件")
            return

        header = f"{'ID':<8} {'主题':<35} {'发件人':<20} {'日期':<12}"
        print(header)
        print("-" * 100)

        for email in page_emails:
            subject = Helpers.truncate_text(email.subject, 32)
            sender = Helpers.truncate_text(email.sender_name or email.sender_email, 18)
            date_str = email.date_str

            print(f"{email.email_id[:8]:<8} {subject:<35} {sender:<20} {date_str:<12}")

    def _cmd_clean_old(self, args: List[str]) -> None:
        """清理旧邮件"""
        days = int(args[0]) if args and args[0].isdigit() else 365

        cutoff = datetime.now() - timedelta(days=days)
        emails = list(self.email_manager._email_cache.values())

        old_emails = [e for e in emails if e.received_date and e.received_date < cutoff]

        if not old_emails:
            print(f"没有超过 {days} 天的邮件")
            return

        print(f"\n🧹 清理建议")
        print("=" * 50)
        print(f"超过 {days} 天的邮件: {len(old_emails)} 封")

        total_size = sum(e.size for e in old_emails)
        print(f"可释放空间: {Helpers.format_size(total_size)}")

        confirm = input(f"\n确定要删除这些邮件吗? (y/n): ").lower()

        if confirm == 'y':
            deleted = self.email_manager.batch_delete([e.email_id for e in old_emails])
            print(f"已删除 {deleted} 封旧邮件")

    # ==================== 自动分类命令 ====================

    def _cmd_classify(self, args: List[str]) -> None:
        """自动分类操作"""
        if not args:
            self._classify_help([])
            return

        subcmd = args[0].lower()
        sub_args = args[1:]

        subcmds = {
            'run': self._classify_run,
            'all': self._classify_all,
            'rules': self._classify_rules,
            'add': self._classify_add,
            'remove': self._classify_remove,
            'presets': self._classify_presets,
            'enable': self._classify_enable,
            'disable': self._classify_disable,
            'realtime': self._classify_realtime,
            'work': self._classify_work,
            'stats': self._classify_stats,
            'test': self._classify_test,
            'help': self._classify_help,
        }

        handler = subcmds.get(subcmd)
        if handler:
            handler(sub_args)
        else:
            print(f"未知子命令: {subcmd}")
            self._classify_help([])

    def _classify_help(self, args: List[str]) -> None:
        """显示分类帮助"""
        print("""
自动分类命令:
-----------
classify run [folder]       - 运行自动分类 (默认当前文件夹或inbox)
classify all                - 分类所有邮件
classify rules              - 查看所有分类规则
classify add <DSL>          - 添加 DSL 规则
classify remove <id>        - 删除规则
classify presets            - 查看预设分类
classify enable <id>        - 启用规则
classify disable <id>       - 禁用规则
classify realtime [on/off]  - 开关实时分类
classify work <域名列表>    - 设置工作域名 (空格分隔)
classify stats              - 查看分类统计
classify test <DSL>         - 测试规则 (不执行动作)

DSL 语法示例:
  from:newsletter@*         -> move:newsletters
  subject:促销|优惠          -> move:promotions, tag:promo
  domain:company.com        -> tag:work, important
  has_attachment:true        -> star
""")

    def _classify_run(self, args: List[str]) -> None:
        """分类指定文件夹"""
        folder = args[0] if args else (self.current_folder or 'inbox')

        print(f"\n正在分类文件夹 '{folder}' ...")

        results = self.auto_organizer.classify_folder(folder)

        matched = [r for r in results if r.has_matches]
        failed = [r for r in results if not r.success]

        print(f"\n分类完成")
        print("-" * 50)
        print(f"扫描邮件: {len(results)} 封")
        print(f"匹配规则: {matched_count} 封" if (matched_count := len(matched)) else "匹配规则: 0 封")
        print(f"执行失败: {len(failed)} 封" if failed else "全部成功")

        if matched:
            print(f"\n匹配详情:")
            print(f"{'邮件ID':<12} {'匹配规则':<20} {'执行动作':<30}")
            print("-" * 62)
            for r in matched[:20]:
                rule_ids = ', '.join(r.matched_rules[:2])
                actions = ', '.join(
                    f"{a.action_type.value}:{a.value}" if a.value else a.action_type.value
                    for a in r.actions_applied[:3]
                )
                print(f"{r.email_id[:12]:<12} {rule_ids:<20} {actions:<30}")

            if len(matched) > 20:
                print(f"... 还有 {len(matched) - 20} 封邮件未显示")

    def _classify_all(self, args: List[str]) -> None:
        """分类所有邮件"""
        print("\n正在分类所有邮件...")

        results = self.auto_organizer.classify_all()

        matched = [r for r in results if r.has_matches]
        failed = [r for r in results if not r.success]

        print(f"\n分类完成")
        print("-" * 50)
        print(f"扫描邮件: {len(results)} 封")
        print(f"匹配规则: {len(matched)} 封")
        if failed:
            print(f"执行失败: {len(failed)} 封")

    def _classify_rules(self, args: List[str]) -> None:
        """查看所有规则"""
        rules = self.auto_organizer.get_rules()

        if not rules:
            print("\n没有任何规则")
            return

        print(f"\n分类规则列表 (共 {len(rules)} 条)")
        print("-" * 90)
        print(f"{'ID':<16} {'名称':<20} {'优先级':<8} {'状态':<8} {'类型':<10} {'DSL':<28}")
        print("-" * 90)

        for rule in rules:
            rule_id = rule.rule_id[:14]
            name = Helpers.truncate_text(rule.name, 18)
            priority = str(rule.priority)
            status = "启用" if rule.enabled else "禁用"
            rtype = "预设" if rule.preset_category else "自定义"
            dsl = Helpers.truncate_text(self.auto_organizer.rule_to_dsl(rule), 26)

            print(f"{rule_id:<16} {name:<20} {priority:<8} {status:<8} {rtype:<10} {dsl:<28}")

    def _classify_add(self, args: List[str]) -> None:
        """添加 DSL 规则"""
        if not args:
            print("用法: classify add <DSL>")
            print("示例: classify add from:newsletter@* -> move:newsletters")
            return

        dsl = ' '.join(args)

        try:
            rule = self.auto_organizer.add_rule_from_dsl(dsl)
            print(f"\n规则已添加:")
            print(f"  ID: {rule.rule_id}")
            print(f"  名称: {rule.name}")
            print(f"  条件数: {len(rule.conditions)}")
            print(f"  动作数: {len(rule.actions)}")
        except RuleDSLError as e:
            print(f"DSL 解析失败: {e}")

    def _classify_remove(self, args: List[str]) -> None:
        """删除规则"""
        if not args:
            print("用法: classify remove <规则ID>")
            return

        rule_id = args[0]

        if self.auto_organizer.remove_rule(rule_id):
            print(f"规则已删除: {rule_id}")
        else:
            print(f"规则不存在: {rule_id}")

    def _classify_presets(self, args: List[str]) -> None:
        """查看预设分类"""
        preset_rules = self.auto_organizer.get_preset_rules()

        print(f"\n预设分类 (共 {len(preset_rules)} 种)")
        print("-" * 70)
        print(f"{'分类':<16} {'名称':<12} {'优先级':<8} {'状态':<8} {'说明':<26}")
        print("-" * 70)

        for rule in preset_rules:
            category = rule.preset_category
            cat_name = category.value if category else "unknown"
            display = category.display_name if category else "未知"
            priority = str(rule.priority)
            status = "启用" if rule.enabled else "禁用"
            desc = Helpers.truncate_text(rule.description, 24)

            print(f"{cat_name:<16} {display:<12} {priority:<8} {status:<8} {desc:<26}")

        work_domains = self.auto_organizer.get_work_domains()
        if work_domains:
            print(f"\n工作域名: {', '.join(work_domains)}")
        else:
            print("\n工作域名: 未配置 (使用 'classify work <域名>' 设置)")

    def _classify_enable(self, args: List[str]) -> None:
        """启用规则"""
        if not args:
            print("用法: classify enable <规则ID>")
            return

        rule_id = args[0]
        if self.auto_organizer.enable_rule(rule_id):
            print(f"规则已启用: {rule_id}")
        else:
            print(f"操作失败，规则不存在: {rule_id}")

    def _classify_disable(self, args: List[str]) -> None:
        """禁用规则"""
        if not args:
            print("用法: classify disable <规则ID>")
            return

        rule_id = args[0]
        if self.auto_organizer.disable_rule(rule_id):
            print(f"规则已禁用: {rule_id}")
        else:
            print(f"操作失败，规则不存在: {rule_id}")

    def _classify_realtime(self, args: List[str]) -> None:
        """切换实时分类"""
        if not args:
            status = "开启" if self.auto_organizer.is_realtime_enabled() else "关闭"
            print(f"实时分类状态: {status}")
            print("用法: classify realtime on/off")
            return

        toggle = args[0].lower()
        if toggle in ('on', '1', 'true', '开'):
            self.auto_organizer.enable_realtime()
            print("实时分类已开启")
        elif toggle in ('off', '0', 'false', '关'):
            self.auto_organizer.disable_realtime()
            print("实时分类已关闭")
        else:
            print("用法: classify realtime on/off")

    def _classify_work(self, args: List[str]) -> None:
        """设置工作域名"""
        if not args:
            domains = self.auto_organizer.get_work_domains()
            if domains:
                print(f"当前工作域名: {', '.join(domains)}")
            else:
                print("未配置工作域名")
            print("用法: classify work domain1.com domain2.com")
            return

        self.auto_organizer.set_work_domains(args)
        print(f"工作域名已设置: {', '.join(args)}")

    def _classify_stats(self, args: List[str]) -> None:
        """查看分类统计"""
        stats = self.auto_organizer.get_stats()

        print(f"\n分类统计")
        print("-" * 40)
        print(f"自定义规则: {stats['custom_rules_count']} 条")
        print(f"预设规则:   {stats['preset_rules_count']} 条")
        realtime = "开启" if stats['realtime_enabled'] else "关闭"
        print(f"实时分类:   {realtime}")

        if stats['work_domains']:
            print(f"工作域名:   {', '.join(stats['work_domains'])}")
        else:
            print(f"工作域名:   未配置")

    def _classify_test(self, args: List[str]) -> None:
        """测试 DSL 规则（不执行动作）"""
        if not args:
            print("用法: classify test <DSL>")
            print("示例: classify test from:newsletter@* -> move:newsletters")
            return

        dsl = ' '.join(args)

        try:
            rule = self.auto_organizer.parse_dsl(dsl)
        except RuleDSLError as e:
            print(f"DSL 解析失败: {e}")
            return

        print(f"\n规则解析成功:")
        print(f"  条件: {len(rule.conditions)} 个")
        for c in rule.conditions:
            print(f"    - {c.condition_type.value} {c.operator.value} {c.value}")
        print(f"  动作: {len(rule.actions)} 个")
        for a in rule.actions:
            print(f"    - {a.action_type.value}" + (f":{a.value}" if a.value else ""))

        # 在当前文件夹邮件中测试匹配
        folder = self.current_folder or 'inbox'
        emails = self.auto_organizer._cache.get_by_folder(folder)

        if not emails:
            print(f"\n文件夹 '{folder}' 中没有邮件可测试")
            return

        from ..core.rule_engine import RuleEngine
        engine = RuleEngine(self.logger)

        matched = [e for e in emails if engine.evaluate(e, rule)]

        print(f"\n测试结果 (文件夹: {folder}):")
        print(f"  扫描: {len(emails)} 封")
        print(f"  匹配: {len(matched)} 封")

        if matched:
            print(f"\n匹配的邮件:")
            for email in matched[:10]:
                subject = Helpers.truncate_text(email.subject, 35)
                sender = Helpers.truncate_text(email.sender_email, 25)
                print(f"  - {subject} ({sender})")

            if len(matched) > 10:
                print(f"  ... 还有 {len(matched) - 10} 封")

    def _sync_data(self) -> None:
        """同步数据"""
        print("正在加载数据...")

        self.email_manager.sync_emails()
        self.folder_manager.refresh_folders()

        stats = self.email_manager.get_email_stats()
        print(f"加载完成: {stats['total_count']} 封邮件")
