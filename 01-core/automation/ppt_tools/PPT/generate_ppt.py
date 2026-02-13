from pptx import Presentation
from pptx.util import Pt, Inches
from pptx.enum.shapes import MSO_SHAPE_TYPE

def create_presentation_with_template():
    # -------------------------------------------------------
    # 关键修改 1：这里必须填写您上传到 Cursor 的模板文件名
    # -------------------------------------------------------
    try:
        prs = Presentation("template.pptx") 
        print("成功加载模板文件！")
    except FileNotFoundError:
        print("错误：找不到 'template.pptx'。请确保文件已拖入 Cursor 文件夹并重命名。")
        return

    # -------------------------------------------------------
    # 关键修改 2：删除模板中所有现有幻灯片，只保留母版和版式
    # -------------------------------------------------------
    # 删除所有现有幻灯片，但保留母版样式和版式
    print(f"模板原有幻灯片数量: {len(prs.slides)}")
    # 从后往前删除，避免索引变化问题
    for i in range(len(prs.slides) - 1, -1, -1):
        rId = prs.slides._sldIdLst[i].rId
        prs.part.drop_rel(rId)
        del prs.slides._sldIdLst[i]
    print("已清空模板中的现有幻灯片，保留母版样式")
    
    # 定义一个辅助函数来设置字体
    def set_font(paragraph, font_name="PingFang SC", font_size=None, bold=True):
        """设置段落字体为苹方粗体"""
        try:
            font = paragraph.font
            font.name = font_name
            if font_size:
                font.size = font_size
            font.bold = bold
        except Exception as e:
            print(f"      字体设置警告: {e}")
    
    # 定义一个辅助函数来添加页面
    def add_slide(prs, title_text, bullet_points):
        # 使用模板的版式[3]（节标题）创建新幻灯片，它有标题和正文占位符
        slide_layout = prs.slide_layouts[3]
        slide = prs.slides.add_slide(slide_layout)
        
        # 使用占位符设置标题和正文
        try:
            # 设置标题（使用占位符[0]）
            title = slide.shapes.title
            title.text = title_text
            # 设置标题字体
            title_para = title.text_frame.paragraphs[0]
            set_font(title_para, font_size=Pt(28))  # 标题28号
            print(f"  ✓ 标题已设置: {title_text}")
        except Exception as e:
            print(f"  ⚠ 标题设置失败: {e}")
        
        # 设置正文内容（使用占位符[1]，BODY类型）
        body_shape = None
        try:
            # 查找idx=1的BODY类型占位符
            for shape in slide.placeholders:
                if shape.placeholder_format.idx == 1 and shape.placeholder_format.type == 2:  # BODY类型
                    body_shape = shape
                    break
        except Exception:
            pass
        
        if body_shape:
            try:
                tf = body_shape.text_frame
                tf.clear()  # 清空占位文本
                
                # 添加正文内容
                for point in bullet_points:
                    p = tf.add_paragraph()
                    p.text = point
                    p.space_after = Pt(8)
                    set_font(p, font_size=Pt(14))  # 内容14号
                    if point.strip().startswith("-"):
                        p.level = 1  # 缩进层级
                
                print(f"  ✓ 正文内容已添加 ({len(bullet_points)} 条)")
            except Exception as e:
                print(f"  ✗ 正文内容添加失败: {e}")
                import traceback
                traceback.print_exc()
        else:
            print(f"  ⚠ 警告：页面 '{title_text}' 找不到正文文本框")

    # -------------------------------------------------------
    # 下面是您的内容逻辑 (保持不变)
    # -------------------------------------------------------

    # 1. 封面 (使用模板的版式[6]仅标题创建新封面页)
    print("\n处理封面页...")
    try:
        # 使用模板的版式[6]（仅标题）创建新封面页（保留母版样式）
        cover_slide = prs.slides.add_slide(prs.slide_layouts[6])
        
        # 设置标题
        try:
            title = cover_slide.shapes.title
            title.text = "巴基斯坦服务体系建设阶段性汇报"
            title_para = title.text_frame.paragraphs[0]
            set_font(title_para, font_size=Pt(28))  # 标题28号
            print("  ✓ 封面标题已设置")
            
            # 添加副标题作为第二个段落
            subtitle_para = title.text_frame.add_paragraph()
            subtitle_para.text = "机械革命海外服务部 | 2025.11.20"
            set_font(subtitle_para, font_size=Pt(14))  # 副标题14号
            print("  ✓ 封面副标题已设置")
        except Exception as e:
            print(f"  ⚠ 封面设置失败: {e}")
            import traceback
            traceback.print_exc()
    except Exception as e:
        print(f"  ⚠ 创建封面页时出错: {e}")
        import traceback
        traceback.print_exc()

    # 2. 背景
    print("\n添加内容页...")
    add_slide(prs, "一、项目背景：数据与要求", [
        "1. 销量核心数据:",
        "- 2025年：10万台（已发往巴基斯坦，含1万台高校机）。",
        "- 2026年预估：40万台。",
        "2. HEC 硬性要求:",
        "- 必须尽快提供5大城市覆盖网点。",
        "- 建立服务专线 (Hotline) 及信息系统支持。",
        "3. 备用机储备:",
        "- 伊斯兰堡（国航仓库）：200台。",
        "- 卡拉奇（海尔仓库）：800台。"
    ])

    # 3. 现状
    add_slide(prs, "一、项目背景：现状与挑战", [
        "1. 代理商 (POP) 现状:",
        "- 资源：拥有Lenovo/Dell现成渠道（伊堡/卡拉奇/拉合尔）。",
        "- 挑战：白沙瓦、奎达需新建，且对自营体系有顾虑。",
        "- 策略：利用其资源落地，但需引入竞争机制平衡话语权。",
        "2. 市场与环境:",
        "- 机遇：人口年轻化，电脑需求增长，优质售后是突围抓手。",
        "- 风险：奎达/白沙瓦安全风险高；本地用工维修能力弱。"
    ])

    # 4. 目标
    add_slide(prs, "二、核心目标：自主可控体系", [
        "总战略：建立机械革命'自主可控'的服务体系",
        "1. 短期目标 (伊斯兰堡枢纽):",
        "- 建立呼叫中心、备件库及SLA监控体系。",
        "- 落地SOP、QC/QA、ESD规范。",
        "- 作为对接HEC、高校、政府的唯一窗口。",
        "2. 中期目标:",
        "- 拓展卡拉奇、拉合尔自营能力，逐步减少对外包依赖。"
    ])

    # 5. 选址
    add_slide(prs, "三、阶段进展：现场选址", [
        "首选区域：蓝区 (Blue Area) 或 新蓝区",
        "1. 决策依据 (安全+形象+成本):",
        "- 安全性高：便于安保部署及政府沟通。",
        "- 商业聚集：电子业态集中，利于品牌曝光。",
        "- 长远规划：新蓝区建筑新，未来可升级为分公司办公室。",
        "2. 当前状态:",
        "- 已锁定备选物业，待总部确认优先级后推进谈判。"
    ])

    # 6. 注册
    add_slide(prs, "三、阶段进展：公司注册方案", [
        "选定方案：私人有限公司 (PVT)",
        "1. 方案优势:",
        "- 流程清晰、周期快 (20-40工作日)。",
        "- 成本可控 (相比分公司2-3个月的审批周期更优)。",
        "2. 注册进度:",
        "- 已确认完整流程：PVT注册 -> 税号 -> 银行开户 -> PTA资质。",
        "- 当前状态：正在准备文件，按计划推进中。"
    ])

    # 7. 组织与风控
    add_slide(prs, "三、阶段进展：组织与风控", [
        "1. 组织建设:",
        "- 本地：已聘用1名华人员工 (负责选址/注册/沟通)。",
        "- 外派：国内团队正在办理签证。",
        "2. 风险控制策略:",
        "- 安全：高危区采用'本地伙伴+远程技术'模式。",
        "- 伙伴：引入第二伙伴(MNP)；通过合同将POP转为'执行方'。",
        "- 时间：先签3个月短期合同应付HEC检查，后续优化。"
    ])

    # 8. 资源
    add_slide(prs, "四、资源需求与下一步", [
        "1. 销售协同:",
        "- 需要明确详细的销量分布数据。",
        "- 建议销售协助建立与HEC的深层关系。",
        "2. 资金结算建议:",
        "- 前期模式：实报实销。",
        "- 覆盖范围：房租 + 人力 + 日常运营 + 差旅。",
        "- 预算预估：x万元/月 (待选址确认)。"
    ])

    # 保存
    output_file = "巴基斯坦项目汇报_美化版.pptx"
    prs.save(output_file)
    print(f"成功！文件已生成: {output_file}")

if __name__ == "__main__":
    create_presentation_with_template()
