#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""测试运行PDF布局应用脚本"""
import os
import sys

# 确保在正确的目录
os.chdir('/Users/mac/Documents/python/PPT')

# 导入模块
try:
    from PDF转PPT工具.apply_pdf_layout import apply_pdf_layout_to_all_slides
    print("✓ 成功导入模块")
except ImportError as e:
    print(f"✗ 导入失败: {e}")
    sys.exit(1)

# 查找PPT文件
ppt_files = [
    "开题报告-蒋灵堉2024724026.pptx",
    "开题报告-蒋灵堉2024724026_修改版.pptx"
]

ppt_path = None
for f in ppt_files:
    if os.path.exists(f):
        ppt_path = f
        print(f"✓ 找到PPT文件: {f}")
        break

if not ppt_path:
    print("✗ 错误：找不到PPT文件")
    print("当前目录:", os.getcwd())
    print("文件列表:")
    for f in os.listdir('.'):
        if f.endswith('.pptx'):
            print(f"  - {f}")
    sys.exit(1)

# 运行
try:
    print("\n开始应用PDF排版逻辑...")
    apply_pdf_layout_to_all_slides(ppt_path)
    print("\n🎉 完成！请查看生成的新PPT文件。")
except Exception as e:
    print(f"\n❌ 错误: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
