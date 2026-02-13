#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI Agent Landscape PPT生成工具
基于联想AI Agent架构图样式创建PPT
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE


class AILandscapePPTGenerator:
    """AI Agent Landscape PPT生成器"""

    # 颜色定义
    COLORS = {
        'dark_purple': RGBColor(75, 56, 97),      # 深紫色 - 主标题背景
        'medium_purple': RGBColor(102, 87, 122),  # 中紫色 - 列标题
        'light_purple': RGBColor(147, 131, 165),  # 浅紫色 - 子标题
        'ai_blue': RGBColor(66, 103, 178),        # AI标签蓝色
        'tag_gray': RGBColor(128, 128, 128),      # 普通标签灰色
        'white': RGBColor(255, 255, 255),         # 白色
        'black': RGBColor(0, 0, 0),               # 黑色
        'light_gray': RGBColor(240, 240, 240),    # 浅灰背景
        'border_gray': RGBColor(200, 200, 200),   # 边框灰色
    }

    def __init__(self, width=13.333, height=7.5):
        """
        初始化PPT生成器
        Args:
            width: 幻灯片宽度（英寸），默认16:9比例
            height: 幻灯片高度（英寸）
        """
        self.prs = Presentation()
        self.prs.slide_width = Inches(width)
        self.prs.slide_height = Inches(height)
        self.width = width
        self.height = height

    def add_blank_slide(self):
        """添加空白幻灯片"""
        blank_layout = self.prs.slide_layouts[6]  # 空白布局
        return self.prs.slides.add_slide(blank_layout)

    def add_shape_with_text(self, slide, left, top, width, height,
                           text, fill_color=None, font_size=10,
                           font_color=None, bold=False, shape_type=MSO_SHAPE.ROUNDED_RECTANGLE):
        """
        添加带文本的形状
        """
        shape = slide.shapes.add_shape(shape_type,
                                       Inches(left), Inches(top),
                                       Inches(width), Inches(height))

        # 设置填充颜色
        if fill_color:
            shape.fill.solid()
            shape.fill.fore_color.rgb = fill_color
        else:
            shape.fill.background()

        # 设置边框
        shape.line.color.rgb = self.COLORS['border_gray']
        shape.line.width = Pt(0.5)

        # 添加文本
        tf = shape.text_frame
        tf.word_wrap = True
        tf.auto_size = None

        p = tf.paragraphs[0]
        p.text = text
        p.alignment = PP_ALIGN.CENTER
        p.font.size = Pt(font_size)
        p.font.bold = bold
        if font_color:
            p.font.color.rgb = font_color
        else:
            p.font.color.rgb = self.COLORS['black']

        # 垂直居中
        tf.paragraphs[0].space_before = Pt(0)
        tf.paragraphs[0].space_after = Pt(0)

        return shape

    def add_ai_tag(self, slide, left, top, text, is_ai=True, tag_id=None):
        """
        添加AI标签（圆形标识+文本框）
        Args:
            is_ai: True为+AI蓝色标签，False为普通灰色标签
            tag_id: 标签ID（如F, G, A, B等）
        """
        tag_height = 0.28
        tag_width = 1.1
        circle_size = 0.25

        # 添加圆形标识
        if tag_id or is_ai:
            circle = slide.shapes.add_shape(
                MSO_SHAPE.OVAL,
                Inches(left), Inches(top + 0.02),
                Inches(circle_size), Inches(circle_size)
            )
            circle.fill.solid()

            if is_ai and not tag_id:
                circle.fill.fore_color.rgb = self.COLORS['ai_blue']
                circle_text = "+AI"
            else:
                circle.fill.fore_color.rgb = self.COLORS['tag_gray'] if not is_ai else self.COLORS['ai_blue']
                circle_text = tag_id if tag_id else "+AI"

            circle.line.fill.background()

            # 圆形内文字
            tf = circle.text_frame
            p = tf.paragraphs[0]
            p.text = circle_text
            p.alignment = PP_ALIGN.CENTER
            p.font.size = Pt(6)
            p.font.bold = True
            p.font.color.rgb = self.COLORS['white']

            text_left = left + circle_size + 0.02
        else:
            text_left = left

        # 添加文本框
        text_box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(text_left), Inches(top),
            Inches(tag_width), Inches(tag_height)
        )
        text_box.fill.solid()
        text_box.fill.fore_color.rgb = self.COLORS['light_gray']
        text_box.line.color.rgb = self.COLORS['border_gray']
        text_box.line.width = Pt(0.5)

        tf = text_box.text_frame
        p = tf.paragraphs[0]
        p.text = text
        p.alignment = PP_ALIGN.CENTER
        p.font.size = Pt(7)
        p.font.color.rgb = self.COLORS['black']

        return text_box

    def create_ai_landscape_slide(self, title="Our AI Agent Landscape", data=None):
        """
        创建AI Agent Landscape页面
        Args:
            title: 页面标题
            data: 数据字典，包含各区域的内容
        """
        slide = self.add_blank_slide()

        # 添加标题
        title_shape = self.add_shape_with_text(
            slide, 0.5, 0.3, 12.3, 0.5,
            title,
            fill_color=None,
            font_size=24,
            font_color=self.COLORS['dark_purple'],
            bold=True,
            shape_type=MSO_SHAPE.RECTANGLE
        )
        title_shape.fill.background()
        title_shape.line.fill.background()

        # 定义列配置
        columns = [
            {"name": "Self-Prevention", "subtitle": "Machines fix machines", "width": 1.4},
            {"name": "Self-Help", "subtitle": "Users help themselves", "width": 1.4},
            {"name": "Bot Help", "subtitle": "Bots do the jobs", "width": 1.4},
            {"name": "Agent Help", "subtitle": "Live agent do the jobs", "width": 1.5},
            {"name": "Field Service", "subtitle": "Engineer support", "width": 1.3},
            {"name": "Supply chain", "subtitle": "Back-End support", "width": 1.5},
        ]

        # 绘制列标题（连接的箭头形状）
        col_start_x = 2.0
        col_y = 0.9
        col_height = 0.35

        for i, col in enumerate(columns):
            x = col_start_x + sum(c["width"] for c in columns[:i])

            # 列标题框
            self.add_shape_with_text(
                slide, x, col_y, col["width"], col_height,
                col["name"],
                fill_color=self.COLORS['medium_purple'],
                font_size=9,
                font_color=self.COLORS['white'],
                bold=True
            )

            # 子标题
            subtitle_shape = self.add_shape_with_text(
                slide, x, col_y + col_height, col["width"], 0.25,
                col["subtitle"],
                fill_color=None,
                font_size=7,
                font_color=self.COLORS['black']
            )
            subtitle_shape.fill.background()
            subtitle_shape.line.fill.background()

        # 行标题
        row_labels = [
            {"name": "Engagement\nChannel", "y": 0.9, "height": 0.6},
            {"name": "Service\nDelivery", "y": 1.55, "height": 2.2},
            {"name": "Operation\nManagement", "y": 3.85, "height": 1.4},
        ]

        for row in row_labels:
            self.add_shape_with_text(
                slide, 0.5, row["y"], 1.3, row["height"],
                row["name"],
                fill_color=self.COLORS['dark_purple'],
                font_size=11,
                font_color=self.COLORS['white'],
                bold=True
            )

        # 使用默认数据或自定义数据
        if data is None:
            data = self._get_default_data()

        # 绘制Service Delivery区域的标签
        self._draw_service_delivery(slide, data.get("service_delivery", {}))

        # 绘制Operation Management区域
        self._draw_operation_management(slide, data.get("operation_management", {}))

        # 绘制Enablement区域
        self._draw_enablement(slide, data.get("enablement", {}))

        # 添加页脚
        self._add_footer(slide, "2026 Lenovo Internal. All rights reserved.")

        return slide

    def _get_default_data(self):
        """获取默认数据（基于图片内容）"""
        return {
            "service_delivery": {
                "self_prevention": [
                    {"text": "Vantage", "tag_id": "F"},
                    {"text": "Smart Support", "is_ai": True},
                ],
                "self_help": [
                    {"text": "Web support", "is_ai": True},
                    {"text": "Self-Repair", "tag_id": "G"},
                    {"text": "Community AI", "is_ai": True},
                ],
                "bot_help": [
                    {"text": "LLM Chat-Bot", "tag_id": "A"},
                    {"text": "Email Bot", "tag_id": "C1"},
                    {"text": "IVR Bot / IVA", "tag_id": "C2"},
                ],
                "agent_help": [
                    {"text": "MSD Copilot", "tag_id": "B"},
                    {"text": "Voice AI / NBA", "tag_id": "D"},
                    {"text": "PoP Validation", "is_ai": True},
                    {"text": "Smart Dispatch", "is_ai": True},
                ],
                "field_service": [
                    {"text": "Anti-Fraud", "is_ai": True},
                    {"text": "Resolve App", "is_ai": True},
                ],
                "supply_chain": [
                    {"text": "R&R&R agent", "is_ai": True},
                    {"text": "Parts planning", "is_ai": True},
                    {"text": "Smart calculation\nengine", "is_ai": True},
                    {"text": "Network\noptimization", "is_ai": True},
                    {"text": "AOI repair", "is_ai": True},
                    {"text": "Depot parts\ndemand prediction", "is_ai": True},
                ],
            },
            "operation_management": {
                "biz_front_end": [
                    {"text": "AI Contract\nExtract", "is_ai": True},
                    {"text": "PSC-RRRWO\nagent", "is_ai": True},
                    {"text": "CEC Billing\nValidation", "is_ai": True},
                    {"text": "GTAP L2\nBot", "is_ai": True},
                    {"text": "AI anti-WTY abuse\nplatform", "is_ai": True},
                    {"text": "Polygon\nautomation", "is_ai": True},
                    {"text": "EMEA CX\nRCA", "is_ai": True},
                ],
                "biz_back_end": [
                    {"text": "Logi agent", "is_ai": True},
                    {"text": "Logistic live interception\nplatform", "is_ai": True},
                    {"text": "Logistic AI\nBilling Val.", "is_ai": True},
                    {"text": "EMEA AI smart inbox assistant", "is_ai": True},
                ],
            },
            "enablement": [
                {"text": "AI PD", "tag_id": "E1"},
                {"text": "UKM", "tag_id": "E2"},
                {"text": "AI FRU Finder", "is_ai": True},
                {"text": "PD (AI) Eval", "is_ai": True},
                {"text": "Chat BI", "is_ai": True},
                {"text": "AI Chart", "is_ai": True},
            ],
        }

    def _draw_service_delivery(self, slide, data):
        """绘制Service Delivery区域"""
        base_y = 1.7
        col_configs = [
            ("self_prevention", 2.0),
            ("self_help", 3.4),
            ("bot_help", 4.8),
            ("agent_help", 6.2),
            ("field_service", 7.7),
            ("supply_chain", 9.0),
        ]

        for col_key, base_x in col_configs:
            items = data.get(col_key, [])
            for i, item in enumerate(items):
                y = base_y + i * 0.35
                self.add_ai_tag(
                    slide, base_x, y,
                    item.get("text", ""),
                    is_ai=item.get("is_ai", False),
                    tag_id=item.get("tag_id")
                )

        # 添加 Agentic Intelligent Resolver (AIR) 标注
        air_shape = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(6.0), Inches(3.45),
            Inches(2.5), Inches(0.25)
        )
        air_shape.fill.background()
        air_shape.line.color.rgb = self.COLORS['border_gray']
        air_shape.line.width = Pt(1)
        air_shape.line.dash_style = 3  # 虚线

        tf = air_shape.text_frame
        p = tf.paragraphs[0]
        p.text = "Agentic Intelligent Resolver (AIR)"
        p.alignment = PP_ALIGN.CENTER
        p.font.size = Pt(8)
        p.font.color.rgb = self.COLORS['tag_gray']

    def _draw_operation_management(self, slide, data):
        """绘制Operation Management区域"""
        # Biz Front End 标题
        self.add_shape_with_text(
            slide, 2.0, 3.85, 5.5, 0.3,
            "Biz Front End",
            fill_color=self.COLORS['light_gray'],
            font_size=10,
            font_color=self.COLORS['dark_purple'],
            bold=True
        )

        # Biz Front End 内容
        front_end_items = data.get("biz_front_end", [])
        base_x = 2.0
        base_y = 4.2
        for i, item in enumerate(front_end_items):
            x = base_x + (i % 4) * 1.4
            y = base_y + (i // 4) * 0.35
            self.add_ai_tag(
                slide, x, y,
                item.get("text", ""),
                is_ai=item.get("is_ai", False),
                tag_id=item.get("tag_id")
            )

        # Biz Back End 标题
        self.add_shape_with_text(
            slide, 7.7, 3.85, 4.8, 0.3,
            "Biz Back End",
            fill_color=self.COLORS['light_gray'],
            font_size=10,
            font_color=self.COLORS['dark_purple'],
            bold=True
        )

        # Biz Back End 内容
        back_end_items = data.get("biz_back_end", [])
        base_x = 7.7
        base_y = 4.2
        for i, item in enumerate(back_end_items):
            x = base_x + (i % 2) * 1.5
            y = base_y + (i // 2) * 0.35
            self.add_ai_tag(
                slide, x, y,
                item.get("text", ""),
                is_ai=item.get("is_ai", False),
                tag_id=item.get("tag_id")
            )

    def _draw_enablement(self, slide, data):
        """绘制Enablement区域"""
        # Enablement 标题
        self.add_shape_with_text(
            slide, 2.0, 5.3, 10.5, 0.3,
            "Enablement",
            fill_color=self.COLORS['light_gray'],
            font_size=10,
            font_color=self.COLORS['dark_purple'],
            bold=True
        )

        # Enablement 内容
        base_x = 2.0
        base_y = 5.65
        for i, item in enumerate(data):
            x = base_x + i * 1.5
            self.add_ai_tag(
                slide, x, base_y,
                item.get("text", ""),
                is_ai=item.get("is_ai", False),
                tag_id=item.get("tag_id")
            )

    def _add_footer(self, slide, text):
        """添加页脚"""
        footer = slide.shapes.add_textbox(
            Inches(0.5), Inches(self.height - 0.4),
            Inches(4), Inches(0.3)
        )
        tf = footer.text_frame
        p = tf.paragraphs[0]
        p.text = text
        p.font.size = Pt(8)
        p.font.color.rgb = self.COLORS['tag_gray']

    def save(self, filename):
        """保存PPT文件"""
        self.prs.save(filename)
        print(f"PPT已保存: {filename}")
        return filename


def main():
    """主函数 - 演示用法"""
    generator = AILandscapePPTGenerator()

    # 创建AI Landscape页面（使用默认数据）
    generator.create_ai_landscape_slide()

    # 保存文件
    output_path = "/Users/mac/Documents/python/PPT/AI_Agent_Landscape.pptx"
    generator.save(output_path)

    print(f"\n使用示例:")
    print("=" * 50)
    print("""
# 基础用法
from ai_landscape_ppt_generator import AILandscapePPTGenerator

generator = AILandscapePPTGenerator()
generator.create_ai_landscape_slide(title="My AI Agent Landscape")
generator.save("output.pptx")

# 自定义数据
custom_data = {
    "service_delivery": {
        "self_prevention": [
            {"text": "Tool A", "is_ai": True},
            {"text": "Tool B", "tag_id": "X"},
        ],
        # ... 其他列
    },
    "operation_management": {
        "biz_front_end": [...],
        "biz_back_end": [...],
    },
    "enablement": [...],
}
generator.create_ai_landscape_slide(data=custom_data)
""")


if __name__ == "__main__":
    main()
