from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from datetime import datetime
import math

# 专业配色方案（参考500强企业甘特图）
PRIMARY_BLUE = RGBColor(0, 120, 212)        # Microsoft Blue
PRIMARY_BLUE_DARK = RGBColor(0, 90, 158)  # 深蓝色
ACCENT_BLUE = RGBColor(16, 124, 16)        # 强调色（绿色）
WHITE = RGBColor(255, 255, 255)
LIGHT_GRAY = RGBColor(243, 242, 241)      # 浅灰背景
MEDIUM_GRAY = RGBColor(200, 198, 196)      # 中等灰色
DARK_GRAY = RGBColor(50, 49, 48)           # 深灰色文字
GRID_LIGHT = RGBColor(237, 235, 233)      # 网格线浅色
GRID_DARK = RGBColor(200, 198, 196)       # 网格线深色
TASK_BG = RGBColor(250, 249, 248)          # 任务名称区域背景

def month_to_num(month_str):
    """将月份字符串转换为数字 (如 '2025.12' -> 2025.916)"""
    year, month = month_str.split('.')
    return int(year) + (int(month) - 1) / 12.0

def num_to_month(num):
    """将数字转换为月份字符串"""
    year = int(num)
    month = int((num - year) * 12) + 1
    return f"{year}.{month:02d}"

def add_gradient_fill(shape, start_color, end_color):
    """添加渐变填充效果"""
    try:
        fill = shape.fill
        fill.gradient()
        fill.gradient_angle = 0.0
        fill.gradient_stops[0].color.rgb = start_color
        fill.gradient_stops[1].color.rgb = end_color
    except Exception:
        # 如果不支持渐变，使用纯色
        fill = shape.fill
        fill.solid()
        fill.fore_color.rgb = start_color

def create_gantt_chart(slide, prs):
    """创建专业级甘特图（参考500强企业设计）"""
    
    # 定义任务数据
    tasks = [
        {
            "name": "阶段一：文献调研与方案设计",
            "start": "2025.12",
            "end": "2026.01",
            "desc": "收集文献，完善研究方案，制定数据分析计划"
        },
        {
            "name": "阶段二：数据处理与特征筛选",
            "start": "2026.02",
            "end": "2026.04",
            "desc": "数据清洗，LASSO特征筛选，确定模型输入特征"
        },
        {
            "name": "阶段三：模型建立与训练验证",
            "start": "2026.05",
            "end": "2026.07",
            "desc": "建立9种预测模型，10折交叉验证调优参数"
        },
        {
            "name": "阶段四：模型评估与结果分析",
            "start": "2026.08",
            "end": "2026.09",
            "desc": "比较模型性能，SHAP解释分析"
        },
        {
            "name": "阶段五：总结完善与课题结题",
            "start": "2026.10",
            "end": "2026.12",
            "desc": "撰写论文，修改完善，完成结题报告"
        }
    ]
    
    # 计算时间范围
    all_starts = [month_to_num(t["start"]) for t in tasks]
    all_ends = [month_to_num(t["end"]) for t in tasks]
    min_time = min(all_starts)
    max_time = max(all_ends)
    time_range = max_time - min_time
    
    # 清除幻灯片上所有现有形状（保留标题）
    shapes_to_remove = []
    for i, shape in enumerate(slide.shapes):
        if shape != slide.shapes.title:
            shapes_to_remove.append(i)
    
    for i in reversed(shapes_to_remove):
        try:
            slide.shapes[i].element.getparent().remove(slide.shapes[i].element)
        except Exception:
            pass
    
    # 设置标题样式（专业标题栏）
    if slide.shapes.title:
        slide.shapes.title.text = "五、工作进度安排"
        title_para = slide.shapes.title.text_frame.paragraphs[0]
        title_para.font.size = Pt(28)
        title_para.font.bold = True
        title_para.font.color.rgb = WHITE
        title_para.alignment = PP_ALIGN.LEFT
    
    # 定义布局参数（优化间距）
    left_margin = Inches(0.5)
    top_margin = Inches(2.0)
    task_name_width = Inches(3.2)
    chart_left = left_margin + task_name_width + Inches(0.1)
    chart_width = Inches(9.0)
    chart_height = Inches(4.2)
    row_height = chart_height / len(tasks)
    
    # ========== 1. 绘制任务名称区域背景 ==========
    task_area_bg = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        left_margin, top_margin,
        task_name_width, chart_height
    )
    task_area_bg.fill.solid()
    task_area_bg.fill.fore_color.rgb = TASK_BG
    task_area_bg.line.color.rgb = GRID_DARK
    task_area_bg.line.width = Pt(1)
    
    # ========== 2. 绘制时间轴区域背景 ==========
    chart_bg = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        chart_left, top_margin,
        chart_width, chart_height
    )
    chart_bg.fill.solid()
    chart_bg.fill.fore_color.rgb = WHITE
    chart_bg.line.color.rgb = GRID_DARK
    chart_bg.line.width = Pt(1.5)
    
    # ========== 3. 绘制时间轴标题栏 ==========
    timeline_header_height = Inches(0.5)
    timeline_header = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        chart_left, top_margin - timeline_header_height,
        chart_width, timeline_header_height
    )
    timeline_header.fill.solid()
    timeline_header.fill.fore_color.rgb = PRIMARY_BLUE_DARK
    timeline_header.line.color.rgb = PRIMARY_BLUE_DARK
    timeline_header.line.width = Pt(0)
    
    # 时间轴标题文字
    header_text = slide.shapes.add_textbox(
        chart_left + Inches(0.2), top_margin - timeline_header_height + Inches(0.1),
        chart_width - Inches(0.4), timeline_header_height - Inches(0.2)
    )
    tf = header_text.text_frame
    p = tf.paragraphs[0]
    p.text = "时间轴 (2025.12 - 2026.12)"
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.LEFT
    
    # ========== 4. 绘制精细网格线系统 ==========
    num_months = 13  # 从2025.12到2026.12共13个月
    
    # 主要网格线（每月）
    for i in range(num_months):
        x = chart_left + (i / (num_months - 1)) * chart_width
        
        # 主要垂直线
        line = slide.shapes.add_connector(
            1, x, top_margin, x, top_margin + chart_height
        )
        line.line.color.rgb = GRID_LIGHT
        line.line.width = Pt(0.5)
        
        # 时间标签（在标题栏中）
        month_num = min_time + (i / (num_months - 1)) * time_range
        month_str = num_to_month(month_num)
        
        # 简化月份显示（只显示月份数字）
        month_display = month_str.split('.')[1] if '.' in month_str else month_str
        
        label = slide.shapes.add_textbox(
            x - Inches(0.15), top_margin - timeline_header_height + Inches(0.1),
            Inches(0.3), timeline_header_height - Inches(0.2)
        )
        tf = label.text_frame
        p = tf.paragraphs[0]
        p.text = month_display
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.CENTER
    
    # 年份标签
    year_label = slide.shapes.add_textbox(
        chart_left + Inches(0.2), top_margin - timeline_header_height - Inches(0.35),
        Inches(1.5), Inches(0.3)
    )
    tf = year_label.text_frame
    p = tf.paragraphs[0]
    p.text = "2025年12月 - 2026年12月"
    p.font.size = Pt(11)
    p.font.bold = False
    p.font.color.rgb = DARK_GRAY
    p.alignment = PP_ALIGN.LEFT
    
    # ========== 5. 绘制任务行 ==========
    for i, task in enumerate(tasks):
        y = top_margin + i * row_height
        task_row_height = row_height
        
        # 任务行背景（交替颜色，更专业）
        if i % 2 == 0:
            row_bg = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE,
                chart_left, y,
                chart_width, task_row_height
            )
            row_bg.fill.solid()
            row_bg.fill.fore_color.rgb = LIGHT_GRAY
            row_bg.line.fill.background()  # 无边框
            row_bg.line.width = Pt(0)
        
        # 任务行分隔线
        if i > 0:
            separator = slide.shapes.add_connector(
                1, chart_left, y, chart_left + chart_width, y
            )
            separator.line.color.rgb = GRID_LIGHT
            separator.line.width = Pt(0.5)
        
        # ========== 任务名称区域 ==========
        # 任务名称背景（如果需要）
        task_name_bg = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            left_margin + Inches(0.05), y + Inches(0.05),
            task_name_width - Inches(0.1), task_row_height - Inches(0.1)
        )
        task_name_bg.fill.solid()
        task_name_bg.fill.fore_color.rgb = WHITE
        task_name_bg.line.fill.background()  # 无边框
        task_name_bg.line.width = Pt(0)
        
        # 任务名称
        name_box = slide.shapes.add_textbox(
            left_margin + Inches(0.15), y + Inches(0.08),
            task_name_width - Inches(0.3), Inches(0.35)
        )
        tf = name_box.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.TOP
        p = tf.paragraphs[0]
        p.text = task["name"]
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = DARK_GRAY
        p.space_after = Pt(2)
        
        # 任务描述
        desc_p = tf.add_paragraph()
        desc_p.text = task["desc"]
        desc_p.font.size = Pt(10)
        desc_p.font.bold = False
        desc_p.font.color.rgb = RGBColor(96, 94, 92)
        desc_p.space_after = Pt(0)
        
        # ========== 任务条（专业样式） ==========
        start_num = month_to_num(task["start"])
        end_num = month_to_num(task["end"])
        start_pos = ((start_num - min_time) / time_range) * chart_width
        duration = end_num - start_num + 1/12
        bar_width = (duration / time_range) * chart_width
        
        # 任务条位置（垂直居中）
        bar_y = y + (task_row_height - Inches(0.4)) / 2
        bar_height = Inches(0.4)
        
        # 主任务条（带渐变效果）
        bar = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            chart_left + start_pos, bar_y,
            bar_width, bar_height
        )
        
        # 使用专业蓝色渐变
        try:
            fill = bar.fill
            fill.gradient()
            fill.gradient_angle = 0.0
            fill.gradient_stops[0].color.rgb = PRIMARY_BLUE
            fill.gradient_stops[1].color.rgb = PRIMARY_BLUE_DARK
        except Exception:
            fill = bar.fill
            fill.solid()
            fill.fore_color.rgb = PRIMARY_BLUE
        
        bar.line.color.rgb = PRIMARY_BLUE_DARK
        bar.line.width = Pt(1.5)
        
        # 任务条上的时间标签（白色文字，更清晰）
        if bar_width > Inches(0.8):  # 只在足够宽的任务条上显示
            time_label = slide.shapes.add_textbox(
                chart_left + start_pos, bar_y,
                bar_width, bar_height
            )
            tf = time_label.text_frame
            p = tf.paragraphs[0]
            p.text = f"{task['start']} - {task['end']}"
            p.font.size = Pt(9)
            p.font.bold = True
            p.font.color.rgb = WHITE
            p.alignment = PP_ALIGN.CENTER
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        
        # 任务条阴影效果（通过添加一个偏移的浅色矩形模拟）
        shadow = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            chart_left + start_pos + Pt(2), bar_y + Pt(2),
            bar_width, bar_height
        )
        shadow.fill.solid()
        shadow.fill.fore_color.rgb = RGBColor(220, 220, 220)  # 浅灰色阴影
        shadow.line.fill.background()  # 无边框
        shadow.line.width = Pt(0)
        # 将阴影移到后面
        try:
            shadow.element.getparent().remove(shadow.element)
            bar.element.getparent().insert(0, shadow.element)
        except Exception:
            pass
    
    # ========== 6. 添加图例（可选） ==========
    legend_y = top_margin + chart_height + Inches(0.3)
    legend_text = slide.shapes.add_textbox(
        left_margin, legend_y,
        Inches(4), Inches(0.3)
    )
    tf = legend_text.text_frame
    p = tf.paragraphs[0]
    p.text = "注：每个阶段的时间范围以任务条长度表示"
    p.font.size = Pt(9)
    p.font.color.rgb = RGBColor(96, 94, 92)
    p.alignment = PP_ALIGN.LEFT

def main():
    # 查找PPT文件
    import os
    import glob
    
    ppt_files = glob.glob("*.pptx")
    if not ppt_files:
        print("错误：当前目录下没有找到PPT文件")
        return
    
    # 优先查找包含"开题报告"或"蒋灵堉"的文件
    ppt_path = None
    for f in ppt_files:
        if "开题报告" in f or "蒋灵堉" in f:
            ppt_path = f
            break
    
    if not ppt_path:
        ppt_path = ppt_files[0]
    
    print(f"正在打开PPT文件: {ppt_path}")
    
    try:
        prs = Presentation(ppt_path)
        print(f"成功打开PPT，共有 {len(prs.slides)} 张幻灯片")
    except Exception as e:
        print(f"打开文件时出错: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # 查找包含"工作进度安排"的幻灯片
    target_slide = None
    target_idx = None
    
    # 方法1: 查找包含任务关键词的幻灯片
    for i, slide in enumerate(prs.slides):
        title_match = False
        if slide.shapes.title and "工作进度安排" in slide.shapes.title.text:
            title_match = True
        
        content_text = ""
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                content_text += shape.text
        
        content_match = "工作进度安排" in content_text
        has_tasks = any(keyword in content_text for keyword in ["文献调研", "数据处理", "模型建立", "模型评估", "总结完善"])
        has_dates = any(date in content_text for date in ["2025.12", "2026.01", "2026.02", "2026.03", "2026.04"])
        
        if (title_match or content_match) and (has_tasks or has_dates):
            target_slide = slide
            target_idx = i
            print(f"找到工作进度安排幻灯片：第 {i+1} 张（包含任务内容或日期）")
            break
    
    # 方法2: 如果没找到，查找包含日期的幻灯片（可能是之前创建的甘特图）
    if not target_slide:
        for i, slide in enumerate(prs.slides):
            content_text = ""
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    content_text += shape.text
            
            # 检查是否包含多个日期（可能是甘特图）
            date_count = sum(1 for date in ["2025.12", "2026.01", "2026.02", "2026.03", "2026.04", "2026.05", "2026.06", "2026.07", "2026.08", "2026.09", "2026.10", "2026.11", "2026.12"] if date in content_text)
            if date_count >= 5:  # 如果包含5个以上日期，可能是甘特图页
                target_slide = slide
                target_idx = i
                print(f"找到工作进度安排幻灯片：第 {i+1} 张（包含多个日期，可能是甘特图）")
                break
    
    # 方法3: 如果还是没找到，查找标题包含"工作进度"或"安排"的
    if not target_slide:
        for i, slide in enumerate(prs.slides):
            if slide.shapes.title:
                title_text = slide.shapes.title.text
                if "工作进度" in title_text or "安排" in title_text:
                    target_slide = slide
                    target_idx = i
                    print(f"找到工作进度安排幻灯片：第 {i+1} 张（通过标题）")
                    break
    
    if not target_slide:
        print("未找到包含'工作进度安排'的幻灯片")
        print("提示：请确保PPT中包含'工作进度安排'相关内容")
        return
    
    # 创建甘特图
    print("正在创建专业级甘特图...")
    try:
        create_gantt_chart(target_slide, prs)
        print("✅ 专业级甘特图创建成功！")
    except Exception as e:
        print(f"创建甘特图时出错: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # 保存文件
    try:
        prs.save(ppt_path)
        print(f"✅ PPT文件已保存：{ppt_path}")
    except Exception as e:
        print(f"保存文件时出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
