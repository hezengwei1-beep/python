from pptx import Presentation
from pptx.util import Pt, Inches
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor

def modify_epidemiology_slide():
    """修改研究背景-糖尿病肾病的流行病学现状这一页"""
    
    # 打开现有PPT
    ppt_path = "开题报告-蒋灵堉2024724026.pptx"
    try:
        prs = Presentation(ppt_path)
        print(f"成功打开PPT，共有 {len(prs.slides)} 张幻灯片")
    except FileNotFoundError:
        print(f"错误：找不到文件 '{ppt_path}'")
        return
    
    # 查找目标幻灯片（第3张，索引为2）
    target_idx = 2  # 第3张幻灯片
    if target_idx >= len(prs.slides):
        print(f"错误：PPT只有 {len(prs.slides)} 张幻灯片，无法修改第 {target_idx+1} 张")
        return
    
    slide = prs.slides[target_idx]
    print(f"正在修改第 {target_idx+1} 张幻灯片...")
    
    # 定义颜色
    DARK_BLUE = RGBColor(30, 58, 95)      # #1E3A5F
    LIGHT_BLUE = RGBColor(74, 144, 217)   # #4A90D9
    WHITE = RGBColor(255, 255, 255)
    BLACK = RGBColor(0, 0, 0)
    
    # 清空现有内容（保留标题栏）
    shapes_to_remove = []
    for shape in slide.shapes:
        # 保留标题栏（通常是第一个矩形）
        if shape.shape_type == MSO_SHAPE.RECTANGLE:
            # 检查是否是标题栏（通常在顶部）
            if hasattr(shape, 'top') and shape.top < Inches(1.5):
                continue
        shapes_to_remove.append(shape)
    
    # 删除其他形状
    for shape in shapes_to_remove:
        try:
            sp = shape._element
            sp.getparent().remove(sp)
        except Exception:
            pass
    
    # 确保有标题栏
    has_header = False
    for shape in slide.shapes:
        if shape.shape_type == MSO_SHAPE.RECTANGLE and hasattr(shape, 'top') and shape.top < Inches(1.5):
            has_header = True
            break
    
    if not has_header:
        # 创建顶部深蓝色标题栏
        header = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(1.2)
        )
        header.fill.solid()
        header.fill.fore_color.rgb = DARK_BLUE
        header.line.fill.background()
        
        # 添加标题文字
        title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(12), Inches(0.8))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = "研究背景-糖尿病肾病的流行病学现状"
        p.font.size = Pt(32)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.LEFT
    
    # ========== 左侧上半部分：全球患病率 ==========
    # 标题框
    prevalence_title_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.5), Inches(5.5), Inches(0.5))
    tf = prevalence_title_box.text_frame
    p = tf.paragraphs[0]
    p.text = "全球患病率"
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.LEFT
    
    # 标题背景
    prevalence_header = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(1.5), Inches(5.5), Inches(0.5)
    )
    prevalence_header.fill.solid()
    prevalence_header.fill.fore_color.rgb = DARK_BLUE
    prevalence_header.line.fill.background()
    # 将标题框移到前面
    slide.shapes._spTree.remove(prevalence_title_box._element)
    slide.shapes._spTree.insert(2, prevalence_title_box._element)
    
    # 患病率数据内容框（白色背景）
    prevalence_content_box = slide.shapes.add_textbox(Inches(0.5), Inches(2.1), Inches(5.5), Inches(2.5))
    tf = prevalence_content_box.text_frame
    tf.word_wrap = True
    tf.margin_left = Pt(10)
    tf.margin_right = Pt(10)
    tf.margin_top = Pt(10)
    tf.margin_bottom = Pt(10)
    
    prevalence_data = [
        "USA (美国):",
        "  DKD 28-63%, NDKD 19-53%, Mixed 19-39%",
        "",
        "Europe (欧洲):",
        "  DKD 34-85%, NDKD 14-62%, Mixed 3-17%",
        "",
        "Africa (非洲):",
        "  DKD 24-55%, NDKD 44-69%, Mixed 32-45%",
        "",
        "China (中国):",
        "  DKD 6-74%, NDKD 16-64%, Mixed 11-45%",
        "",
        "India (印度):",
        "  DKD 35-56%, NDKD 23-50%, Mixed 13-42%"
    ]
    
    for i, line in enumerate(prevalence_data):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = line
        p.font.size = Pt(11)
        p.font.color.rgb = BLACK
        if line.strip().endswith(":"):
            p.font.bold = True
        p.space_after = Pt(4)
    
    # 添加背景框
    prevalence_bg = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(2.1), Inches(5.5), Inches(2.5)
    )
    prevalence_bg.fill.solid()
    prevalence_bg.fill.fore_color.rgb = WHITE
    prevalence_bg.line.color.rgb = RGBColor(200, 200, 200)
    prevalence_bg.line.width = Pt(1)
    # 将内容框移到前面
    slide.shapes._spTree.remove(prevalence_content_box._element)
    slide.shapes._spTree.insert(2, prevalence_content_box._element)
    
    # ========== 右侧上半部分：DKD的特点 ==========
    # 标题框
    dkd_title_box = slide.shapes.add_textbox(Inches(6.5), Inches(1.5), Inches(6.5), Inches(0.5))
    tf = dkd_title_box.text_frame
    p = tf.paragraphs[0]
    p.text = "DKD的特点"
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.LEFT
    
    # 标题背景
    dkd_header = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(6.5), Inches(1.5), Inches(6.5), Inches(0.5)
    )
    dkd_header.fill.solid()
    dkd_header.fill.fore_color.rgb = DARK_BLUE
    dkd_header.line.fill.background()
    # 将标题框移到前面
    slide.shapes._spTree.remove(dkd_title_box._element)
    slide.shapes._spTree.insert(2, dkd_title_box._element)
    
    # DKD特点内容框 - 根据参考页面，这里应该包含两张图表
    # 由于python-pptx无法直接插入图片，这里用文字说明替代
    # 实际使用时，可以手动插入图表图片
    dkd_content_box = slide.shapes.add_textbox(Inches(6.5), Inches(2.1), Inches(6.5), Inches(2.5))
    tf = dkd_content_box.text_frame
    tf.word_wrap = True
    tf.margin_left = Pt(10)
    tf.margin_right = Pt(10)
    tf.margin_top = Pt(10)
    tf.margin_bottom = Pt(10)
    
    # 根据参考页面描述，这里应该包含两张图表
    # 图表1：DKD管理流程图
    # 图表2：SGLT2抑制剂作用机制图
    # 用文字说明替代，实际使用时请插入相应图表
    dkd_content = [
        "【图表区域】",
        "",
        "图表1：DKD管理流程图",
        "  DKD → 过去管理 → 临床试验 → 新指南建议 → 未来管理",
        "",
        "图表2：SGLT2抑制剂作用机制",
        "  改善因素：高血糖、高血压、炎症、纤维化等",
        "  作用未明确：内皮功能障碍、线粒体损伤等",
        "",
        "※ 建议：从此处插入相关医学图表图片"
    ]
    
    for i, line in enumerate(dkd_content):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = line
        if "【" in line or "※" in line:
            p.font.size = Pt(9)
            p.font.italic = True
            p.font.color.rgb = RGBColor(120, 120, 120)
        elif "图表" in line:
            p.font.size = Pt(11)
            p.font.bold = True
            p.font.color.rgb = BLACK
        else:
            p.font.size = Pt(10)
            p.font.color.rgb = BLACK
        p.space_after = Pt(2)
    
    # 添加背景框
    dkd_bg = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(6.5), Inches(2.1), Inches(6.5), Inches(2.5)
    )
    dkd_bg.fill.solid()
    dkd_bg.fill.fore_color.rgb = WHITE
    dkd_bg.line.color.rgb = RGBColor(200, 200, 200)
    dkd_bg.line.width = Pt(1)
    # 将内容框移到前面
    slide.shapes._spTree.remove(dkd_content_box._element)
    slide.shapes._spTree.insert(2, dkd_content_box._element)
    
    # ========== 底部左侧：文字描述 ==========
    bottom_left_box = slide.shapes.add_textbox(Inches(0.5), Inches(4.8), Inches(5.5), Inches(2.2))
    tf = bottom_left_box.text_frame
    tf.word_wrap = True
    tf.margin_left = Pt(10)
    tf.margin_right = Pt(10)
    tf.margin_top = Pt(10)
    tf.margin_bottom = Pt(10)
    
    # 使用run来实现部分文字加粗
    p = tf.paragraphs[0]
    p.text = ""
    run1 = p.add_run()
    run1.text = "糖尿病肾病是糖尿病最常见的微血管并发症之一，在全球范围内已成为终末期肾病（ESRD）最主要的致病原因。2017年，国际糖尿病联合会（IDF）预测全球有4.51亿糖尿病患者，预计到2045年这一数字将增加到"
    run1.font.size = Pt(12)
    run1.font.color.rgb = BLACK
    
    run2 = p.add_run()
    run2.text = "6.93亿"
    run2.font.size = Pt(12)
    run2.font.bold = True
    run2.font.color.rgb = BLACK
    
    run3 = p.add_run()
    run3.text = "；在这些确诊的糖尿病病例中，约"
    run3.font.size = Pt(12)
    run3.font.color.rgb = BLACK
    
    run4 = p.add_run()
    run4.text = "90%"
    run4.font.size = Pt(12)
    run4.font.bold = True
    run4.font.color.rgb = BLACK
    
    run5 = p.add_run()
    run5.text = "的患者患有T2DM，近一半的T2DM患者最终发展为慢性肾病（CKD）。"
    run5.font.size = Pt(12)
    run5.font.color.rgb = BLACK
    
    # 添加背景框
    bottom_left_bg = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(4.8), Inches(5.5), Inches(2.2)
    )
    bottom_left_bg.fill.solid()
    bottom_left_bg.fill.fore_color.rgb = WHITE
    bottom_left_bg.line.color.rgb = RGBColor(200, 200, 200)
    bottom_left_bg.line.width = Pt(1)
    slide.shapes._spTree.remove(bottom_left_box._element)
    slide.shapes._spTree.insert(2, bottom_left_box._element)
    
    # ========== 底部右侧：列表和参考文献 ==========
    bottom_right_box = slide.shapes.add_textbox(Inches(6.5), Inches(4.8), Inches(6.5), Inches(2.2))
    tf = bottom_right_box.text_frame
    tf.word_wrap = True
    tf.margin_left = Pt(10)
    tf.margin_right = Pt(10)
    tf.margin_top = Pt(10)
    tf.margin_bottom = Pt(10)
    
    bottom_right_content = [
        "• 20%~40%的糖尿病患者最终会合并发生DKD",
        "",
        "• 可发展为需长期透析或肾脏移植治疗的ESRD，心血管疾病过早死亡风险大幅提高",
        "",
        "• 起病隐匿，早期症状不明显",
        "",
        "• 出现蛋白尿等显著症状时往往已是中晚期，严重影响患者生活质量并加重医疗负担",
        "",
        "参考文献：",
        "Anders HJ, et al. Nat Rev Nephrol. 2018",
        "DeFronzo et al., Nat Rev Nephrol, 2021"
    ]
    
    for i, line in enumerate(bottom_right_content):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = line
        if "参考文献" in line:
            p.font.size = Pt(11)
            p.font.bold = True
        elif line.startswith("Anders") or line.startswith("DeFronzo"):
            p.font.size = Pt(10)
            p.font.italic = True
        else:
            p.font.size = Pt(11)
        p.font.color.rgb = BLACK
        p.space_after = Pt(3)
    
    # 添加背景框
    bottom_right_bg = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(6.5), Inches(4.8), Inches(6.5), Inches(2.2)
    )
    bottom_right_bg.fill.solid()
    bottom_right_bg.fill.fore_color.rgb = WHITE
    bottom_right_bg.line.color.rgb = RGBColor(200, 200, 200)
    bottom_right_bg.line.width = Pt(1)
    slide.shapes._spTree.remove(bottom_right_box._element)
    slide.shapes._spTree.insert(2, bottom_right_box._element)
    
    # 保存文件
    output_file = "开题报告-蒋灵堉2024724026_修改版.pptx"
    prs.save(output_file)
    print(f"\n✅ 成功！文件已保存为: {output_file}")

if __name__ == "__main__":
    modify_epidemiology_slide()
