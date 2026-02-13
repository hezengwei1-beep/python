# -*- coding: utf-8 -*-
"""
报告生成模块

生成 Markdown 格式的每日邮件报告和待办清单
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from .utils import format_datetime, ensure_dir, get_project_root

logger = logging.getLogger("email_processor.report")

# 分类名称映射
CATEGORY_NAMES = {
    "NA_BIZ": "🌎 北美业务",
    "SERVICE_CENTER": "🔧 自营服务中心",
    "PARTS": "📦 零配件业务",
    "FINANCE": "💰 财务相关",
    "OVERSEAS_WH": "🏭 海外仓",
    "OTHER": "📋 其他"
}

# 优先级图标
PRIORITY_ICONS = {
    "high": "🔴",
    "medium": "🟡",
    "low": "🟢"
}


class ReportGenerator:
    """
    报告生成器

    生成各类邮件处理报告
    """

    def __init__(self, config: Dict[str, Any]):
        """
        初始化报告生成器

        Args:
            config: 主配置字典
        """
        self.config = config

        # 输出配置
        output_config = config.get("output", {})
        self.timezone = output_config.get("timezone", "Asia/Shanghai")
        self.format = output_config.get("format", "markdown")

        # 输出路径
        project_root = get_project_root()
        self.reports_dir = project_root / output_config.get(
            "reports_dir", "output/daily_reports"
        )
        self.action_items_dir = project_root / output_config.get(
            "action_items_dir", "output/action_items"
        )

        # 确保目录存在
        ensure_dir(self.reports_dir)
        ensure_dir(self.action_items_dir)

        logger.info("报告生成器已初始化")

    def generate_daily_report(
        self,
        summary_data: Dict[str, Any],
        emails: List[Dict[str, Any]]
    ) -> str:
        """
        生成每日邮件摘要报告

        Args:
            summary_data: 摘要数据（来自 EmailSummarizer）
            emails: 已分类的邮件列表

        Returns:
            生成的报告文件路径
        """
        date_str = summary_data.get("date", datetime.now().strftime("%Y-%m-%d"))
        now = datetime.now()

        # 构建报告内容
        report_lines = [
            f"# 📧 每日邮件摘要报告",
            f"> 生成时间：{format_datetime(now, self.timezone)}",
            f"> 邮件总数：{summary_data.get('total_count', 0)} 封",
            "",
            f"## 📊 今日概览",
            "",
            summary_data.get("summary", "暂无摘要"),
            "",
        ]

        # 高优先级邮件
        high_priority = summary_data.get("high_priority_emails", [])
        if high_priority:
            report_lines.extend([
                f"## 🔴 需要立即处理 ({len(high_priority)} 封)",
                ""
            ])
            for email in high_priority:
                report_lines.extend(self._format_email_item(email, detailed=True))
            report_lines.append("")

        # 待回复邮件
        needs_reply = summary_data.get("needs_reply_emails", [])
        # 排除已在高优先级中的邮件
        high_priority_ids = {e.get("message_id") for e in high_priority}
        needs_reply_filtered = [
            e for e in needs_reply
            if e.get("message_id") not in high_priority_ids
        ]
        if needs_reply_filtered:
            report_lines.extend([
                f"## 📬 待回复邮件 ({len(needs_reply_filtered)} 封)",
                ""
            ])
            for email in needs_reply_filtered[:10]:  # 限制显示数量
                report_lines.extend(self._format_email_item(email, detailed=False))
            if len(needs_reply_filtered) > 10:
                report_lines.append(f"\n*...还有 {len(needs_reply_filtered) - 10} 封待回复邮件*\n")
            report_lines.append("")

        # 按分类统计
        category_breakdown = summary_data.get("category_breakdown", {})
        if category_breakdown:
            report_lines.extend([
                "## 📁 按业务分类",
                ""
            ])

            # 按邮件数量排序
            sorted_categories = sorted(
                category_breakdown.items(),
                key=lambda x: x[1].get("total", 0),
                reverse=True
            )

            for category_code, stats in sorted_categories:
                cat_name = CATEGORY_NAMES.get(category_code, category_code)
                total = stats.get("total", 0)
                high_count = stats.get("high_priority", 0)
                reply_count = stats.get("needs_reply", 0)

                report_lines.append(f"### {cat_name} ({total} 封)")
                if high_count > 0:
                    report_lines.append(f"- 🔴 高优先级: {high_count} 封")
                if reply_count > 0:
                    report_lines.append(f"- 📬 需回复: {reply_count} 封")

                # 列出该分类下的邮件摘要
                cat_emails = [
                    e for e in emails
                    if e.get("category") == category_code
                ][:5]  # 限制每个分类显示5封
                if cat_emails:
                    report_lines.append("")
                    for email in cat_emails:
                        priority_icon = PRIORITY_ICONS.get(
                            email.get("priority", "low"), ""
                        )
                        subject = email.get("subject", "无主题")[:50]
                        summary = email.get("summary", "")
                        report_lines.append(
                            f"- {priority_icon} **{subject}**"
                        )
                        if summary:
                            report_lines.append(f"  - {summary}")

                report_lines.append("")

        # 页脚
        report_lines.extend([
            "---",
            f"*报告由邮件处理系统自动生成 | {format_datetime(now, self.timezone)}*"
        ])

        # 写入文件
        report_content = "\n".join(report_lines)
        filename = f"daily_report_{date_str}.md"
        file_path = self.reports_dir / filename

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(report_content)

        logger.info(f"每日报告已生成: {file_path}")
        return str(file_path)

    def generate_action_items(
        self,
        action_items: List[Dict[str, Any]],
        date_str: Optional[str] = None
    ) -> str:
        """
        生成待办事项清单

        Args:
            action_items: 待办事项列表
            date_str: 日期字符串

        Returns:
            生成的文件路径
        """
        if date_str is None:
            date_str = datetime.now().strftime("%Y-%m-%d")

        now = datetime.now()

        # 构建报告内容
        report_lines = [
            "# 📝 待办事项清单",
            f"> 生成时间：{format_datetime(now, self.timezone)}",
            f"> 待办项数：{len(action_items)} 项",
            "",
        ]

        if not action_items:
            report_lines.append("*暂无待办事项*")
        else:
            # 按优先级分组
            high_items = [i for i in action_items if i.get("priority") == "高"]
            medium_items = [i for i in action_items if i.get("priority") == "中"]
            low_items = [i for i in action_items if i.get("priority") == "低"]

            if high_items:
                report_lines.extend([
                    "## 🔴 高优先级",
                    ""
                ])
                report_lines.extend(self._format_action_items_table(high_items))
                report_lines.append("")

            if medium_items:
                report_lines.extend([
                    "## 🟡 中优先级",
                    ""
                ])
                report_lines.extend(self._format_action_items_table(medium_items))
                report_lines.append("")

            if low_items:
                report_lines.extend([
                    "## 🟢 低优先级",
                    ""
                ])
                report_lines.extend(self._format_action_items_table(low_items))
                report_lines.append("")

        # 页脚
        report_lines.extend([
            "---",
            f"*清单由邮件处理系统自动生成 | {format_datetime(now, self.timezone)}*"
        ])

        # 写入文件
        report_content = "\n".join(report_lines)
        filename = f"action_items_{date_str}.md"
        file_path = self.action_items_dir / filename

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(report_content)

        logger.info(f"待办清单已生成: {file_path}")
        return str(file_path)

    def _format_email_item(
        self,
        email: Dict[str, Any],
        detailed: bool = False
    ) -> List[str]:
        """
        格式化单封邮件的显示

        Args:
            email: 邮件数据
            detailed: 是否显示详细信息

        Returns:
            格式化后的行列表
        """
        lines = []
        priority_icon = PRIORITY_ICONS.get(email.get("priority", "low"), "")
        subject = email.get("subject", "无主题")
        from_addr = email.get("from_addr", "未知发件人")
        category = CATEGORY_NAMES.get(
            email.get("category", "OTHER"), "其他"
        )

        lines.append(f"- {priority_icon} **{subject}**")
        lines.append(f"  - 发件人：{from_addr}")

        if detailed:
            # 要点
            key_points = email.get("key_points", [])
            if isinstance(key_points, str):
                try:
                    key_points = json.loads(key_points)
                except json.JSONDecodeError:
                    key_points = []

            if key_points:
                points_str = "；".join(key_points[:3])
                lines.append(f"  - 要点：{points_str}")

            # 建议操作
            action = email.get("suggested_action", "")
            if action:
                lines.append(f"  - 建议：{action}")

            # 截止日期
            deadline = email.get("deadline")
            if deadline:
                lines.append(f"  - ⏰ 截止：{deadline}")
        else:
            # 简略显示
            summary = email.get("summary", "")
            if summary:
                lines.append(f"  - {summary}")

        lines.append("")
        return lines

    def _format_action_items_table(
        self,
        items: List[Dict[str, Any]]
    ) -> List[str]:
        """
        格式化待办事项为表格

        Args:
            items: 待办事项列表

        Returns:
            表格行列表
        """
        lines = [
            "| 状态 | 主题 | 发件人 | 分类 | 操作建议 | 截止日期 |",
            "|:---:|:---|:---|:---|:---|:---|"
        ]

        for item in items:
            category = CATEGORY_NAMES.get(item.get("category", "OTHER"), "其他")
            # 移除分类中的 emoji
            category = category.split(" ")[-1] if " " in category else category

            subject = item.get("subject", "无主题")[:30]
            if len(item.get("subject", "")) > 30:
                subject += "..."

            from_addr = item.get("from", "未知")
            action = item.get("action", "-")[:30]
            deadline = item.get("deadline", "-") or "-"

            lines.append(
                f"| ⬜ | {subject} | {from_addr} | {category} | {action} | {deadline} |"
            )

        return lines

    def generate_statistics_report(
        self,
        emails: List[Dict[str, Any]],
        days: int = 7
    ) -> str:
        """
        生成统计报告

        Args:
            emails: 邮件列表
            days: 统计天数

        Returns:
            报告文件路径
        """
        now = datetime.now()
        date_str = now.strftime("%Y-%m-%d")

        # 统计数据
        total = len(emails)
        by_category: Dict[str, int] = {}
        by_priority: Dict[str, int] = {"high": 0, "medium": 0, "low": 0}
        needs_reply_count = 0

        for email in emails:
            cat = email.get("category", "OTHER")
            by_category[cat] = by_category.get(cat, 0) + 1

            priority = email.get("priority", "medium")
            by_priority[priority] = by_priority.get(priority, 0) + 1

            if email.get("needs_reply"):
                needs_reply_count += 1

        # 构建报告
        report_lines = [
            "# 📈 邮件统计报告",
            f"> 统计周期：最近 {days} 天",
            f"> 生成时间：{format_datetime(now, self.timezone)}",
            "",
            "## 总体统计",
            "",
            f"- 📧 邮件总数：**{total}** 封",
            f"- 🔴 高优先级：**{by_priority.get('high', 0)}** 封",
            f"- 📬 需要回复：**{needs_reply_count}** 封",
            "",
            "## 按分类统计",
            "",
            "| 分类 | 数量 | 占比 |",
            "|:---|:---:|:---:|"
        ]

        # 按数量排序
        sorted_cats = sorted(
            by_category.items(),
            key=lambda x: x[1],
            reverse=True
        )
        for cat_code, count in sorted_cats:
            cat_name = CATEGORY_NAMES.get(cat_code, cat_code)
            percentage = (count / total * 100) if total > 0 else 0
            report_lines.append(f"| {cat_name} | {count} | {percentage:.1f}% |")

        report_lines.extend([
            "",
            "## 按优先级统计",
            "",
            "| 优先级 | 数量 | 占比 |",
            "|:---|:---:|:---:|"
        ])

        priority_names = {"high": "🔴 高", "medium": "🟡 中", "low": "🟢 低"}
        for priority in ["high", "medium", "low"]:
            count = by_priority.get(priority, 0)
            percentage = (count / total * 100) if total > 0 else 0
            name = priority_names.get(priority, priority)
            report_lines.append(f"| {name} | {count} | {percentage:.1f}% |")

        report_lines.extend([
            "",
            "---",
            f"*报告由邮件处理系统自动生成 | {format_datetime(now, self.timezone)}*"
        ])

        # 写入文件
        report_content = "\n".join(report_lines)
        filename = f"statistics_{date_str}.md"
        file_path = self.reports_dir / filename

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(report_content)

        logger.info(f"统计报告已生成: {file_path}")
        return str(file_path)

    def print_summary(self, summary_data: Dict[str, Any]) -> None:
        """
        打印摘要到控制台

        Args:
            summary_data: 摘要数据
        """
        print("\n" + "=" * 60)
        print("📧 邮件处理完成")
        print("=" * 60)
        print(f"总邮件数：{summary_data.get('total_count', 0)} 封")
        print(f"高优先级：{summary_data.get('high_priority_count', 0)} 封")
        print(f"需要回复：{summary_data.get('needs_reply_count', 0)} 封")
        print("-" * 60)
        print(summary_data.get("summary", ""))
        print("=" * 60 + "\n")
