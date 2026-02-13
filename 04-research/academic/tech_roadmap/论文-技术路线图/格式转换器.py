#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HTML格式转换工具
支持将HTML文件转换为PDF、PNG、SVG等多种格式
"""

import os
import sys
from pathlib import Path

try:
    from weasyprint import HTML, CSS
    from weasyprint.text.fonts import FontConfiguration
except ImportError:
    print("❌ 错误: 未安装 weasyprint")
    print("请运行: pip install weasyprint")
    sys.exit(1)

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False
    print("⚠️  警告: 未安装 selenium，PNG转换功能将不可用")
    print("可选安装: pip install selenium")

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False


class HTMLConverter:
    """HTML格式转换器"""
    
    def __init__(self, html_file_path):
        """
        初始化转换器
        
        Args:
            html_file_path: HTML文件路径
        """
        self.html_file = Path(html_file_path)
        if not self.html_file.exists():
            raise FileNotFoundError(f"HTML文件不存在: {html_file_path}")
        
        self.html_file = self.html_file.resolve()
        self.output_dir = self.html_file.parent
        
    def to_pdf(self, output_path=None, dpi=300):
        """
        将HTML转换为PDF
        
        Args:
            output_path: 输出PDF路径，如果为None则自动生成
            dpi: 输出分辨率（默认300）
        
        Returns:
            输出文件路径
        """
        if output_path is None:
            output_path = self.output_dir / f"{self.html_file.stem}.pdf"
        else:
            output_path = Path(output_path)
        
        print(f"📄 正在转换为PDF: {output_path}")
        
        try:
            # 配置字体
            font_config = FontConfiguration()
            
            # 读取HTML文件
            html_content = HTML(filename=str(self.html_file))
            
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
                str(output_path),
                stylesheets=[css],
                font_config=font_config,
                presentational_hints=True
            )
            
            print(f"✅ PDF已导出: {output_path}")
            return str(output_path)
            
        except Exception as e:
            print(f"❌ PDF转换失败: {e}")
            raise
    
    def to_png(self, output_path=None, width=1920, height=None):
        """
        将HTML转换为PNG图片（使用selenium + Chrome）
        
        Args:
            output_path: 输出PNG路径，如果为None则自动生成
            width: 图片宽度（默认1920）
            height: 图片高度（如果为None则自动计算）
        
        Returns:
            输出文件路径
        """
        if not SELENIUM_AVAILABLE:
            raise ImportError("需要安装selenium: pip install selenium")
        
        if output_path is None:
            output_path = self.output_dir / f"{self.html_file.stem}.png"
        else:
            output_path = Path(output_path)
        
        print(f"🖼️  正在转换为PNG: {output_path}")
        
        try:
            # 配置Chrome选项
            chrome_options = Options()
            chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument(f'--window-size={width},{height or width}')
            chrome_options.add_argument('--disable-gpu')
            
            # 创建WebDriver
            driver = webdriver.Chrome(options=chrome_options)
            
            try:
                # 加载HTML文件
                file_url = f"file://{self.html_file}"
                driver.get(file_url)
                
                # 等待页面加载
                import time
                time.sleep(2)
                
                # 如果未指定高度，自动计算
                if height is None:
                    height = driver.execute_script("return document.body.scrollHeight")
                    driver.set_window_size(width, height)
                    time.sleep(1)
                
                # 截图
                driver.save_screenshot(str(output_path))
                
                print(f"✅ PNG已导出: {output_path}")
                return str(output_path)
                
            finally:
                driver.quit()
                
        except Exception as e:
            print(f"❌ PNG转换失败: {e}")
            print("提示: 请确保已安装Chrome浏览器和ChromeDriver")
            raise
    
    def to_svg(self, output_path=None):
        """
        将HTML转换为SVG（通过PDF转SVG，或使用其他方法）
        注意: 这是一个简化版本，实际可能需要更复杂的处理
        
        Args:
            output_path: 输出SVG路径，如果为None则自动生成
        
        Returns:
            输出文件路径
        """
        if output_path is None:
            output_path = self.output_dir / f"{self.html_file.stem}.svg"
        else:
            output_path = Path(output_path)
        
        print(f"📐 正在转换为SVG: {output_path}")
        print("⚠️  注意: SVG转换可能需要手动处理HTML中的SVG元素")
        
        # 读取HTML内容
        with open(self.html_file, 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        # 尝试提取SVG内容（如果HTML中包含SVG）
        import re
        svg_pattern = r'<svg[^>]*>.*?</svg>'
        svg_matches = re.findall(svg_pattern, html_content, re.DOTALL | re.IGNORECASE)
        
        if svg_matches:
            # 如果找到SVG，保存第一个
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(svg_matches[0])
            print(f"✅ SVG已导出: {output_path}")
            return str(output_path)
        else:
            print("⚠️  未在HTML中找到SVG元素")
            print("💡 提示: 可以将PDF导入到Inkscape等工具中转换为SVG")
            return None
    
    def convert_all(self, formats=['pdf', 'png'], **kwargs):
        """
        转换为多种格式
        
        Args:
            formats: 要转换的格式列表，可选: ['pdf', 'png', 'svg']
            **kwargs: 传递给各个转换方法的参数
        
        Returns:
            转换结果字典
        """
        results = {}
        
        if 'pdf' in formats:
            try:
                results['pdf'] = self.to_pdf(**kwargs.get('pdf', {}))
            except Exception as e:
                results['pdf'] = f"错误: {e}"
        
        if 'png' in formats:
            try:
                results['png'] = self.to_png(**kwargs.get('png', {}))
            except Exception as e:
                results['png'] = f"错误: {e}"
        
        if 'svg' in formats:
            try:
                results['svg'] = self.to_svg(**kwargs.get('svg', {}))
            except Exception as e:
                results['svg'] = f"错误: {e}"
        
        return results


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='HTML格式转换工具 - 支持PDF、PNG、SVG等多种格式',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  # 转换为PDF
  python 格式转换器.py input.html --format pdf
  
  # 转换为PNG
  python 格式转换器.py input.html --format png
  
  # 转换为所有格式
  python 格式转换器.py input.html --format all
  
  # 指定输出路径
  python 格式转换器.py input.html --format pdf --output output.pdf
        """
    )
    
    parser.add_argument(
        'input_file',
        help='输入的HTML文件路径'
    )
    
    parser.add_argument(
        '--format', '-f',
        choices=['pdf', 'png', 'svg', 'all'],
        default='pdf',
        help='要转换的格式 (默认: pdf)'
    )
    
    parser.add_argument(
        '--output', '-o',
        help='输出文件路径（可选，默认自动生成）'
    )
    
    parser.add_argument(
        '--dpi',
        type=int,
        default=300,
        help='PDF/PNG输出分辨率 (默认: 300)'
    )
    
    parser.add_argument(
        '--width',
        type=int,
        default=1920,
        help='PNG输出宽度 (默认: 1920)'
    )
    
    args = parser.parse_args()
    
    try:
        # 创建转换器
        converter = HTMLConverter(args.input_file)
        
        # 确定要转换的格式
        if args.format == 'all':
            formats = ['pdf', 'png', 'svg']
        else:
            formats = [args.format]
        
        # 准备参数
        kwargs = {
            'pdf': {'dpi': args.dpi},
            'png': {'width': args.width},
            'svg': {}
        }
        
        if args.output:
            # 如果指定了输出路径，只转换第一个格式
            if args.format == 'pdf':
                converter.to_pdf(output_path=args.output, dpi=args.dpi)
            elif args.format == 'png':
                converter.to_png(output_path=args.output, width=args.width)
            elif args.format == 'svg':
                converter.to_svg(output_path=args.output)
        else:
            # 转换所有指定格式
            results = converter.convert_all(formats=formats, **kwargs)
            
            # 打印结果
            print("\n" + "="*50)
            print("转换完成！")
            print("="*50)
            for fmt, result in results.items():
                if isinstance(result, str) and result.startswith("错误"):
                    print(f"❌ {fmt.upper()}: {result}")
                else:
                    print(f"✅ {fmt.upper()}: {result}")
    
    except Exception as e:
        print(f"❌ 转换失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
