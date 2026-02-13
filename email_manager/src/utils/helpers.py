"""辅助函数工具"""

from datetime import datetime, timedelta
from typing import Any, List, Optional, Tuple
import re
import json
import hashlib
from pathlib import Path


class Helpers:
    """辅助函数类"""
    
    @staticmethod
    def format_date(date: Optional[datetime], format: str = "%Y-%m-%d %H:%M") -> str:
        """格式化日期"""
        if date is None:
            return "未知"
        return date.strftime(format)
    
    @staticmethod
    def parse_date(date_str: str) -> Optional[datetime]:
        """解析日期字符串"""
        formats = [
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d %H:%M",
            "%Y-%m-%d",
            "%Y/%m/%d %H:%M:%S",
            "%Y/%m/%d %H:%M",
            "%Y/%m/%d",
            "%m/%d/%Y %H:%M:%S",
            "%m/%d/%Y %H:%M",
            "%m/%d/%Y",
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        return None
    
    @staticmethod
    def format_size(size: int) -> str:
        """格式化文件大小"""
        if size < 1024:
            return f"{size} B"
        elif size < 1024 * 1024:
            return f"{size / 1024:.1f} KB"
        elif size < 1024 * 1024 * 1024:
            return f"{size / (1024 * 1024):.1f} MB"
        else:
            return f"{size / (1024 * 1024 * 1024):.1f} GB"
    
    @staticmethod
    def parse_size(size_str: str) -> int:
        """解析文件大小字符串"""
        size_str = size_str.strip().upper()
        
        multipliers = {
            'B': 1,
            'KB': 1024,
            'MB': 1024 * 1024,
            'GB': 1024 * 1024 * 1024,
            'TB': 1024 * 1024 * 1024 * 1024,
        }
        
        match = re.match(r'^([\d.]+)\s*(B|KB|MB|GB|TB)?$', size_str)
        if match:
            value = float(match.group(1))
            unit = match.group(2) or 'B'
            return int(value * multipliers.get(unit, 1))
        return 0
    
    @staticmethod
    def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
        """截断文本"""
        if len(text) <= max_length:
            return text
        return text[:max_length - len(suffix)] + suffix
    
    @staticmethod
    def clean_text(text: str) -> str:
        """清理文本"""
        if text is None:
            return ""
        return text.strip().replace('\r\n', ' ').replace('\n', ' ')
    
    @staticmethod
    def generate_hash(data: Any) -> str:
        """生成数据哈希"""
        if isinstance(data, str):
            data = data.encode('utf-8')
        elif isinstance(data, dict):
            data = json.dumps(data, sort_keys=True).encode('utf-8')
        return hashlib.md5(data).hexdigest()
    
    @staticmethod
    def extract_email_address(text: str) -> Optional[str]:
        """提取邮箱地址"""
        match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)
        if match:
            return match.group(0)
        return None
    
    @staticmethod
    def extract_names_from_email(email: str) -> Tuple[str, str]:
        """从邮箱地址提取名称"""
        if '<' in email:
            name = email.split('<')[0].strip().strip('"')
            addr = email.split('<')[1].strip('>')
            return name, addr
        return "", email
    
    @staticmethod
    def is_valid_email(email: str) -> bool:
        """验证邮箱格式"""
        pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
        return bool(re.match(pattern, email))
    
    @staticmethod
    def get_relative_time(date: datetime) -> str:
        """获取相对时间描述"""
        now = datetime.now()
        diff = now - date
        
        if diff < timedelta(seconds=60):
            return "刚刚"
        elif diff < timedelta(hours=1):
            minutes = int(diff.total_seconds() / 60)
            return f"{minutes}分钟前"
        elif diff < timedelta(days=1):
            hours = int(diff.total_seconds() / 3600)
            return f"{hours}小时前"
        elif diff < timedelta(days=7):
            days = diff.days
            return f"{days}天前"
        elif diff < timedelta(days=30):
            weeks = diff.days // 7
            return f"{weeks}周前"
        elif diff < timedelta(days=365):
            months = diff.days // 30
            return f"{months}个月前"
        else:
            years = diff.days // 365
            return f"{years}年前"
    
    @staticmethod
    def escape_markdown(text: str) -> str:
        """转义Markdown特殊字符"""
        special_chars = ['*', '_', '`', '[', ']', '(', ')', '#', '+', '-', '.', '!']
        for char in special_chars:
            text = text.replace(char, f'\\{char}')
        return text
    
    @staticmethod
    def highlight_text(text: str, keyword: str, highlight_char: str = '*') -> str:
        """高亮文本中的关键词"""
        if not keyword:
            return text
        
        pattern = re.compile(re.escape(keyword), re.IGNORECASE)
        return pattern.sub(f'{highlight_char}\\0{highlight_char}', text)
    
    @staticmethod
    def batch_process(items: List[Any], batch_size: int = 100) -> List[Tuple[int, List[Any]]]:
        """分批处理列表"""
        return [(i, items[i:i+batch_size]) for i in range(0, len(items), batch_size)]
    
    @staticmethod
    def calculate_percentages(values: List[int]) -> List[float]:
        """计算百分比"""
        total = sum(values)
        if total == 0:
            return [0.0] * len(values)
        return [v / total * 100 for v in values]
    
    @staticmethod
    def retry_operation(func, max_retries: int = 3, delay: float = 1.0):
        """重试操作"""
        for attempt in range(max_retries):
            try:
                return func()
            except Exception as e:
                if attempt == max_retries - 1:
                    raise e
                import time
                time.sleep(delay * (attempt + 1))
    
    @staticmethod
    def create_safe_filename(filename: str) -> str:
        """创建安全的文件名"""
        filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
        filename = filename.strip()
        if not filename:
            filename = "unnamed"
        return filename
    
    @staticmethod
    def format_duration(seconds: float) -> str:
        """格式化时长"""
        if seconds < 60:
            return f"{seconds:.1f}秒"
        elif seconds < 3600:
            minutes = seconds / 60
            return f"{minutes:.1f}分钟"
        else:
            hours = seconds / 3600
            return f"{hours:.1f}小时"
