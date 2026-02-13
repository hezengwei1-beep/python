# -*- coding: utf-8 -*-
"""快速应用PDF布局 - 简化版"""
from pptx import Presentation
from pptx.util import Pt, Inches
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
import os

# 排版规则
rules = {
    'title_size': 32,
    'section_size': 24,
    'body_size': 14,
    'header_bg': RGBColor(30, 58, 95),
    'header_text': RGBColor(255, 255, 255),
    'section_text': RGBColor(30, 58, 95),
    'body_text': RGBColor(0, 0, 0),
}

# 查找PPT
ppt_path = None
for f in ["开题报告-蒋灵堉2024724026.pptx", "开题报告-蒋灵堉2024724026_修改版.pptx"]:
    if os.path.exists(f):
        ppt_path = f
        break

if not ppt_path:
    print("找不到PPT文件")
    exit(1)

print(f"打开PPT: {ppt_path}")
prs = Presentation(ppt_path)
print(f"共有 {len(prs.slides)} 张幻灯片\n")

# 处理每张幻灯片
for i, slide in enumerate(prs.slides):
    print(f"处理第 {i+1} 张...", end=" ")
    
    # 更新标题栏
    for shape in slide.shapes:
        if shape.shape_type == MSO_SHAPE.RECTANGLE and hasattr(shape, 'top') and shape.top < Inches(1.5):
            if hasattr(shape, 'fill'):
                shape.fill.solid()
                shape.fill.fore_color.rgb = rules['header_bg']
    
    # 更新标题文字
    for shape in slide.shapes:
        if hasattr(shape, 'text_frame') and hasattr(shape, 'top') and shape.top < Inches(1.5):
            tf = shape.text_frame
            if tf.paragraphs and tf.paragraphs[0].text.strip():
                p = tf.paragraphs[0]
                p.font.size = Pt(rules['title_size'])
                p.font.bold = True
                p.font.color.rgb = rules['header_text']
    
    # 更新正文格式
    for shape in slide.shapes:
        if not hasattr(shape, 'text_frame'):
            continue
        if hasattr(shape, 'top') and shape.top < Inches(1.5):
            continue
        
        tf = shape.text_frame
        if not tf.paragraphs:
            continue
        
        for para in tf.paragraphs:
            text = para.text.strip()
            if not text:
                continue
            
            # 判断层次
            if any(x in text[:20] for x in ['一、', '二、', '三、', '研究背景', '研究方法']):
                para.font.size = Pt(rules['section_size'])
                para.font.bold = True
                para.font.color.rgb = rules['section_text']
            else:
                para.font.size = Pt(rules['body_size'])
                para.font.color.rgb = rules['body_text']
            
            para.space_after = Pt(8)
    
    print("✓")

# 保存
output = ppt_path.replace('.pptx', '_PDF排版风格.pptx')
prs.save(output)

# 显示完整路径
import os
full_path = os.path.abspath(output)
print(f"\n✅ 完成！已保存为: {output}")
print(f"📁 完整路径: {full_path}")
print(f"📂 文件目录: {os.path.dirname(full_path)}")

# 验证文件是否存在
if os.path.exists(output):
    file_size = os.path.getsize(output) / (1024 * 1024)  # MB
    print(f"📊 文件大小: {file_size:.2f} MB")
    print(f"✓ 文件已成功生成！")
else:
    print(f"⚠️ 警告：文件可能未正确保存")
