"""
简单视频处理器
演示基本的视频处理操作
"""

import os
import sys

def check_dependencies():
    """检查并安装必要的依赖"""
    try:
        import moviepy
        print("✅ MoviePy 已安装")
        return True
    except ImportError:
        print("❌ MoviePy 未安装")
        print("请运行以下命令安装:")
        print("pip install moviepy")
        return False

def simple_video_operations():
    """简单的视频操作示例"""
    if not check_dependencies():
        return
    
    try:
        from moviepy.editor import VideoFileClip, AudioFileClip
        
        print("🎬 简单视频处理示例")
        print("=" * 40)
        
        # 示例：创建一个简单的视频信息查看器
        def show_video_info(video_path):
            """显示视频信息"""
            if not os.path.exists(video_path):
                print(f"❌ 文件不存在: {video_path}")
                return
            
            try:
                clip = VideoFileClip(video_path)
                print(f"📹 视频信息:")
                print(f"   文件: {video_path}")
                print(f"   时长: {clip.duration:.2f}秒")
                print(f"   分辨率: {clip.size}")
                print(f"   FPS: {clip.fps}")
                print(f"   音频: {'有' if clip.audio else '无'}")
                clip.close()
            except Exception as e:
                print(f"❌ 读取视频失败: {e}")
        
        # 示例：简单的视频裁剪
        def trim_video_simple(input_path, output_path, start_time=0, end_time=None):
            """简单视频裁剪"""
            if not os.path.exists(input_path):
                print(f"❌ 输入文件不存在: {input_path}")
                return False
            
            try:
                clip = VideoFileClip(input_path)
                
                if end_time is None:
                    end_time = clip.duration
                
                trimmed = clip.subclip(start_time, end_time)
                trimmed.write_videofile(output_path)
                
                clip.close()
                trimmed.close()
                
                print(f"✅ 视频裁剪完成: {output_path}")
                return True
            except Exception as e:
                print(f"❌ 视频裁剪失败: {e}")
                return False
        
        # 示例：调整视频尺寸
        def resize_video_simple(input_path, output_path, width=640, height=480):
            """简单视频尺寸调整"""
            if not os.path.exists(input_path):
                print(f"❌ 输入文件不存在: {input_path}")
                return False
            
            try:
                clip = VideoFileClip(input_path)
                resized = clip.resize((width, height))
                resized.write_videofile(output_path)
                
                clip.close()
                resized.close()
                
                print(f"✅ 视频尺寸调整完成: {output_path}")
                return True
            except Exception as e:
                print(f"❌ 视频尺寸调整失败: {e}")
                return False
        
        # 示例：提取音频
        def extract_audio_simple(video_path, audio_path):
            """提取视频中的音频"""
            if not os.path.exists(video_path):
                print(f"❌ 视频文件不存在: {video_path}")
                return False
            
            try:
                clip = VideoFileClip(video_path)
                
                if clip.audio is None:
                    print("❌ 视频没有音频轨道")
                    clip.close()
                    return False
                
                audio = clip.audio
                audio.write_audiofile(audio_path)
                
                clip.close()
                audio.close()
                
                print(f"✅ 音频提取完成: {audio_path}")
                return True
            except Exception as e:
                print(f"❌ 音频提取失败: {e}")
                return False
        
        # 演示函数
        print("可用的视频处理功能:")
        print("1. show_video_info(video_path) - 显示视频信息")
        print("2. trim_video_simple(input, output, start, end) - 裁剪视频")
        print("3. resize_video_simple(input, output, width, height) - 调整尺寸")
        print("4. extract_audio_simple(video, audio) - 提取音频")
        print()
        
        # 交互式演示
        video_file = input("请输入视频文件路径 (或按回车跳过): ").strip()
        
        if video_file:
            if os.path.exists(video_file):
                print(f"\n📹 分析视频: {video_file}")
                show_video_info(video_file)
                
                print("\n请选择操作:")
                print("1. 裁剪视频")
                print("2. 调整尺寸")
                print("3. 提取音频")
                print("0. 退出")
                
                choice = input("\n请输入选择 (0-3): ").strip()
                
                if choice == "1":
                    start = float(input("开始时间 (秒): ") or "0")
                    end = input("结束时间 (秒，留空为视频结尾): ").strip()
                    end = float(end) if end else None
                    output = input("输出文件名: ") or "trimmed_video.mp4"
                    trim_video_simple(video_file, output, start, end)
                
                elif choice == "2":
                    width = int(input("新宽度 (默认640): ") or "640")
                    height = int(input("新高度 (默认480): ") or "480")
                    output = input("输出文件名: ") or "resized_video.mp4"
                    resize_video_simple(video_file, output, width, height)
                
                elif choice == "3":
                    output = input("音频输出文件名: ") or "extracted_audio.mp3"
                    extract_audio_simple(video_file, output)
                
                elif choice == "0":
                    print("退出程序")
                
                else:
                    print("无效选择")
            else:
                print(f"❌ 文件不存在: {video_file}")
        else:
            print("跳过文件处理，显示功能说明")
            
    except Exception as e:
        print(f"❌ 程序运行错误: {e}")

def create_sample_video():
    """创建一个示例视频（如果可能）"""
    try:
        import numpy as np
        from moviepy.editor import VideoClip
        
        print("🎬 创建示例视频...")
        
        # 创建一个简单的彩色视频
        def make_frame(t):
            """创建帧"""
            # 创建一个随时间变化的彩色帧
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            
            # 红色分量随时间变化
            frame[:, :, 0] = int(128 + 127 * np.sin(t))
            # 绿色分量
            frame[:, :, 1] = int(128 + 127 * np.sin(t + 2*np.pi/3))
            # 蓝色分量
            frame[:, :, 2] = int(128 + 127 * np.sin(t + 4*np.pi/3))
            
            return frame
        
        # 创建3秒的视频
        clip = VideoClip(make_frame, duration=3)
        clip.write_videofile("sample_video.mp4", fps=24)
        clip.close()
        
        print("✅ 示例视频创建完成: sample_video.mp4")
        return True
        
    except Exception as e:
        print(f"❌ 创建示例视频失败: {e}")
        return False

if __name__ == "__main__":
    print("🎬 简单视频处理器")
    print("=" * 50)
    
    # 检查依赖
    if not check_dependencies():
        print("\n请先安装依赖:")
        print("pip install moviepy numpy")
        sys.exit(1)
    
    # 运行视频处理示例
    simple_video_operations()
    
    # 询问是否创建示例视频
    print("\n" + "=" * 50)
    create_sample = input("是否创建示例视频用于测试？(y/n): ").strip().lower()
    if create_sample == 'y':
        create_sample_video()
    
    print("\n🎉 程序结束！")
