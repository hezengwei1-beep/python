from pptx import Presentation
from pptx.util import Pt, Inches
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor

def create_kaiti_presentation():
    """基于开题报告生成PPT"""
    # 加载模板文件
    try:
        prs = Presentation("template.pptx") 
        print("成功加载模板文件！")
    except FileNotFoundError:
        print("错误：找不到 'template.pptx'。请确保文件已存在。")
        return
    
    # 删除所有现有幻灯片，但保留母版样式和版式
    print(f"模板原有幻灯片数量: {len(prs.slides)}")
    for i in range(len(prs.slides) - 1, -1, -1):
        rId = prs.slides._sldIdLst[i].rId
        prs.part.drop_rel(rId)
        del prs.slides._sldIdLst[i]
    print("已清空模板中的现有幻灯片，保留母版样式")
    
    # 定义辅助函数
    def set_font(paragraph, font_name="Microsoft YaHei", font_size=None, bold=True):
        """设置段落字体"""
        try:
            font = paragraph.font
            font.name = font_name
            if font_size:
                font.size = font_size
            font.bold = bold
        except Exception as e:
            print(f"      字体设置警告: {e}")
    
    def add_slide(prs, title_text, content_list, layout_idx=3):
        """添加内容页"""
        slide_layout = prs.slide_layouts[layout_idx]
        slide = prs.slides.add_slide(slide_layout)
        
        try:
            title = slide.shapes.title
            title.text = title_text
            title_para = title.text_frame.paragraphs[0]
            title_para.alignment = PP_ALIGN.LEFT  # 标题左对齐
            set_font(title_para, font_size=Pt(28))
            print(f"  ✓ 标题已设置: {title_text}")
        except Exception as e:
            print(f"  ⚠ 标题设置失败: {e}")
        
        body_shape = None
        try:
            for shape in slide.placeholders:
                if shape.placeholder_format.idx == 1 and shape.placeholder_format.type == 2:
                    body_shape = shape
                    break
        except Exception:
            pass
        
        if body_shape:
            try:
                tf = body_shape.text_frame
                tf.clear()
                tf.margin_left = Pt(18)  # 设置左边距
                tf.margin_right = Pt(18)  # 设置右边距
                tf.word_wrap = True
                
                for point in content_list:
                    if point.strip() == "":
                        # 空行
                        p = tf.add_paragraph()
                        p.space_after = Pt(6)
                    else:
                        p = tf.add_paragraph()
                        p.text = point
                        p.space_after = Pt(8)
                        p.alignment = PP_ALIGN.LEFT  # 文本左对齐
                        set_font(p, font_size=Pt(14), bold=False)
                        if point.strip().startswith("-") or point.strip().startswith("•") or point.strip().startswith("1.") or point.strip().startswith("2.") or point.strip().startswith("3.") or point.strip().startswith("4."):
                            p.level = 1
                            p.left_indent = Pt(0)
                        # 如果是数字开头的项目，保持左对齐
                        if any(point.strip().startswith(f"{i}.") for i in range(1, 10)):
                            p.level = 0
                
                print(f"  ✓ 正文内容已添加 ({len([c for c in content_list if c.strip()])} 条)")
            except Exception as e:
                print(f"  ✗ 正文内容添加失败: {e}")
                import traceback
                traceback.print_exc()
        else:
            print(f"  ⚠ 警告：页面 '{title_text}' 找不到正文文本框")
    
    # 1. 封面页
    print("\n处理封面页...")
    try:
        cover_slide = prs.slides.add_slide(prs.slide_layouts[6])  # 仅标题版式
        
        # 使用标题框设置主标题（居中）
        title_shape = cover_slide.shapes.title
        title_shape.text = "基于机器学习的糖尿病肾病预测模型的建立与验证"
        title_frame = title_shape.text_frame
        title_frame.word_wrap = True
        title_p = title_frame.paragraphs[0]
        title_p.alignment = PP_ALIGN.CENTER
        title_p.font.name = "Microsoft YaHei"
        title_p.font.size = Pt(36)
        title_p.font.bold = True
        title_p.space_after = Pt(20)
        
        # 调整标题框位置和大小
        title_shape.left = Inches(0.5)
        title_shape.top = Inches(1.2)
        title_shape.width = Inches(9)
        title_shape.height = Inches(1.5)
        
        # 添加英文副标题（左对齐）
        subtitle_box = cover_slide.shapes.add_textbox(Inches(0.5), Inches(2.9), Inches(9), Inches(0.8))
        subtitle_frame = subtitle_box.text_frame
        subtitle_frame.word_wrap = True
        subtitle_frame.margin_left = Pt(0)
        subtitle_frame.margin_right = Pt(0)
        subtitle_p = subtitle_frame.paragraphs[0]
        subtitle_p.text = "Establishment and Validation of a Diabetes Nephropathy Prediction Model Based on Machine Learning"
        subtitle_p.alignment = PP_ALIGN.LEFT
        subtitle_p.font.name = "Arial"
        subtitle_p.font.size = Pt(14)
        subtitle_p.font.bold = False
        
        # 添加作者信息（左对齐，下方）
        info_box = cover_slide.shapes.add_textbox(Inches(0.5), Inches(4.3), Inches(9), Inches(2.5))
        info_frame = info_box.text_frame
        info_frame.word_wrap = False
        info_frame.margin_left = Pt(0)
        info_frame.margin_right = Pt(0)
        info_frame.vertical_anchor = MSO_ANCHOR.TOP
        
        # 作者
        author_p = info_frame.paragraphs[0]
        author_p.text = "作者：蒋灵堉"
        author_p.alignment = PP_ALIGN.LEFT
        author_p.font.name = "Microsoft YaHei"
        author_p.font.size = Pt(18)
        author_p.font.bold = True
        author_p.space_after = Pt(12)
        
        # 专业
        major_p = info_frame.add_paragraph()
        major_p.text = "专业：公共卫生硕士 | 流行病与卫生统计"
        major_p.alignment = PP_ALIGN.LEFT
        major_p.font.name = "Microsoft YaHei"
        major_p.font.size = Pt(18)
        major_p.font.bold = True
        major_p.space_after = Pt(12)
        
        # 指导教师
        advisor_p = info_frame.add_paragraph()
        advisor_p.text = "指导教师：田肃岩 / 朱英（校外）"
        advisor_p.alignment = PP_ALIGN.LEFT
        advisor_p.font.name = "Microsoft YaHei"
        advisor_p.font.size = Pt(18)
        advisor_p.font.bold = True
        advisor_p.space_after = Pt(12)
        
        # 学校和日期
        school_p = info_frame.add_paragraph()
        school_p.text = "吉林大学 | 2026年1月"
        school_p.alignment = PP_ALIGN.LEFT
        school_p.font.name = "Microsoft YaHei"
        school_p.font.size = Pt(18)
        school_p.font.bold = True
        
        print("  ✓ 封面页已创建")
    except Exception as e:
        print(f"  ⚠ 封面设置失败: {e}")
        import traceback
        traceback.print_exc()
    
    # 2. 目录页
    print("\n添加目录页...")
    add_slide(prs, "汇报提纲", [
        "一、研究背景与意义",
        "二、国内外研究现状",
        "三、研究目的与内容",
        "四、研究方案与技术路线",
        "五、困难预估与解决方案",
        "六、工作进度安排"
    ])
    
    # 3. 研究背景1 - DKD严峻形势
    print("\n添加研究背景1...")
    add_slide(prs, "一、研究背景：糖尿病肾病（DKD）的严峻形势", [
        "主要统计数据：",
        "- 20-40%的糖尿病患者最终会合并发生DKD",
        "- 全球终末期肾病（ESRD）最主要致病原因",
        "- 起病隐匿，诊断时往往已到中晚期",
        "",
        "主要危害：",
        "- 肾功能进行性下降 → 需长期透析或肾脏移植",
        "- 心血管疾病风险大幅提高",
        "- 严重影响生活质量，加重医疗负担"
    ])
    
    # 4. 研究背景2 - 机器学习优势与挑战
    print("\n添加研究背景2...")
    add_slide(prs, "一、研究背景：机器学习的优势与挑战", [
        "传统模型 vs 机器学习模型：",
        "- 传统模型：AUC ≈ 0.79，仅能纳入有限因素，线性加权",
        "- 机器学习模型：AUC 0.80-0.90+，自动学习潜在联系，捕捉复杂非线性关系",
        "",
        "机器学习优势：",
        "- 自动学习潜在联系",
        "- 捕捉复杂非线性关系",
        "- 模拟临床决策路径",
        "",
        "挑战：",
        "- '黑箱'特征 → 决策过程不透明 → 临床可信度低"
    ])
    
    # 5. 研究现状
    print("\n添加研究现状...")
    add_slide(prs, "二、国内外研究现状", [
        "机器学习DKD预测模型研究进展：",
        "",
        "常用算法：",
        "- Logistic回归、随机森林(RF)、决策树、XGBoost",
        "- LightGBM、AdaBoost、SVM、神经网络",
        "",
        "模型性能：",
        "- 综合AUC：内部验证 0.839，外部验证 0.830",
        "- 中国人群AUC：0.810",
        "",
        "现有研究不足：",
        "- 模型数量有限",
        "- 训练不足，泛化能力差",
        "- 解释性不足，难以临床转化"
    ])
    
    # 6. 研究目的
    print("\n添加研究目的...")
    add_slide(prs, "三、研究目的", [
        "总目标：建立简便实用且预测性能较高的DKD风险预测模型",
        "",
        "具体内容：",
        "1. 特征筛选：机器学习算法筛选重要影响因素",
        "2. 模型比较：运用多种机器学习方法比较性能",
        "3. 可解释分析：SHAP方法说明关键风险因素"
    ])
    
    # 7. 技术路线总览
    print("\n添加技术路线...")
    add_slide(prs, "四、研究方案：技术路线总览", [
        "数据来源：",
        "- NHANES数据库（2017-2018）",
        "",
        "数据处理流程：",
        "1. 数据清洗、处理缺失值",
        "2. LASSO特征筛选",
        "3. 构建9种机器学习模型：",
        "   - LR、RF、XGBoost、LightGBM、AdaBoost",
        "   - GBN、KNN、SVM、MLP",
        "4. 10折交叉验证、超参数优化",
        "5. 模型验证评价：AUC/ROC/DCA",
        "6. SHAP可解释分析、列线图可视化"
    ])
    
    # 8. 结局变量定义
    print("\n添加结局变量定义...")
    add_slide(prs, "四、研究方案：结局变量定义 - DKD诊断标准", [
        "DKD诊断标准（符合任一条件即判定为DKD）：",
        "",
        "条件1：",
        "- eGFR < 60 ml·min⁻¹·(1.73m²)⁻¹",
        "",
        "和/或 (OR)",
        "",
        "条件2：",
        "- UACR ≥ 30 mg/g"
    ])
    
    # 9. 模型评价指标
    print("\n添加模型评价指标...")
    add_slide(prs, "四、研究方案：模型验证与评价指标", [
        "数据划分：",
        "- 训练集：70%",
        "- 测试集：30%",
        "",
        "评价指标：",
        "1. 判别能力：AUC、ROC曲线、95%CI",
        "2. 分类性能：灵敏度、特异度、准确度、精确度、F1-score",
        "3. 校准度：校准曲线、Hosmer-Lemeshow检验",
        "4. 临床实用性：决策曲线分析（DCA）"
    ])
    
    # 10. 困难与解决方案
    print("\n添加困难预估与解决方案...")
    add_slide(prs, "五、困难预估与解决方案", [
        "困难1：数据适用性",
        "- 问题：横断面数据，非前瞻性",
        "- 解决方案：明确模型适用范围（筛查现有未诊断DKD）",
        "",
        "困难2：变量选择",
        "- 问题：可能遗漏或冗余",
        "- 解决方案：结合文献 + LASSO筛选，不盲目依赖算法",
        "",
        "困难3：过拟合风险",
        "- 问题：泛化能力下降",
        "- 解决方案：交叉验证 + 正则化 + 早停策略 + 学习曲线监控",
        "",
        "困难4：可解释性不足",
        "- 问题：临床接受度低",
        "- 解决方案：SHAP分析 + 列线图 + 风险评分可视化"
    ])
    
    # 11. 工作进度安排
    print("\n添加工作进度安排...")
    add_slide(prs, "六、工作进度安排", [
        "研究周期：2025年12月 ~ 2026年12月",
        "",
        "时间安排：",
        "• 2025.12-2026.02：文献调研与方案设计",
        "• 2026.03-2026.05：数据处理与特征筛选（LASSO）",
        "• 2026.06-2026.08：模型建立与训练验证（9种算法）",
        "• 2026.09-2026.10：模型评估与结果分析（SHAP解释）",
        "• 2026.11-2026.12：总结完善与课题结题"
    ])
    
    # 12. 结束页
    print("\n处理结束页...")
    try:
        end_slide = prs.slides.add_slide(prs.slide_layouts[6])
        
        # 使用文本框精确控制格式
        title_box = end_slide.shapes.add_textbox(Inches(1), Inches(2), Inches(8), Inches(1.5))
        title_frame = title_box.text_frame
        title_frame.word_wrap = False
        
        title_p = title_frame.paragraphs[0]
        title_p.text = "谢谢各位老师！"
        title_p.alignment = PP_ALIGN.CENTER
        title_p.font.name = "Microsoft YaHei"
        title_p.font.size = Pt(44)
        title_p.font.bold = True
        title_p.space_after = Pt(20)
        
        subtitle_p = title_frame.add_paragraph()
        subtitle_p.text = "敬请指导"
        subtitle_p.alignment = PP_ALIGN.CENTER
        subtitle_p.font.name = "Microsoft YaHei"
        subtitle_p.font.size = Pt(28)
        subtitle_p.font.bold = True
        subtitle_p.space_after = Pt(40)
        
        # 作者信息（底部，左对齐）
        info_box = end_slide.shapes.add_textbox(Inches(1), Inches(5), Inches(8), Inches(2))
        info_frame = info_box.text_frame
        info_frame.word_wrap = False
        
        info_p = info_frame.paragraphs[0]
        info_p.text = "吉林大学"
        info_p.alignment = PP_ALIGN.LEFT
        info_p.font.name = "Microsoft YaHei"
        info_p.font.size = Pt(16)
        info_p.font.bold = False
        info_p.space_after = Pt(8)
        
        major_p = info_frame.add_paragraph()
        major_p.text = "公共卫生硕士"
        major_p.alignment = PP_ALIGN.LEFT
        major_p.font.name = "Microsoft YaHei"
        major_p.font.size = Pt(16)
        major_p.font.bold = False
        major_p.space_after = Pt(8)
        
        name_p = info_frame.add_paragraph()
        name_p.text = "蒋灵堉"
        name_p.alignment = PP_ALIGN.LEFT
        name_p.font.name = "Microsoft YaHei"
        name_p.font.size = Pt(16)
        name_p.font.bold = False
        name_p.space_after = Pt(8)
        
        date_p = info_frame.add_paragraph()
        date_p.text = "2026年1月"
        date_p.alignment = PP_ALIGN.LEFT
        date_p.font.name = "Microsoft YaHei"
        date_p.font.size = Pt(16)
        date_p.font.bold = False
        
        print("  ✓ 结束页已创建")
    except Exception as e:
        print(f"  ⚠ 结束页设置失败: {e}")
        import traceback
        traceback.print_exc()
    
    # 保存文件
    output_file = "糖尿病肾病预测模型开题报告.pptx"
    prs.save(output_file)
    print(f"\n✅ 成功！PPT文件已生成: {output_file}")
    print(f"   共生成 {len(prs.slides)} 页幻灯片")

if __name__ == "__main__":
    create_kaiti_presentation()

