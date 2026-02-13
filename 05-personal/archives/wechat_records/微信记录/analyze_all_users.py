#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
分析所有用户目录的微信聊天记录
"""

from wechat_analyzer import WeChatAnalyzer
from pathlib import Path
import json

def main():
    """分析所有用户目录"""
    print("="*60)
    print("微信聊天记录分析工具 - 分析所有用户目录")
    print("="*60)
    
    try:
        # 创建分析器，分析所有用户
        analyzer = WeChatAnalyzer(analyze_all_users=True)
        
        # 生成报告
        report = analyzer.generate_report("wechat_report_all.json")
        
        # 打印详细摘要
        print("\n" + "="*60)
        print("详细分析摘要")
        print("="*60)
        print(f"\n分析的用户目录数: {len(analyzer.base_paths)}")
        for i, path in enumerate(analyzer.base_paths, 1):
            print(f"  {i}. {path.name}")
        
        print(f"\n消息数据库总数: {report['消息数据库数量']}")
        print(f"联系人数量: {report['联系人数量']}")
        print(f"消息总数: {report['消息总数']}")
        
        if '文件统计' in report:
            fs = report['文件统计']
            print(f"\n文件统计:")
            print(f"  总文件数: {fs.get('总文件数', 0)}")
            print(f"  总大小: {fs.get('总大小_MB', 0)} MB")
            print(f"  文本文件: {fs.get('文本文件数', 0)}")
            print(f"  图片文件: {fs.get('图片文件数', 0)}")
            print(f"  视频文件: {fs.get('视频文件数', 0)}")
            
            if fs.get('文件类型'):
                print(f"\n文件类型分布:")
                for ext, count in sorted(fs['文件类型'].items(), key=lambda x: x[1], reverse=True)[:10]:
                    print(f"  {ext}: {count}")
        
        if '文件关键词' in report and report['文件关键词']:
            print(f"\n文件中的热门关键词 (Top 15):")
            for i, (word, count) in enumerate(list(report['文件关键词'].items())[:15], 1):
                print(f"  {i:2d}. {word}: {count}")
        
        print("\n" + "="*60)
        print("分析完成！详细报告已保存到: wechat_report_all.json")
        print("="*60)
        
    except Exception as e:
        print(f"发生错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
