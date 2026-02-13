"""高级邮件统计分析模块"""

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple, TYPE_CHECKING
from enum import Enum

from ..models.email import Email
from ..utils.logger import Logger

if TYPE_CHECKING:
    from ..interfaces.protocols import ILogger


class TimeGroup(Enum):
    """时间分组类型"""
    HOUR = "hour"
    DAY = "day"
    WEEK = "week"
    MONTH = "month"


@dataclass
class SenderStats:
    """发件人统计"""
    email: str
    name: str
    count: int = 0
    unread_count: int = 0
    total_size: int = 0
    domains: List[str] = field(default_factory=list)


@dataclass
class TimeStats:
    """时间维度统计"""
    period: str
    count: int
    unread_count: int
    size: int


@dataclass
class FolderStats:
    """文件夹统计"""
    folder_name: str
    total_count: int
    unread_count: int
    size: int
    percentage: float


class EmailAnalytics:
    """邮件分析引擎

    支持依赖注入：可通过构造函数注入 logger。
    """

    def __init__(self, logger: Optional['ILogger'] = None):
        """初始化邮件分析引擎

        Args:
            logger: 可选的日志记录器，不提供则使用默认 Logger
        """
        self.logger = logger or Logger()

    def analyze_emails(self, emails: List[Email]) -> Dict[str, Any]:
        """综合分析邮件"""
        if not emails:
            return {}

        return {
            'overview': self._get_overview(emails),
            'by_sender': self._analyze_senders(emails),
            'by_time': self._analyze_time_distribution(emails),
            'by_folder': self._analyze_folders(emails),
            'by_domain': self._analyze_domains(emails),
            'read_rate': self._calculate_read_rate(emails),
            'attachment_stats': self._analyze_attachments(emails),
            'trends': self._analyze_trends(emails),
        }

    def _get_overview(self, emails: List[Email]) -> Dict[str, Any]:
        """获取总览信息"""
        total = len(emails)
        unread = sum(1 for e in emails if not e.is_read)
        starred = sum(1 for e in emails if e.is_starred)
        important = sum(1 for e in emails if e.is_important)
        with_attachments = sum(1 for e in emails if e.has_attachments)

        total_size = sum(e.size for e in emails)
        avg_size = total_size / total if total > 0 else 0

        date_range = None
        if emails:
            dates = [e.received_date for e in emails if e.received_date]
            if dates:
                date_range = {
                    'earliest': min(dates).isoformat(),
                    'latest': max(dates).isoformat(),
                    'days': (max(dates) - min(dates)).days + 1
                }

        return {
            'total_count': total,
            'unread_count': unread,
            'read_count': total - unread,
            'starred_count': starred,
            'important_count': important,
            'has_attachment_count': with_attachments,
            'total_size': total_size,
            'avg_size': avg_size,
            'total_size_formatted': self._format_size(total_size),
            'avg_size_formatted': self._format_size(avg_size),
            'read_rate': (total - unread) / total * 100 if total > 0 else 0,
            'date_range': date_range,
        }

    def _analyze_senders(self, emails: List[Email], top_n: int = 20) -> List[Dict[str, Any]]:
        """分析发件人"""
        sender_stats: Dict[str, Dict[str, Any]] = defaultdict(lambda: {
            'count': 0,
            'unread': 0,
            'size': 0,
            'name': '',
        })

        for email in emails:
            addr = email.sender_email
            if not addr:
                continue

            stats = sender_stats[addr]
            stats['count'] += 1
            stats['size'] += email.size
            if not email.is_read:
                stats['unread'] += 1
            if email.sender_name:
                stats['name'] = email.sender_name

        sorted_senders = sorted(
            sender_stats.items(),
            key=lambda x: x[1]['count'],
            reverse=True
        )[:top_n]

        result = []
        for email_addr, stats in sorted_senders:
            result.append({
                'email': email_addr,
                'name': stats['name'],
                'count': stats['count'],
                'unread': stats['unread'],
                'total_size': stats['size'],
                'size_formatted': self._format_size(stats['size']),
                'percentage': 0,
            })

        total = sum(s['count'] for s in sender_stats.values())
        for item in result:
            item['percentage'] = item['count'] / total * 100 if total > 0 else 0

        return result

    def _analyze_time_distribution(self, emails: List[Email],
                                   group: TimeGroup = TimeGroup.DAY) -> List[Dict[str, Any]]:
        """分析时间分布"""
        time_groups = defaultdict(lambda: {'count': 0, 'unread': 0, 'size': 0})

        for email in emails:
            if not email.received_date:
                continue

            if group == TimeGroup.HOUR:
                key = email.received_date.strftime('%Y-%m-%d %H:00')
            elif group == TimeGroup.DAY:
                key = email.received_date.strftime('%Y-%m-%d')
            elif group == TimeGroup.WEEK:
                week_start = email.received_date - timedelta(days=email.received_date.weekday())
                key = week_start.strftime('%Y-%m-%d')
            else:
                key = email.received_date.strftime('%Y-%m')

            time_groups[key]['count'] += 1
            time_groups[key]['size'] += email.size
            if not email.is_read:
                time_groups[key]['unread'] += 1

        sorted_times = sorted(time_groups.items(), key=lambda x: x[0])

        return [
            {
                'period': period,
                'count': stats['count'],
                'unread': stats['unread'],
                'size': stats['size'],
                'size_formatted': self._format_size(stats['size']),
            }
            for period, stats in sorted_times
        ]

    def _analyze_folders(self, emails: List[Email]) -> List[Dict[str, Any]]:
        """分析文件夹分布"""
        folder_stats = defaultdict(lambda: {'count': 0, 'unread': 0, 'size': 0})

        for email in emails:
            folder = email.folder_name or 'unknown'
            stats = folder_stats[folder]
            stats['count'] += 1
            stats['size'] += email.size
            if not email.is_read:
                stats['unread'] += 1

        total = len(emails)
        sorted_folders = sorted(
            folder_stats.items(),
            key=lambda x: x[1]['count'],
            reverse=True
        )

        result = []
        for folder_name, stats in sorted_folders:
            percentage = stats['count'] / total * 100 if total > 0 else 0
            result.append({
                'folder': folder_name,
                'total_count': stats['count'],
                'unread_count': stats['unread'],
                'total_size': stats['size'],
                'size_formatted': self._format_size(stats['size']),
                'percentage': percentage,
            })

        return result

    def _analyze_domains(self, emails: List[Email], top_n: int = 15) -> List[Dict[str, Any]]:
        """分析发件人域名"""
        domain_stats: Dict[str, Dict[str, Any]] = defaultdict(lambda: {
            'count': 0,
            'unread': 0,
            'senders': set()
        })

        for email in emails:
            if '@' not in email.sender_email:
                continue

            domain = email.sender_email.split('@')[-1].lower()
            stats = domain_stats[domain]
            stats['count'] += 1
            stats['senders'].add(email.sender_email)
            if not email.is_read:
                stats['unread'] += 1

        sorted_domains = sorted(
            domain_stats.items(),
            key=lambda x: x[1]['count'],
            reverse=True
        )[:top_n]

        total = len(emails)
        result = []
        for domain, stats in sorted_domains:
            result.append({
                'domain': domain,
                'count': stats['count'],
                'unread': stats['unread'],
                'unique_senders': len(stats['senders']),
                'percentage': stats['count'] / total * 100 if total > 0 else 0,
            })

        return result

    def _calculate_read_rate(self, emails: List[Email]) -> Dict[str, Any]:
        """计算阅读率"""
        total = len(emails)
        read = sum(1 for e in emails if e.is_read)
        unread = total - read

        return {
            'total': total,
            'read': read,
            'unread': unread,
            'read_rate': read / total * 100 if total > 0 else 0,
            'unread_rate': unread / total * 100 if total > 0 else 0,
        }

    def _analyze_attachments(self, emails: List[Email]) -> Dict[str, Any]:
        """分析附件情况"""
        with_attachments = [e for e in emails if e.has_attachments]
        without_attachments = [e for e in emails if not e.has_attachments]

        total_size = sum(e.size for e in with_attachments)
        avg_size = total_size / len(with_attachments) if with_attachments else 0

        return {
            'total_with_attachments': len(with_attachments),
            'total_without_attachments': len(without_attachments),
            'percentage_with': len(with_attachments) / len(emails) * 100 if emails else 0,
            'total_attachment_size': total_size,
            'avg_attachment_size': avg_size,
            'total_size_formatted': self._format_size(total_size),
            'avg_size_formatted': self._format_size(avg_size),
        }

    def _analyze_trends(self, emails: List[Email]) -> Dict[str, Any]:
        """分析邮件趋势"""
        now = datetime.now()

        periods = {
            'today': (now - timedelta(days=0), now),
            'yesterday': (now - timedelta(days=1), now - timedelta(days=0)),
            'this_week': (now - timedelta(days=now.weekday()), now),
            'last_week': (now - timedelta(days=now.weekday() + 7), now - timedelta(days=now.weekday())),
            'this_month': (now.replace(day=1), now),
            'last_month': (now.replace(day=1) - timedelta(days=1), now.replace(day=1)),
            'older': (datetime.min, now.replace(day=1) - timedelta(days=1)),
        }

        trend_data = {}
        for period_name, (start, end) in periods.items():
            period_emails = [
                e for e in emails
                if e.received_date and start <= e.received_date <= end
            ]

            unread = sum(1 for e in period_emails if not e.is_read)
            total_size = sum(e.size for e in period_emails)

            trend_data[period_name] = {
                'count': len(period_emails),
                'unread': unread,
                'total_size': total_size,
                'size_formatted': self._format_size(total_size),
            }

        return trend_data

    def _format_size(self, size: float) -> str:
        """格式化大小"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} TB"

    def get_top_senders(self, emails: List[Email], n: int = 10) -> List[Dict[str, Any]]:
        """获取TOP发件人"""
        return self._analyze_senders(emails, n)

    def get_peak_hours(self, emails: List[Email]) -> List[Dict[str, Any]]:
        """获取高峰时段"""
        hour_stats = defaultdict(lambda: {'count': 0, 'unread': 0})

        for email in emails:
            if email.received_date:
                hour = email.received_date.hour
                hour_stats[hour]['count'] += 1
                if not email.is_read:
                    hour_stats[hour]['unread'] += 1

        return [
            {'hour': hour, 'count': stats['count'], 'unread': stats['unread']}
            for hour, stats in sorted(hour_stats.items())
        ]

    def compare_periods(self, emails: List[Email],
                       period1: Tuple[datetime, datetime],
                       period2: Tuple[datetime, datetime]) -> Dict[str, Any]:
        """比较两个时间段"""
        def get_stats(start: datetime, end: datetime) -> Dict[str, Any]:
            period_emails = [
                e for e in emails
                if e.received_date and start <= e.received_date < end
            ]
            return {
                'count': len(period_emails),
                'unread': sum(1 for e in period_emails if not e.is_read),
                'size': sum(e.size for e in period_emails),
            }

        stats1 = get_stats(*period1)
        stats2 = get_stats(*period2)

        return {
            'period1': stats1,
            'period2': stats2,
            'count_change': stats2['count'] - stats1['count'],
            'count_change_pct': (stats2['count'] - stats1['count']) / stats1['count'] * 100 if stats1['count'] > 0 else 0,
            'size_change': stats2['size'] - stats1['size'],
        }

    def detect_inactive_senders(self, emails: List[Email],
                               days: int = 30) -> List[Dict[str, Any]]:
        """检测不活跃发件人"""
        cutoff = datetime.now() - timedelta(days=days)

        sender_last_activity = defaultdict(lambda: datetime.min)

        for email in emails:
            if email.received_date:
                sender_last_activity[email.sender_email] = max(
                    sender_last_activity[email.sender_email],
                    email.received_date
                )

        inactive = []
        for email_addr, last_date in sender_last_activity.items():
            if last_date < cutoff:
                inactive.append({
                    'email': email_addr,
                    'last_activity': last_date.isoformat(),
                    'days_ago': (datetime.now() - last_date).days,
                })

        return sorted(inactive, key=lambda x: x['days_ago'], reverse=True)

    def export_analysis_report(self, emails: List[Email],
                              output_path: str) -> bool:
        """导出分析报告"""
        analysis = self.analyze_emails(emails)

        import json

        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(analysis, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            self.logger.error(f"导出分析报告失败: {e}")
            return False
