#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""立即执行PDF布局应用"""
import os
import sys

# 切换到脚本目录
script_dir = '/Users/mac/Documents/python/PPT'
os.chdir(script_dir)
sys.path.insert(0, script_dir)

print(f"当前工作目录: {os.getcwd()}")
print(f"正在查找PPT文件...\n")

# 查找PPT文件
ppt_files = [
    "开题报告-蒋灵堉2024724026.pptx",
    "开题报告-蒋灵堉2024724026_修改版.pptx"
]

ppt_path = None
for f in ppt_files:
    full_path = os.path.join(script_dir, f)
    if os.path.exists(full_path):
        ppt_path = full_path
        print(f"✓ 找到PPT文件: {f}")
        break

if not ppt_path:
    print("✗ 错误：找不到PPT文件")
    print("\n当前目录文件列表:")
    for item in os.listdir(script_dir):
        if item.endswith('.pptx'):
            print(f"  - {item}")
    sys.exit(1)

# 导入并执行
try:
    print(f"\n正在导入模块...")
    from PDF转PPT工具.apply_pdf_layout import apply_pdf_layout_to_all_slides
    
    print(f"开始应用PDF排版逻辑到: {ppt_path}\n")
    apply_pdf_layout_to_all_slides(ppt_path)
    
    # 检查生成的文件
    output_file = ppt_path.replace('.pptx', '_PDF排版风格.pptx')
    if os.path.exists(output_file):
        print(f"\n✅ 成功！文件已生成:")
        print(f"   📄 {output_file}")
        print(f"   📁 完整路径: {os.path.abspath(output_file)}")
    else:
        print(f"\n⚠️ 警告：未找到生成的文件: {output_file}")
        
except Exception as e:
    print(f"\n❌ 错误: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
