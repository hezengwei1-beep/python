"""
视频编辑器项目
使用Python进行基本的视频剪辑操作
"""

import os
import sys
from typing import List, Tuple, Optional
import argparse

try:
    from moviepy.editor import VideoFileClip, AudioFileClip, concatenate_videoclips, CompositeVideoClip
    from moviepy.video.fx import resize, crop, speedx
    from moviepy.audio.fx import volumex
except ImportError:
    print("请先安装 moviepy: pip install moviepy")
    sys.exit(1)


class VideoEditor:
    """视频编辑器类"""
    
    def __init__(self, input_path: str):
        """
        初始化视频编辑器
        
        Args:
            input_path: 输入视频文件路径
        """
        self.input_path = input_path
        self.video = None
        self.output_path = None
        
    def load_video(self) -> bool:
        """
        加载视频文件
        
        Returns:
            bool: 是否成功加载
        """
        try:
            self.video = VideoFileClip(self.input_path)
            print(f"✅ 成功加载视频: {self.input_path}")
            print(f"   时长: {self.video.duration:.2f}秒")
            print(f"   分辨率: {self.video.size}")
            print(f"   FPS: {self.video.fps}")
            return True
        except Exception as e:
            print(f"❌ 加载视频失败: {e}")
            return False
    
    def trim_video(self, start_time: float, end_time: float, output_path: str) -> bool:
        """
        裁剪视频
        
        Args:
            start_time: 开始时间（秒）
            end_time: 结束时间（秒）
            output_path: 输出文件路径
            
        Returns:
            bool: 是否成功裁剪
        """
        if not self.video:
            print("❌ 请先加载视频")
            return False
            
        try:
            trimmed_video = self.video.subclip(start_time, end_time)
            trimmed_video.write_videofile(output_path)
            print(f"✅ 视频裁剪完成: {output_path}")
            return True
        except Exception as e:
            print(f"❌ 视频裁剪失败: {e}")
            return False
    
    def resize_video(self, width: int, height: int, output_path: str) -> bool:
        """
        调整视频尺寸
        
        Args:
            width: 新宽度
            height: 新高度
            output_path: 输出文件路径
            
        Returns:
            bool: 是否成功调整
        """
        if not self.video:
            print("❌ 请先加载视频")
            return False
            
        try:
            resized_video = self.video.resize((width, height))
            resized_video.write_videofile(output_path)
            print(f"✅ 视频尺寸调整完成: {output_path}")
            return True
        except Exception as e:
            print(f"❌ 视频尺寸调整失败: {e}")
            return False
    
    def change_speed(self, speed_factor: float, output_path: str) -> bool:
        """
        改变视频播放速度
        
        Args:
            speed_factor: 速度倍数（>1加速，<1减速）
            output_path: 输出文件路径
            
        Returns:
            bool: 是否成功调整
        """
        if not self.video:
            print("❌ 请先加载视频")
            return False
            
        try:
            speed_video = self.video.speedx(speed_factor)
            speed_video.write_videofile(output_path)
            print(f"✅ 视频速度调整完成: {output_path}")
            return True
        except Exception as e:
            print(f"❌ 视频速度调整失败: {e}")
            return False
    
    def add_audio(self, audio_path: str, output_path: str, volume: float = 1.0) -> bool:
        """
        为视频添加音频
        
        Args:
            audio_path: 音频文件路径
            output_path: 输出文件路径
            volume: 音频音量
            
        Returns:
            bool: 是否成功添加
        """
        if not self.video:
            print("❌ 请先加载视频")
            return False
            
        try:
            audio = AudioFileClip(audio_path)
            if volume != 1.0:
                audio = audio.volumex(volume)
            
            # 如果音频比视频长，裁剪音频
            if audio.duration > self.video.duration:
                audio = audio.subclip(0, self.video.duration)
            
            final_video = self.video.set_audio(audio)
            final_video.write_videofile(output_path)
            print(f"✅ 音频添加完成: {output_path}")
            return True
        except Exception as e:
            print(f"❌ 音频添加失败: {e}")
            return False
    
    def concatenate_videos(self, video_paths: List[str], output_path: str) -> bool:
        """
        合并多个视频
        
        Args:
            video_paths: 视频文件路径列表
            output_path: 输出文件路径
            
        Returns:
            bool: 是否成功合并
        """
        try:
            clips = []
            for path in video_paths:
                clip = VideoFileClip(path)
                clips.append(clip)
            
            final_video = concatenate_videoclips(clips)
            final_video.write_videofile(output_path)
            print(f"✅ 视频合并完成: {output_path}")
            return True
        except Exception as e:
            print(f"❌ 视频合并失败: {e}")
            return False
    
    def extract_audio(self, output_path: str) -> bool:
        """
        提取视频中的音频
        
        Args:
            output_path: 输出音频文件路径
            
        Returns:
            bool: 是否成功提取
        """
        if not self.video:
            print("❌ 请先加载视频")
            return False
            
        try:
            audio = self.video.audio
            audio.write_audiofile(output_path)
            print(f"✅ 音频提取完成: {output_path}")
            return True
        except Exception as e:
            print(f"❌ 音频提取失败: {e}")
            return False
    
    def close(self):
        """关闭视频文件"""
        if self.video:
            self.video.close()


def main():
    """主函数 - 命令行界面"""
    parser = argparse.ArgumentParser(description="Python视频编辑器")
    parser.add_argument("input", help="输入视频文件路径")
    parser.add_argument("--output", "-o", help="输出文件路径")
    parser.add_argument("--trim", nargs=2, type=float, metavar=("START", "END"), 
                       help="裁剪视频 (开始时间 结束时间)")
    parser.add_argument("--resize", nargs=2, type=int, metavar=("WIDTH", "HEIGHT"),
                       help="调整视频尺寸")
    parser.add_argument("--speed", type=float, help="调整播放速度")
    parser.add_argument("--audio", help="添加音频文件")
    parser.add_argument("--extract-audio", help="提取音频到指定文件")
    
    args = parser.parse_args()
    
    # 创建视频编辑器
    editor = VideoEditor(args.input)
    
    if not editor.load_video():
        return
    
    try:
        # 根据参数执行相应操作
        if args.trim:
            start, end = args.trim
            output = args.output or f"trimmed_{os.path.basename(args.input)}"
            editor.trim_video(start, end, output)
        
        elif args.resize:
            width, height = args.resize
            output = args.output or f"resized_{os.path.basename(args.input)}"
            editor.resize_video(width, height, output)
        
        elif args.speed:
            output = args.output or f"speed_{os.path.basename(args.input)}"
            editor.change_speed(args.speed, output)
        
        elif args.audio:
            output = args.output or f"with_audio_{os.path.basename(args.input)}"
            editor.add_audio(args.audio, output)
        
        elif args.extract_audio:
            editor.extract_audio(args.extract_audio)
        
        else:
            print("请指定要执行的操作，使用 --help 查看帮助")
    
    finally:
        editor.close()


if __name__ == "__main__":
    # 如果没有命令行参数，运行交互式界面
    if len(sys.argv) == 1:
        print("🎬 Python视频编辑器")
        print("=" * 50)
        
        # 示例用法
        print("示例用法:")
        print("1. 裁剪视频: python video_editor.py input.mp4 --trim 10 30 --output trimmed.mp4")
        print("2. 调整尺寸: python video_editor.py input.mp4 --resize 1280 720 --output resized.mp4")
        print("3. 调整速度: python video_editor.py input.mp4 --speed 2.0 --output fast.mp4")
        print("4. 添加音频: python video_editor.py input.mp4 --audio music.mp3 --output with_audio.mp4")
        print("5. 提取音频: python video_editor.py input.mp4 --extract-audio audio.mp3")
        print()
        
        # 交互式界面
        input_file = input("请输入视频文件路径: ").strip()
        if not input_file:
            print("未输入文件路径，退出程序")
            sys.exit(0)
        
        if not os.path.exists(input_file):
            print(f"文件不存在: {input_file}")
            sys.exit(1)
        
        editor = VideoEditor(input_file)
        if not editor.load_video():
            sys.exit(1)
        
        try:
            print("\n请选择操作:")
            print("1. 裁剪视频")
            print("2. 调整尺寸")
            print("3. 调整速度")
            print("4. 添加音频")
            print("5. 提取音频")
            print("0. 退出")
            
            choice = input("\n请输入选择 (0-5): ").strip()
            
            if choice == "1":
                start = float(input("开始时间 (秒): "))
                end = float(input("结束时间 (秒): "))
                output = input("输出文件名: ") or f"trimmed_{os.path.basename(input_file)}"
                editor.trim_video(start, end, output)
            
            elif choice == "2":
                width = int(input("新宽度: "))
                height = int(input("新高度: "))
                output = input("输出文件名: ") or f"resized_{os.path.basename(input_file)}"
                editor.resize_video(width, height, output)
            
            elif choice == "3":
                speed = float(input("速度倍数 (1.0=正常, 2.0=2倍速): "))
                output = input("输出文件名: ") or f"speed_{os.path.basename(input_file)}"
                editor.change_speed(speed, output)
            
            elif choice == "4":
                audio_file = input("音频文件路径: ")
                output = input("输出文件名: ") or f"with_audio_{os.path.basename(input_file)}"
                editor.add_audio(audio_file, output)
            
            elif choice == "5":
                output = input("音频输出文件名: ") or "extracted_audio.mp3"
                editor.extract_audio(output)
            
            elif choice == "0":
                print("退出程序")
            
            else:
                print("无效选择")
        
        finally:
            editor.close()
    else:
        main()
