#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单的HTML格式转换工具
支持HTML转PDF和PNG两种格式
"""

import os
from pathlib import Path

# 安装所需库
# pip install weasyprint selenium pillow

try:
    from weasyprint import HTML, CSS
    from weasyprint.text.fonts import FontConfiguration
    WEASYPRINT_AVAILABLE = True
except ImportError:
    WEASYPRINT_AVAILABLE = False
    print("❌ 错误: 未安装 weasyprint")
    print("请运行: pip install weasyprint")

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False
    print("⚠️  警告: 未安装 selenium，PNG转换功能将不可用")
    print("可选安装: pip install selenium")


def convert_to_pdf(html_file, pdf_output=None):
    """
    转换为PDF
    
    Args:
        html_file: HTML文件路径
        pdf_output: PDF输出路径（可选）
    """
    if not WEASYPRINT_AVAILABLE:
        print("❌ weasyprint未安装，无法转换为PDF")
        return False
    
    html_path = Path(html_file)
    if not html_path.exists():
        print(f"❌ HTML文件不存在: {html_file}")
        return False
    
    if pdf_output is None:
        pdf_output = html_path.parent / f"{html_path.stem}.pdf"
    else:
        pdf_output = Path(pdf_output)
    
    try:
        print(f"📄 正在转换为PDF: {pdf_output}")
        
        # 配置字体
        font_config = FontConfiguration()
        
        # 读取HTML文件
        html_content = HTML(filename=str(html_path))
        
        # 添加CSS样式以确保PDF输出质量
        css = CSS(string='''
            @page {
                size: A4;
                margin: 20mm;
            }
            body {
                font-family: 'Noto Sans SC', 'SimSun', serif;
            }
            @media print {
                body {
                    print-color-adjust: exact;
                    -webkit-print-color-adjust: exact;
                }
            }
        ''')
        
        # 生成PDF
        html_content.write_pdf(
            str(pdf_output),
            stylesheets=[css],
            font_config=font_config,
            presentational_hints=True
        )
        
        print(f"✅ PDF已导出: {pdf_output}")
        return True
        
    except Exception as e:
        print(f"❌ PDF转换失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def convert_to_png(html_file, png_output=None, width=1920):
    """
    转换为PNG（使用Selenium + Chrome）
    
    Args:
        html_file: HTML文件路径
        png_output: PNG输出路径（可选）
        width: 图片宽度（默认1920）
    """
    if not SELENIUM_AVAILABLE:
        print("❌ selenium未安装，无法转换为PNG")
        print("请运行: pip install selenium")
        return False
    
    html_path = Path(html_file)
    if not html_path.exists():
        print(f"❌ HTML文件不存在: {html_file}")
        return False
    
    if png_output is None:
        png_output = html_path.parent / f"{html_path.stem}.png"
    else:
        png_output = Path(png_output)
    
    try:
        print(f"🖼️  正在转换为PNG: {png_output}")
        
        # 配置Chrome选项
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument(f'--window-size={width},{width}')
        chrome_options.add_argument('--disable-gpu')
        
        # 创建WebDriver
        driver = webdriver.Chrome(options=chrome_options)
        
        try:
            # 加载HTML文件
            file_url = f"file://{html_path}"
            driver.get(file_url)
            
            # 等待页面加载
            import time
            time.sleep(2)
            
            # 自动计算高度
            height = driver.execute_script("return document.body.scrollHeight")
            driver.set_window_size(width, height)
            time.sleep(1)
            
            # 截图
            driver.save_screenshot(str(png_output))
            
            print(f"✅ PNG已导出: {png_output}")
            return True
            
        finally:
            driver.quit()
            
    except Exception as e:
        print(f"❌ PNG转换失败: {e}")
        print("💡 提示: 请确保已安装Chrome浏览器和ChromeDriver")
        print("   安装ChromeDriver: brew install chromedriver (macOS)")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数 - 示例用法"""
    # 设置输入文件路径
    html_file = "/Users/mac/Documents/python/论文-技术路线图/糖尿病肾病预测模型技术路线图.html"
    
    # 如果文件不存在，尝试当前目录下的HTML文件
    if not os.path.exists(html_file):
        # 查找当前目录下的HTML文件
        current_dir = Path(__file__).parent
        html_files = list(current_dir.glob("*.html"))
        if html_files:
            html_file = str(html_files[0])
            print(f"📁 使用找到的HTML文件: {html_file}")
        else:
            print(f"❌ 未找到HTML文件")
            return
    
    print("="*60)
    print("HTML格式转换工具")
    print("="*60)
    print(f"输入文件: {html_file}\n")
    
    # 转换为PDF
    print("【格式1: PDF】")
    convert_to_pdf(html_file)
    print()
    
    # 转换为PNG
    print("【格式2: PNG】")
    convert_to_png(html_file)
    print()
    
    print("="*60)
    print("转换完成！")
    print("="*60)
    
    # 关于Visio的说明
    print("\n💡 关于Visio格式:")
    print("   Visio是专有格式，无法直接转换。建议:")
    print("   1. 将HTML中的SVG图表导出为SVG文件")
    print("   2. 在Visio中打开SVG文件进行编辑")
    print("   3. 或者将PDF导入到Visio中")


if __name__ == '__main__':
    main()
