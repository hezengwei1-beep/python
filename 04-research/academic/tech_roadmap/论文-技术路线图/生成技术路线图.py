#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
根据开题报告生成糖尿病肾病预测模型技术路线图
"""

from docx import Document
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import re

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei', 'STHeiti', 'PingFang SC', 'Heiti TC']
plt.rcParams['axes.unicode_minus'] = False

def read_docx(file_path):
    """读取Word文档内容"""
    doc = Document(file_path)
    content = []
    for para in doc.paragraphs:
        if para.text.strip():
            content.append(para.text.strip())
    return '\n'.join(content)

def extract_technical_route(content):
    """从文档内容中提取技术路线信息"""
    # 根据文档内容，定义详细的技术路线
    route = {
        '数据准备': {
            '步骤': [
                'NHANES 2017-2018\n数据获取',
                '数据清洗与\n质量检查',
                '缺失值处理\n(多重插补)',
                '异常值检测\n与处理'
            ],
            '描述': '基于NHANES人群数据，进行严格的数据预处理'
        },
        '特征工程': {
            '步骤': [
                '候选变量\n收集整理',
                'LASSO回归\n特征筛选',
                '10折交叉验证\n选择λ',
                '临床意义\n复核'
            ],
            '描述': '通过LASSO回归精选变量，构建高质量特征集'
        },
        '模型构建': {
            '步骤': [
                '9种算法\n模型对比',
                '模型训练\n与调参',
                '10折交叉\n验证',
                '避免数据\n泄漏'
            ],
            '描述': '构建多种机器学习模型并进行对比'
        },
        '模型评估': {
            '步骤': [
                '独立测试集\n评估(30%)',
                'ROC曲线\n与AUC',
                '校准曲线\n与DCA',
                '多指标评价\n(准确度等)'
            ],
            '描述': '从多角度进行模型性能评估和临床价值分析'
        },
        '模型解释': {
            '步骤': [
                'SHAP值\n分析',
                '特征重要性\n可视化',
                '部分依赖图\n(PDP)',
                '列线图\n构建'
            ],
            '描述': '深入解释模型预测机制，增强临床接受度'
        }
    }
    return route

def create_technical_route_diagram(route_data, output_path='技术路线图.png'):
    """创建技术路线图"""
    fig, ax = plt.subplots(1, 1, figsize=(20, 12))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 13)
    ax.axis('off')
    
    # 定义颜色方案（使用渐变色系）
    colors = {
        '数据准备': '#3498DB',      # 蓝色
        '特征工程': '#2ECC71',      # 绿色
        '模型构建': '#E74C3C',      # 红色
        '模型评估': '#F39C12',      # 橙色
        '模型解释': '#9B59B6'       # 紫色
    }
    
    # 阶段名称和位置
    stages = list(route_data.keys())
    num_stages = len(stages)
    stage_width = 8.5 / num_stages
    start_x = 0.75
    
    stage_positions = []
    for i in range(num_stages):
        x = start_x + i * stage_width + stage_width / 2
        stage_positions.append((x, 11))
    
    # 绘制阶段标题框和步骤
    max_steps = max(len(route_data[stage]['步骤']) for stage in stages)
    
    for i, (stage, pos) in enumerate(zip(stages, stage_positions)):
        color = colors.get(stage, '#95A5A6')
        
        # 绘制主标题框
        title_box = FancyBboxPatch(
            (pos[0]-0.55, pos[1]-0.4), 1.1, 0.8,
            boxstyle="round,pad=0.1",
            linewidth=2.5,
            edgecolor=color,
            facecolor=color,
            alpha=0.25,
            zorder=2
        )
        ax.add_patch(title_box)
        ax.text(pos[0], pos[1], stage, 
                ha='center', va='center', 
                fontsize=16, fontweight='bold', color=color)
        
        # 绘制步骤框
        steps = route_data[stage]['步骤']
        step_height = 1.15
        step_start_y = pos[1] - 1.6
        
        for j, step in enumerate(steps):
            step_y = step_start_y - j * step_height
            step_box = FancyBboxPatch(
                (pos[0]-0.5, step_y-0.45), 1.0, 0.9,
                boxstyle="round,pad=0.05",
                linewidth=1.8,
                edgecolor=color,
                facecolor='white',
                alpha=0.95,
                zorder=1
            )
            ax.add_patch(step_box)
            ax.text(pos[0], step_y, step, 
                    ha='center', va='center', 
                    fontsize=10.5, color='#2C3E50',
                    weight='normal')
        
        # 绘制箭头（连接各阶段）
        if i < len(stages) - 1:
            next_pos = stage_positions[i+1]
            arrow = FancyArrowPatch(
                (pos[0]+0.55, pos[1]-0.4),
                (next_pos[0]-0.55, next_pos[1]-0.4),
                arrowstyle='->',
                mutation_scale=25,
                linewidth=2.5,
                color='#34495E',
                zorder=3,
                alpha=0.8
            )
            ax.add_patch(arrow)
    
    # 添加标题
    title_text = '糖尿病肾病(DKD)预测模型技术路线图'
    ax.text(5, 12.4, title_text, 
            ha='center', va='center', 
            fontsize=22, fontweight='bold', color='#2C3E50')
    
    # 添加副标题
    subtitle = '基于NHANES 2017-2018人群数据 | 机器学习方法'
    ax.text(5, 11.8, subtitle, 
            ha='center', va='center', 
            fontsize=13, style='italic', color='#7F8C8D')
    
    # 添加模型算法说明框
    model_box = FancyBboxPatch(
        (1, 0.3), 8, 0.5,
        boxstyle="round,pad=0.1",
        linewidth=1.5,
        edgecolor='#BDC3C7',
        facecolor='#ECF0F1',
        alpha=0.8,
        zorder=1
    )
    ax.add_patch(model_box)
    model_text = '模型算法：Logistic回归 | 随机森林 | XGBoost | LightGBM | AdaBoost | 高斯朴素贝叶斯 | KNN | SVM | MLP'
    ax.text(5, 0.55, model_text,
            ha='center', va='center', 
            fontsize=10, color='#34495E')
    
    # 添加底部说明
    description = '通过严谨的数据预处理、LASSO特征筛选和多模型对比，最终产出一个经过验证的DKD风险预测模型，\n并从多角度进行模型解释和性能评估，形成清晰的技术路线图'
    ax.text(5, 1.1, description,
            ha='center', va='center', 
            fontsize=11, style='italic', color='#7F8C8D',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='#FFFFFF', alpha=0.9, edgecolor='#BDC3C7'))
    
    # 添加网格背景
    ax.add_patch(mpatches.Rectangle((0, 0), 10, 13, 
                                     facecolor='#FAFAFA', 
                                     edgecolor='none', 
                                     zorder=0))
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white', edgecolor='none')
    print(f"技术路线图已保存至: {output_path}")
    return output_path

def main():
    """主函数"""
    docx_path = '硕士开题报告-蒋灵堉.docx'
    output_path = '技术路线图.png'
    
    try:
        # 读取Word文档
        print("正在读取Word文档...")
        content = read_docx(docx_path)
        print(f"文档读取成功，共 {len(content)} 个字符")
        
        # 提取技术路线信息
        print("正在提取技术路线信息...")
        route_data = extract_technical_route(content)
        print(f"识别到 {len(route_data)} 个技术阶段")
        for stage in route_data:
            print(f"  - {stage}: {len(route_data[stage]['步骤'])} 个步骤")
        
        # 生成技术路线图
        print("正在生成技术路线图...")
        create_technical_route_diagram(route_data, output_path)
        
        print("\n✓ 技术路线图生成完成！")
        print(f"✓ 输出文件: {output_path}")
        
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()
