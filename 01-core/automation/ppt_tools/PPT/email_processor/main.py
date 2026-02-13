#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
邮件处理系统主程序

自动获取、分类、分析邮件并生成每日报告
"""

import argparse
import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any

# 添加 src 目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from src.utils import load_config, load_categories, setup_logging, get_project_root
from src.database import Database
from src.email_fetcher import EmailFetcher
from src.email_classifier import EmailClassifier
from src.email_summarizer import EmailSummarizer
from src.report_generator import ReportGenerator


def parse_args() -> argparse.Namespace:
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description="邮件处理系统 - 自动分类和分析邮件",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  python main.py                    # 使用默认配置处理最近7天邮件
  python main.py --days 3           # 处理最近3天的邮件
  python main.py --dry-run          # 干运行模式，只显示邮件数量
  python main.py --verbose          # 显示详细日志
  python main.py --config my.yaml   # 使用自定义配置文件
        """
    )

    parser.add_argument(
        "--days", "-d",
        type=int,
        default=None,
        help="获取最近多少天的邮件（默认：配置文件中的值）"
    )

    parser.add_argument(
        "--config", "-c",
        type=str,
        default=None,
        help="配置文件路径（默认：config/config.yaml）"
    )

    parser.add_argument(
        "--output", "-o",
        type=str,
        default=None,
        help="输出目录路径（默认：配置文件中的值）"
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="干运行模式：只获取邮件数量，不进行分类处理"
    )

    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="显示详细日志信息"
    )

    parser.add_argument(
        "--skip-fetch",
        action="store_true",
        help="跳过邮件获取，只处理数据库中的已有邮件"
    )

    parser.add_argument(
        "--list-folders",
        action="store_true",
        help="列出邮箱中的所有文件夹"
    )

    parser.add_argument(
        "--stats-only",
        action="store_true",
        help="只生成统计报告，不处理新邮件"
    )

    return parser.parse_args()


def show_progress(current: int, total: int, message: str = "") -> None:
    """显示处理进度"""
    percentage = (current / total * 100) if total > 0 else 0
    bar_length = 30
    filled = int(bar_length * current / total) if total > 0 else 0
    bar = "█" * filled + "░" * (bar_length - filled)
    print(f"\r[{bar}] {percentage:.1f}% ({current}/{total}) {message}", end="", flush=True)
    if current >= total:
        print()  # 换行


def main() -> int:
    """主函数"""
    args = parse_args()

    # 加载配置
    try:
        config = load_config(args.config)
        categories = load_categories()
    except FileNotFoundError as e:
        print(f"❌ 配置文件错误: {e}")
        return 1
    except Exception as e:
        print(f"❌ 加载配置失败: {e}")
        return 1

    # 设置日志
    if args.verbose:
        config.setdefault("logging", {})["level"] = "DEBUG"
    logger = setup_logging(config)

    # 处理参数覆盖
    days = args.days or config.get("processing", {}).get("days_to_fetch", 7)

    print("=" * 60)
    print("📧 邮件处理系统启动")
    print("=" * 60)
    print(f"📅 处理范围：最近 {days} 天")
    print(f"⏰ 开始时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 60)

    # 初始化数据库
    db_path = get_project_root() / config.get("database", {}).get("path", "data/emails.db")
    db = Database(db_path)

    # 列出文件夹模式
    if args.list_folders:
        print("\n📁 邮箱文件夹列表：")
        with EmailFetcher(config) as fetcher:
            folders = fetcher.list_folders()
            for folder in folders:
                print(f"  - {folder}")
        return 0

    # 统计报告模式
    if args.stats_only:
        print("\n📊 生成统计报告...")
        report_gen = ReportGenerator(config)
        emails = db.get_recent_emails(500)
        if emails:
            report_path = report_gen.generate_statistics_report(emails, days)
            print(f"✅ 统计报告已生成: {report_path}")
        else:
            print("⚠️ 数据库中没有邮件记录")
        return 0

    # 获取邮件
    emails: List[Dict[str, Any]] = []

    if not args.skip_fetch:
        print("\n📬 正在获取邮件...")
        try:
            with EmailFetcher(config) as fetcher:
                emails = fetcher.fetch_recent(days)
        except Exception as e:
            logger.error(f"获取邮件失败: {e}")
            print(f"❌ 获取邮件失败: {e}")
            return 1

        if not emails:
            print("📭 没有找到符合条件的邮件")
            return 0

        print(f"📧 获取到 {len(emails)} 封邮件")

        # 干运行模式
        if args.dry_run:
            print("\n🔍 干运行模式 - 邮件预览：")
            print("-" * 60)
            for i, email in enumerate(emails[:10], 1):
                subject = email.get("subject", "无主题")[:50]
                from_addr = email.get("from_addr", "未知")
                print(f"{i}. [{from_addr}] {subject}")
            if len(emails) > 10:
                print(f"   ... 还有 {len(emails) - 10} 封邮件")
            print("-" * 60)
            print("✅ 干运行完成（未进行实际处理）")
            return 0

        # 过滤已处理的邮件
        skip_processed = config.get("processing", {}).get("skip_processed", True)
        if skip_processed:
            original_count = len(emails)
            emails = [e for e in emails if not db.is_processed(e.get("message_id", ""))]
            skipped = original_count - len(emails)
            if skipped > 0:
                print(f"⏭️ 跳过 {skipped} 封已处理的邮件")

        if not emails:
            print("✅ 所有邮件都已处理过")
            return 0

    else:
        # 从数据库加载
        print("\n📂 从数据库加载邮件...")
        emails = db.get_recent_emails(100)
        if not emails:
            print("📭 数据库中没有邮件记录")
            return 0
        print(f"📧 加载了 {len(emails)} 封邮件")

    # 初始化处理器
    print("\n🤖 正在初始化 AI 分类器...")
    try:
        classifier = EmailClassifier(config, categories)
        summarizer = EmailSummarizer(config)
        report_gen = ReportGenerator(config)
    except Exception as e:
        logger.error(f"初始化处理器失败: {e}")
        print(f"❌ 初始化失败: {e}")
        return 1

    # 分类处理
    print("\n🔄 正在分类邮件...")
    processed_emails: List[Dict[str, Any]] = []
    total = len(emails)

    for i, email in enumerate(emails, 1):
        try:
            show_progress(i, total, f"处理: {email.get('subject', '')[:20]}...")

            # AI 分类
            result = classifier.classify_email(email)

            # 合并结果
            processed_email = {**email, **result}
            processed_emails.append(processed_email)

            # 保存到数据库
            if not args.skip_fetch:
                db.save_email(processed_email)

        except Exception as e:
            logger.warning(f"处理邮件失败: {e}")
            # 使用默认分类
            processed_email = {
                **email,
                "category": "OTHER",
                "priority": "medium",
                "summary": "处理失败",
                "key_points": [],
                "needs_reply": False
            }
            processed_emails.append(processed_email)

    print(f"\n✅ 已处理 {len(processed_emails)} 封邮件")

    # 生成摘要
    print("\n📝 正在生成摘要...")
    date_str = datetime.now().strftime("%Y-%m-%d")
    summary_data = summarizer.generate_daily_summary(processed_emails, date_str)

    # 生成待办清单
    action_items = summarizer.generate_action_items(processed_emails)

    # 生成报告
    print("\n📄 正在生成报告...")
    try:
        daily_report_path = report_gen.generate_daily_report(summary_data, processed_emails)
        action_items_path = report_gen.generate_action_items(action_items, date_str)

        print(f"✅ 每日报告: {daily_report_path}")
        print(f"✅ 待办清单: {action_items_path}")
    except Exception as e:
        logger.error(f"生成报告失败: {e}")
        print(f"⚠️ 生成报告时出错: {e}")

    # 打印摘要
    report_gen.print_summary(summary_data)

    print(f"⏱️ 完成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n⚠️ 用户中断操作")
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ 程序异常: {e}")
        logging.exception("未处理的异常")
        sys.exit(1)
