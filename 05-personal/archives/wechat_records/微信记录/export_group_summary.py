#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
导出群聊记录摘要报告
生成易读的文本和Excel格式报告
"""

import json
import re
from pathlib import Path
from datetime import datetime
from collections import defaultdict, Counter

def parse_filename_date(filename):
    """从文件名中提取日期"""
    # 匹配各种日期格式
    patterns = [
        r'(\d{4})(\d{2})(\d{2})',  # 20250227
        r'(\d{4})\.(\d{1,2})\.(\d{1,2})',  # 2025.02.27
        r'(\d{4})-(\d{1,2})-(\d{1,2})',  # 2025-02-27
        r'(\d{2})(\d{2})(\d{2})',  # 250227
    ]
    
    for pattern in patterns:
        match = re.search(pattern, filename)
        if match:
            groups = match.groups()
            if len(groups[0]) == 4:
                year, month, day = groups[0], groups[1], groups[2]
            else:
                year = '20' + groups[0]
                month, day = groups[1], groups[2]
            try:
                return datetime(int(year), int(month), int(day))
            except Exception:
                pass
    return None

def categorize_files(files):
    """对文件进行分类"""
    categories = {
        "合同文件": [],
        "发票单据": [],
        "采购文档": [],
        "人事文件": [],
        "培训资料": [],
        "设计文件": [],
        "其他文件": []
    }
    
    for file_info in files:
        file_path = Path(file_info['路径'])
        filename = file_path.name.lower()
        
        if '合同' in filename or '协议' in filename:
            categories["合同文件"].append(file_info)
        elif '发票' in filename or '回执' in filename or 'pdf_001' in filename or 'dzfp' in filename:
            categories["发票单据"].append(file_info)
        elif '采购' in filename or '办公' in filename:
            categories["采购文档"].append(file_info)
        elif '劳动合同' in filename or '合同-北京中易' in filename:
            categories["人事文件"].append(file_info)
        elif '培训' in filename:
            categories["培训资料"].append(file_info)
        elif filename.endswith(('.psd', '.ai', '.png', '.jpg')) or 'vi' in filename:
            categories["设计文件"].append(file_info)
        else:
            categories["其他文件"].append(file_info)
    
    return categories

def generate_text_report(report_file="中易负责人群聊分析报告.json", output_file="中易负责人群聊记录摘要.txt"):
    """生成文本格式的摘要报告"""
    
    with open(report_file, 'r', encoding='utf-8') as f:
        report = json.load(f)
    
    output_lines = []
    output_lines.append("="*80)
    output_lines.append("中易负责人群聊记录分析摘要")
    output_lines.append("="*80)
    output_lines.append(f"\n分析时间: {report.get('分析时间', '未知')}")
    output_lines.append(f"群名称: {report.get('群名称', '未知')}")
    output_lines.append(f"\n统计信息:")
    output_lines.append(f"  - 用户目录数: {report.get('用户目录数', 0)}")
    output_lines.append(f"  - 群数据库数: {report.get('群数据库数', 0)}")
    output_lines.append(f"  - 消息数据库数: {report.get('消息数据库数', 0)}")
    output_lines.append(f"  - 相关文件总数: {report.get('相关文件数', 0)}")
    output_lines.append(f"  - 已提取文件数: {len(report.get('已提取文件', []))}")
    
    # 文件分类
    files = report.get('相关文件', [])
    categories = categorize_files(files)
    
    output_lines.append("\n" + "="*80)
    output_lines.append("文件分类统计")
    output_lines.append("="*80)
    for category, items in categories.items():
        if items:
            total_size = sum(f.get('大小', 0) for f in items) / (1024*1024)  # MB
            output_lines.append(f"\n{category}: {len(items)} 个文件 (总计 {total_size:.2f} MB)")
            for i, file_info in enumerate(items[:10], 1):  # 只显示前10个
                filename = Path(file_info['路径']).name
                size_mb = file_info.get('大小', 0) / (1024*1024)
                date = parse_filename_date(filename)
                date_str = date.strftime("%Y-%m-%d") if date else "未知日期"
                output_lines.append(f"  {i}. [{date_str}] {filename} ({size_mb:.2f} MB)")
            if len(items) > 10:
                output_lines.append(f"  ... 还有 {len(items) - 10} 个文件")
    
    # 时间线分析
    output_lines.append("\n" + "="*80)
    output_lines.append("文件时间线分析")
    output_lines.append("="*80)
    
    files_with_dates = []
    for file_info in files:
        filename = Path(file_info['路径']).name
        date = parse_filename_date(filename)
        if date:
            files_with_dates.append((date, file_info))
    
    if files_with_dates:
        files_with_dates.sort(key=lambda x: x[0])
        output_lines.append(f"\n最早文件: {files_with_dates[0][0].strftime('%Y-%m-%d')} - {Path(files_with_dates[0][1]['路径']).name}")
        output_lines.append(f"最新文件: {files_with_dates[-1][0].strftime('%Y-%m-%d')} - {Path(files_with_dates[-1][1]['路径']).name}")
        
        # 按月统计
        monthly_count = Counter()
        for date, _ in files_with_dates:
            month_key = date.strftime('%Y-%m')
            monthly_count[month_key] += 1
        
        output_lines.append(f"\n按月文件数量统计:")
        for month, count in sorted(monthly_count.items()):
            output_lines.append(f"  {month}: {count} 个文件")
    
    # 文件类型统计
    output_lines.append("\n" + "="*80)
    output_lines.append("文件类型统计")
    output_lines.append("="*80)
    
    file_types = Counter()
    for file_info in files:
        ext = Path(file_info['路径']).suffix.lower()
        file_types[ext] += 1
    
    for ext, count in file_types.most_common():
        output_lines.append(f"  {ext or '(无扩展名)'}: {count} 个")
    
    # 重要文件列表
    output_lines.append("\n" + "="*80)
    output_lines.append("重要文件列表（合同、发票等）")
    output_lines.append("="*80)
    
    important_categories = ["合同文件", "发票单据", "人事文件"]
    for category in important_categories:
        if categories[category]:
            output_lines.append(f"\n{category}:")
            for file_info in categories[category]:
                filename = Path(file_info['路径']).name
                date = parse_filename_date(filename)
                date_str = date.strftime("%Y-%m-%d") if date else "未知日期"
                size_mb = file_info.get('大小', 0) / (1024*1024)
                output_lines.append(f"  - [{date_str}] {filename} ({size_mb:.2f} MB)")
    
    output_lines.append("\n" + "="*80)
    output_lines.append("报告生成完成")
    output_lines.append("="*80)
    output_lines.append(f"\n详细文件已提取到: 中易负责人群聊记录/")
    output_lines.append(f"原始报告: {report_file}")
    
    # 写入文件
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(output_lines))
    
    print(f"文本摘要报告已生成: {output_file}")
    return output_lines

def main():
    """主函数"""
    print("生成群聊记录摘要报告...")
    
    try:
        lines = generate_text_report()
        
        # 打印到控制台
        print("\n" + "\n".join(lines[:50]))  # 只打印前50行
        print("\n... (完整报告请查看文件)")
        
    except Exception as e:
        print(f"生成报告时出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
