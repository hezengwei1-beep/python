from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import nsmap
from pptx.oxml import parse_xml

# 创建演示文稿
prs = Presentation()
prs.slide_width = Inches(13.333)  # 16:9比例
prs.slide_height = Inches(7.5)

# 定义颜色
DARK_BLUE = RGBColor(30, 58, 95)      # #1E3A5F
LIGHT_BLUE = RGBColor(74, 144, 217)   # #4A90D9
WHITE = RGBColor(255, 255, 255)

def add_title_slide(prs, title, subtitle):
    """添加标题页"""
    slide_layout = prs.slide_layouts[6]  # 空白布局
    slide = prs.slides.add_slide(slide_layout)
    
    # 深蓝色背景
    background = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height
    )
    background.fill.solid()
    background.fill.fore_color.rgb = DARK_BLUE
    background.line.fill.background()
    
    # 主标题
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(2), Inches(12.333), Inches(1.5))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(44)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.CENTER
    
    # 副标题
    subtitle_box = slide.shapes.add_textbox(Inches(0.5), Inches(3.8), Inches(12.333), Inches(2))
    tf = subtitle_box.text_frame
    tf.word_wrap = True
    for i, line in enumerate(subtitle):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = line
        p.font.size = Pt(20)
        p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.CENTER

def add_content_slide(prs, title, content_items, has_table=False, table_data=None):
    """添加内容页"""
    slide_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(slide_layout)
    
    # 顶部深蓝色条
    header = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(1.2)
    )
    header.fill.solid()
    header.fill.fore_color.rgb = DARK_BLUE
    header.line.fill.background()
    
    # 标题
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(12), Inches(0.8))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = WHITE
    
    # 内容区域
    if content_items:
        content_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(11.5), Inches(5.5))
        tf = content_box.text_frame
        tf.word_wrap = True
        
        for i, item in enumerate(content_items):
            if i == 0:
                p = tf.paragraphs[0]
            else:
                p = tf.add_paragraph()
            p.text = item
            p.font.size = Pt(22)
            p.font.color.rgb = DARK_BLUE
            p.space_after = Pt(12)
    
    # 如果有表格
    if has_table and table_data:
        rows, cols = len(table_data), len(table_data[0])
        table = slide.shapes.add_table(rows, cols, Inches(0.8), Inches(2.5), Inches(11.5), Inches(0.5 * rows)).table
        
        for i, row_data in enumerate(table_data):
            for j, cell_text in enumerate(row_data):
                cell = table.cell(i, j)
                cell.text = cell_text
                cell.text_frame.paragraphs[0].font.size = Pt(16)
                if i == 0:  # 表头
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = DARK_BLUE
                    cell.text_frame.paragraphs[0].font.color.rgb = WHITE
                    cell.text_frame.paragraphs[0].font.bold = True

# ============ 开始创建幻灯片 ============

# 第1页：封面
add_title_slide(prs, 
    "基于机器学习的糖尿病肾病预测模型的建立与验证",
    [
        "Establishment and Validation of a Diabetes Nephropathy",
        "Prediction Model Based on Machine Learning",
        "",
        "硕士学位论文开题报告",
        "",
        "作者：蒋灵堉    学号：2024724026",
        "专业：公共卫生硕士    导师：田肃岩 / 朱英",
        "吉林大学    2026年1月"
    ]
)

# 第2页：汇报提纲
add_content_slide(prs, "汇报提纲", [
    "01  研究背景与意义",
    "02  国内外研究现状",
    "03  研究目的与内容",
    "04  技术路线与方法",
    "05  困难预估与解决方案",
    "06  工作进度安排"
])

# 第3页：研究背景（一）
add_content_slide(prs, "研究背景（一）：糖尿病肾病的流行病学现状", [
    "⚠️ 糖尿病肾病（DKD）是糖尿病最常见的微血管并发症",
    "",
    "📊 关键数据：",
    "    • 20%~40% 的糖尿病患者最终会合并发生DKD",
    "    • DKD是终末期肾病（ESRD）最主要的致病原因",
    "    • 患者心血管疾病和过早死亡风险大幅提高",
    "",
    "🔴 核心问题：",
    "    • 起病隐匿，早期症状不明显",
    "    • 出现蛋白尿等显著症状时往往已是中晚期",
    "    • 肾损伤不可逆，严重影响生活质量",
    "",
    "➡️ 亟需早期识别高危人群、延缓肾损害进展"
])

# 第4页：研究背景（二）
add_content_slide(prs, "研究背景（二）：传统预测方法的局限性", [
    "📋 传统风险评估方法：",
    "    • 血糖控制水平、糖尿病病程、血压、蛋白尿等",
    "",
    "❌ 主要局限性：",
    "    • Logistic回归等传统模型仅能纳入有限因素",
    "    • 线性加权方式难以捕捉复杂非线性关系",
    "    • 预测性能有限（AUC约0.79）",
    "",
    "💡 机器学习的优势：",
    "    • 强大的数据处理能力",
    "    • 能够捕捉非线性关系",
    "    • 最佳模型AUC可达0.8~0.9以上"
])

# 第5页：研究背景（三）
add_content_slide(prs, "研究背景（三）：机器学习的挑战与解决方案", [
    "⚠️ 机器学习的\"黑箱\"问题：",
    "    • 复杂模型决策过程高度不透明",
    "    • 降低临床实践中的可信度及接受度",
    "    • 医生难以向患者解释病情",
    "",
    "✅ 解决方案：引入可解释性分析",
    "    • SHAP值（Shapley Additive Explanations）",
    "    • 显示各变量特征对模型决策的影响程度",
    "    • 辅助医生解释病情，提升患者依从性"
])

# 第6页：国内外研究现状（一）
add_content_slide(prs, "国内外研究现状（一）：传统预测模型", None, 
    has_table=True,
    table_data=[
        ["模型类型", "代表研究", "主要特点", "性能指标"],
        ["Logistic回归", "Dunkler等", "5-11个预测因子", "C=0.68-0.69"],
        ["COX回归", "Gao等", "UACR、血清肌酐等", "C=0.791"],
        ["列线图", "韩俊杰等", "5个危险因素", "AUC=0.866"],
        ["多基因评分", "Liao等", "临床+遗传因素", "AUC=0.85"]
    ]
)

# 第7页：国内外研究现状（二）
add_content_slide(prs, "国内外研究现状（二）：机器学习模型", [
    "📊 系统综述数据（25+项研究）：",
    "    • 内部验证集合计AUC：0.839",
    "    • 外部验证集合计AUC：0.830",
    "    • 显著高于传统Logistic回归的0.79",
    "",
    "🔧 常用机器学习算法：",
    "    • 随机森林（RF）",
    "    • 梯度提升树（XGBoost、LightGBM）",
    "    • 支持向量机（SVM）",
    "    • 神经网络（MLP）",
    "",
    "📈 代表性研究：Dong等比较7种算法，LightGBM最佳（AUC=0.815）"
])

# 第8页：现有研究不足
add_content_slide(prs, "现有研究的主要不足", [
    "🔴 纳入模型有限",
    "    • 多数研究仅采用单一机器学习算法",
    "    • 缺乏多模型系统比较，结论稳健性不足",
    "",
    "🔴 模型训练不充分",
    "    • 调参流程不规范",
    "    • 模型泛化能力下降",
    "",
    "🔴 临床解释性不足",
    "    • 缺乏对关键特征影响的深入解释",
    "    • 影响模型的临床转化应用",
    "",
    "➡️ 本研究的切入点与创新方向"
])

# 第9页：研究目的
add_content_slide(prs, "研究目的", [
    "🎯 核心目标：",
    "    建立简便实用且预测性能较高的DKD风险预测模型",
    "",
    "📋 具体目标：",
    "    1️⃣ 结合机器学习算法筛选重要影响因素",
    "    2️⃣ 运用多种机器学习方法比较预测性能",
    "    3️⃣ 采用可解释方法说明关键风险因素及作用大小",
    "    4️⃣ 提高机器学习DKD模型的临床可接受性",
    "",
    "🏥 最终目的：",
    "    为DKD患者的临床风险评估和早期干预提供便捷清晰的参考依据"
])

# 第10页：研究意义
add_content_slide(prs, "研究意义", [
    "🏥 临床意义：",
    "    • 帮助临床医师尽早识别肾脏风险高危者",
    "    • 及时采取干预措施（强化血糖血压控制、肾脏保护药物）",
    "    • 延缓肾功能恶化，改善患者预后",
    "",
    "🌍 公共卫生意义：",
    "    • 降低透析和心血管并发症发生率",
    "    • 减少ESRD及相关并发症的医疗负担",
    "",
    "🔬 学术意义：",
    "    • 通过多模型比较和SHAP可解释性分析",
    "    • 深入理解各因素对DKD的影响机制"
])

# 第11页：研究对象与数据
add_content_slide(prs, "研究对象与数据来源", None,
    has_table=True,
    table_data=[
        ["项目", "内容"],
        ["数据来源", "NHANES 2017-2018"],
        ["纳入标准", "年龄≥18岁，确诊糖尿病患者"],
        ["排除标准", "非糖尿病、妊娠期妇女、关键数据缺失"],
        ["结局定义", "eGFR<60 ml·min⁻¹·(1.73m²)⁻¹ 和/或 UACR≥30mg/g"],
        ["数据集划分", "训练集70% : 测试集30%"]
    ]
)

# 第12页：技术路线
add_content_slide(prs, "技术路线", [
    "📥 数据获取与清洗",
    "    NHANES 2017-2018 → 纳排标准筛选 → 缺失值处理",
    "",
    "🔍 特征筛选",
    "    LASSO回归（L1正则化）→ 10折交叉验证 → 关键特征集",
    "",
    "🤖 模型构建（9种算法）",
    "    LR | RF | XGBoost | LightGBM | AdaBoost | GBN | KNN | SVM | MLP",
    "",
    "📊 模型评估",
    "    AUC | 灵敏度 | 特异度 | 校准曲线 | DCA决策曲线",
    "",
    "💡 可解释性分析",
    "    SHAP值 → 全局重要性 + 个体解释 → 列线图/风险评分"
])

# 第13页：模型构建方法
add_content_slide(prs, "九种机器学习模型", [
    "📊 传统统计方法：",
    "    • Logistic Regression (LR)",
    "    • Gaussian Naive Bayes (GBN)",
    "",
    "🌲 集成学习方法：",
    "    • Random Forest (RF)",
    "    • XGBoost / LightGBM / AdaBoost",
    "",
    "🧠 其他方法：",
    "    • K-Nearest Neighbors (KNN)",
    "    • Support Vector Machine (SVM)",
    "    • Multi-Layer Perceptron (MLP)",
    "",
    "⚙️ 训练策略：10折交叉验证 + 超参数网格搜索"
])

# 第14页：模型评估指标
add_content_slide(prs, "模型评估与验证", [
    "📈 判别能力评估：",
    "    • ROC曲线与AUC值（95%置信区间）",
    "    • 灵敏度、特异度、准确度、精确度、F1-score",
    "",
    "📐 校准能力评估：",
    "    • 校准曲线（Calibration Curve）",
    "    • Hosmer-Lemeshow检验",
    "",
    "🏥 临床实用价值：",
    "    • 决策曲线分析（DCA）",
    "    • 不同阈值概率下的净收益比较",
    "",
    "📉 稳健性分析：",
    "    • 学习曲线（Learning Curve）诊断过拟合/欠拟合"
])

# 第15页：可解释性分析
add_content_slide(prs, "SHAP可解释性分析", [
    "🔬 SHAP值原理：",
    "    • 基于合作博弈论（Shapley值）",
    "    • 量化每个特征对个体预测结果的正负贡献",
    "",
    "📊 输出内容：",
    "    • 全局特征重要性图（Summary Plot）",
    "    • 特征效应图（Dependence Plot）",
    "    • 个体预测解释示例",
    "",
    "🎯 应用价值：",
    "    • 揭示模型决策逻辑",
    "    • 验证关键因素是否符合医学认知",
    "    • 增强临床医生对模型的信任度"
])

# 第16页：困难预估与解决方案
add_content_slide(prs, "困难预估与解决方案", None,
    has_table=True,
    table_data=[
        ["困难", "解决方案"],
        ["数据适用性（横断面数据）", "明确模型用于筛查现有未诊断DKD高危个体"],
        ["变量选择（高维、多重共线性）", "结合文献+LASSO筛选，不盲目依赖算法"],
        ["过拟合风险", "交叉验证+正则化+学习曲线监控"],
        ["可解释性不足", "SHAP分析+列线图+风险评分可视化"]
    ]
)

# 第17页：工作进度安排
add_content_slide(prs, "工作进度安排（2025.12 - 2026.12）", [
    "📅 2025.12 - 2026.02：文献调研与方案设计",
    "    收集文献，完善研究方案，制定数据分析计划",
    "",
    "📅 2026.03 - 2026.05：数据处理与特征筛选",
    "    数据清洗，LASSO特征筛选，确定模型输入特征",
    "",
    "📅 2026.06 - 2026.08：模型建立与训练验证",
    "    建立9种预测模型，10折交叉验证调优参数",
    "",
    "📅 2026.09 - 2026.10：模型评估与结果分析",
    "    比较模型性能，SHAP解释分析，生成列线图",
    "",
    "📅 2026.11 - 2026.12：总结完善与课题结题",
    "    撰写论文，修改完善，完成结题报告"
])

# 第18页：结束页
add_title_slide(prs,
    "感谢各位专家指导！",
    [
        "",
        "敬请批评指正",
        "",
        "",
        "汇报人：蒋灵堉",
        "2026年1月"
    ]
)

# 保存文件
prs.save('糖尿病肾病预测模型开题报告_蒋灵堉.pptx')
print("✅ PPT文件已生成：糖尿病肾病预测模型开题报告_蒋灵堉.pptx")

