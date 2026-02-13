#!/usr/bin/env python3
"""
视频编辑环境设置脚本
自动安装视频处理所需的依赖
"""

import subprocess
import sys
import os

def run_command(command, description):
    """运行命令并显示结果"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, 
                              capture_output=True, text=True)
        print(f"✅ {description} 成功")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} 失败: {e}")
        print(f"错误输出: {e.stderr}")
        return False

def check_python_version():
    """检查Python版本"""
    version = sys.version_info
    print(f"🐍 Python版本: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 7):
        print("❌ 需要Python 3.7或更高版本")
        return False
    
    print("✅ Python版本符合要求")
    return True

def install_dependencies():
    """安装视频处理依赖"""
    dependencies = [
        "moviepy==1.0.3",
        "opencv-python==4.8.1.78", 
        "numpy==1.24.3",
        "Pillow==10.1.0"
    ]
    
    print("📦 安装视频处理依赖...")
    
    for dep in dependencies:
        if not run_command(f"pip install {dep}", f"安装 {dep}"):
            return False
    
    return True

def test_installation():
    """测试安装是否成功"""
    print("🧪 测试安装...")
    
    test_code = """
import sys
try:
    import moviepy
    print("✅ MoviePy 导入成功")
except ImportError as e:
    print(f"❌ MoviePy 导入失败: {e}")
    sys.exit(1)

try:
    import cv2
    print("✅ OpenCV 导入成功")
except ImportError as e:
    print(f"❌ OpenCV 导入失败: {e}")
    sys.exit(1)

try:
    import numpy as np
    print("✅ NumPy 导入成功")
except ImportError as e:
    print(f"❌ NumPy 导入失败: {e}")
    sys.exit(1)

try:
    from PIL import Image
    print("✅ Pillow 导入成功")
except ImportError as e:
    print(f"❌ Pillow 导入失败: {e}")
    sys.exit(1)

print("🎉 所有依赖安装成功！")
"""
    
    try:
        result = subprocess.run([sys.executable, "-c", test_code], 
                              capture_output=True, text=True)
        print(result.stdout)
        if result.returncode == 0:
            return True
        else:
            print(result.stderr)
            return False
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

def create_sample_script():
    """创建示例脚本"""
    sample_code = '''#!/usr/bin/env python3
"""
视频处理示例脚本
"""

from moviepy.editor import VideoFileClip
import os

def main():
    print("🎬 视频处理示例")
    print("=" * 30)
    
    # 检查是否有视频文件
    video_files = [f for f in os.listdir('.') if f.endswith(('.mp4', '.avi', '.mov', '.mkv'))]
    
    if video_files:
        print(f"找到视频文件: {video_files[0]}")
        video_path = video_files[0]
        
        try:
            clip = VideoFileClip(video_path)
            print(f"📹 视频信息:")
            print(f"   时长: {clip.duration:.2f}秒")
            print(f"   分辨率: {clip.size}")
            print(f"   FPS: {clip.fps}")
            print(f"   音频: {'有' if clip.audio else '无'}")
            clip.close()
            
            print("\\n✅ 视频处理环境设置完成！")
            print("现在可以运行 video_editor.py 或 simple_video_processor.py")
            
        except Exception as e:
            print(f"❌ 读取视频失败: {e}")
    else:
        print("未找到视频文件，但环境已设置完成")
        print("请将视频文件放在当前目录，然后重新运行此脚本")

if __name__ == "__main__":
    main()
'''
    
    with open("test_video_environment.py", "w", encoding="utf-8") as f:
        f.write(sample_code)
    
    print("✅ 创建测试脚本: test_video_environment.py")

def main():
    """主函数"""
    print("🎬 视频编辑环境设置")
    print("=" * 50)
    
    # 检查Python版本
    if not check_python_version():
        sys.exit(1)
    
    # 安装依赖
    if not install_dependencies():
        print("❌ 依赖安装失败")
        sys.exit(1)
    
    # 测试安装
    if not test_installation():
        print("❌ 安装测试失败")
        sys.exit(1)
    
    # 创建示例脚本
    create_sample_script()
    
    print("\n🎉 视频编辑环境设置完成！")
    print("\n下一步:")
    print("1. 运行: python test_video_environment.py")
    print("2. 运行: python simple_video_processor.py")
    print("3. 运行: python video_editor.py")
    print("\n更多信息请查看 VIDEO_EDITING_GUIDE.md")

if __name__ == "__main__":
    main()
