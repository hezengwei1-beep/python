#!/usr/bin/env python3
"""
智能视频处理系统
功能包括：
1. 智能镜头检测和分割
2. 自动配乐和音效处理
3. 批量处理和自动化流程
4. 多种输出格式和风格
"""

import cv2
import numpy as np
import os
import argparse
import json
from pathlib import Path
from moviepy.editor import VideoFileClip, AudioFileClip, concatenate_videoclips, CompositeVideoClip
from moviepy.video.fx import resize, speedx
from moviepy.audio.fx import volumex
import random

class SmartVideoProcessor:
    """智能视频处理器"""
    
    def __init__(self, config_file=None):
        """初始化处理器"""
        self.config = self.load_config(config_file)
        self.output_dir = Path("output")
        self.output_dir.mkdir(exist_ok=True)
        
    def load_config(self, config_file):
        """加载配置文件"""
        default_config = {
            "shot_detection": {
                "threshold": 0.6,
                "min_length": 2.0,
                "max_length": 30.0
            },
            "highlight_selection": {
                "min_brightness": 20,
                "max_clips": 20,
                "prefer_motion": True
            },
            "audio": {
                "bgm_volume": 0.8,
                "fade_in": 1.0,
                "fade_out": 1.0
            },
            "output": {
                "resolution": [1920, 1080],
                "fps": 30,
                "codec": "libx264"
            }
        }
        
        if config_file and os.path.exists(config_file):
            with open(config_file, 'r', encoding='utf-8') as f:
                user_config = json.load(f)
                default_config.update(user_config)
        
        return default_config
    
    def detect_shots(self, video_path):
        """智能镜头检测"""
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        prev_hist = None
        boundaries = [0]
        frame_idx = 0
        
        print(f"🎬 分析视频: {video_path}")
        print(f"   总帧数: {frame_count}, FPS: {fps}")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
                
            # 计算直方图
            hist = cv2.calcHist([cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)], [0], None, [256], [0,256])
            hist = cv2.normalize(hist, hist).flatten()
            
            if prev_hist is not None:
                # 计算直方图差异
                diff = cv2.compareHist(prev_hist, hist, cv2.HISTCMP_BHATTACHARYYA)
                
                # 检测镜头切换
                if diff > self.config["shot_detection"]["threshold"]:
                    current_time = frame_idx / fps
                    last_time = boundaries[-1] / fps
                    
                    # 检查片段长度
                    if (current_time - last_time) >= self.config["shot_detection"]["min_length"]:
                        boundaries.append(frame_idx)
            
            prev_hist = hist
            frame_idx += 1
            
            # 进度显示
            if frame_idx % (frame_count // 10) == 0:
                progress = (frame_idx / frame_count) * 100
                print(f"   进度: {progress:.1f}%")
        
        cap.release()
        boundaries.append(frame_count)
        
        print(f"   检测到 {len(boundaries)-1} 个镜头片段")
        return boundaries, fps
    
    def analyze_clip_quality(self, video_path, start_time, end_time):
        """分析片段质量"""
        try:
            clip = VideoFileClip(video_path).subclip(start_time, end_time)
            
            # 计算平均亮度
            frame = clip.get_frame((start_time + end_time) / 2)
            brightness = np.mean(frame)
            
            # 计算运动量（简单版本）
            motion_score = 0
            if end_time - start_time > 1:
                frame1 = clip.get_frame(start_time + 0.5)
                frame2 = clip.get_frame(end_time - 0.5)
                diff = np.mean(np.abs(frame1.astype(float) - frame2.astype(float)))
                motion_score = diff
            
            clip.close()
            
            return {
                "brightness": brightness,
                "motion": motion_score,
                "duration": end_time - start_time,
                "quality_score": brightness * 0.7 + motion_score * 0.3
            }
        except Exception as e:
            print(f"   分析片段质量失败: {e}")
            return {"brightness": 0, "motion": 0, "duration": 0, "quality_score": 0}
    
    def select_highlights(self, video_path, boundaries, fps):
        """智能选择精彩片段"""
        highlights = []
        
        print("🎯 选择精彩片段...")
        
        for i in range(len(boundaries)-1):
            start_time = boundaries[i] / fps
            end_time = boundaries[i+1] / fps
            
            # 分析片段质量
            quality = self.analyze_clip_quality(video_path, start_time, end_time)
            
            # 过滤条件
            if (quality["brightness"] >= self.config["highlight_selection"]["min_brightness"] and
                quality["duration"] >= self.config["shot_detection"]["min_length"] and
                quality["duration"] <= self.config["shot_detection"]["max_length"]):
                
                highlights.append({
                    "start": start_time,
                    "end": end_time,
                    "quality": quality["quality_score"]
                })
        
        # 按质量排序
        highlights.sort(key=lambda x: x["quality"], reverse=True)
        
        # 限制片段数量
        max_clips = self.config["highlight_selection"]["max_clips"]
        highlights = highlights[:max_clips]
        
        print(f"   选择了 {len(highlights)} 个精彩片段")
        return highlights
    
    def create_highlight_video(self, video_path, highlights, output_path):
        """创建精彩合集视频"""
        if not highlights:
            print("❌ 没有找到精彩片段")
            return False
        
        print("🎞️ 创建精彩合集...")
        
        clips = []
        video = VideoFileClip(video_path)
        
        for highlight in highlights:
            clip = video.subclip(highlight["start"], highlight["end"])
            clips.append(clip)
        
        # 拼接视频
        final_video = concatenate_videoclips(clips, method="compose")
        
        # 调整分辨率
        target_resolution = self.config["output"]["resolution"]
        if final_video.size != tuple(target_resolution):
            final_video = final_video.resize(target_resolution)
        
        # 导出视频
        final_video.write_videofile(
            output_path,
            fps=self.config["output"]["fps"],
            codec=self.config["output"]["codec"]
        )
        
        # 清理资源
        for clip in clips:
            clip.close()
        final_video.close()
        video.close()
        
        print(f"✅ 精彩合集已保存: {output_path}")
        return True
    
    def add_background_music(self, video_path, music_path, output_path):
        """添加背景音乐"""
        print("🎵 添加背景音乐...")
        
        video = VideoFileClip(video_path)
        music = AudioFileClip(music_path)
        
        # 调整音乐音量
        music = music.volumex(self.config["audio"]["bgm_volume"])
        
        # 处理音乐长度
        if music.duration < video.duration:
            # 循环音乐
            loops_needed = int(video.duration / music.duration) + 1
            music = music.loop(duration=video.duration)
        else:
            # 裁剪音乐
            music = music.subclip(0, video.duration)
        
        # 添加淡入淡出
        if self.config["audio"]["fade_in"] > 0:
            music = music.fadein(self.config["audio"]["fade_in"])
        if self.config["audio"]["fade_out"] > 0:
            music = music.fadeout(self.config["audio"]["fade_out"])
        
        # 合成视频
        final_video = video.set_audio(music)
        final_video.write_videofile(output_path)
        
        video.close()
        music.close()
        final_video.close()
        
        print(f"✅ 配乐完成: {output_path}")
        return True
    
    def process_video(self, video_path, music_path=None, output_name=None):
        """处理单个视频"""
        video_path = Path(video_path)
        if not video_path.exists():
            print(f"❌ 视频文件不存在: {video_path}")
            return False
        
        # 生成输出文件名
        if not output_name:
            output_name = f"{video_path.stem}_highlight"
        
        # 检测镜头
        boundaries, fps = self.detect_shots(str(video_path))
        
        # 选择精彩片段
        highlights = self.select_highlights(str(video_path), boundaries, fps)
        
        # 创建精彩合集
        highlight_path = self.output_dir / f"{output_name}.mp4"
        if not self.create_highlight_video(str(video_path), highlights, str(highlight_path)):
            return False
        
        # 添加背景音乐
        if music_path and os.path.exists(music_path):
            final_path = self.output_dir / f"{output_name}_with_bgm.mp4"
            self.add_background_music(str(highlight_path), music_path, str(final_path))
            return str(final_path)
        else:
            return str(highlight_path)
    
    def batch_process(self, video_dir, music_path=None):
        """批量处理视频"""
        video_dir = Path(video_dir)
        if not video_dir.exists():
            print(f"❌ 视频目录不存在: {video_dir}")
            return
        
        video_files = list(video_dir.glob("*.mp4")) + list(video_dir.glob("*.MP4"))
        
        if not video_files:
            print("❌ 目录中没有找到视频文件")
            return
        
        print(f"🎬 批量处理 {len(video_files)} 个视频文件...")
        
        results = []
        for i, video_file in enumerate(video_files, 1):
            print(f"\n[{i}/{len(video_files)}] 处理: {video_file.name}")
            result = self.process_video(str(video_file), music_path)
            if result:
                results.append(result)
        
        print(f"\n🎉 批量处理完成！共处理 {len(results)} 个视频")
        for result in results:
            print(f"   ✅ {result}")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="智能视频处理系统")
    parser.add_argument("--input", "-i", help="输入视频文件或目录")
    parser.add_argument("--music", "-m", help="背景音乐文件")
    parser.add_argument("--output", "-o", help="输出文件名")
    parser.add_argument("--config", "-c", help="配置文件路径")
    parser.add_argument("--batch", action="store_true", help="批量处理模式")
    
    args = parser.parse_args()
    
    # 创建处理器
    processor = SmartVideoProcessor(args.config)
    
    if args.batch or os.path.isdir(args.input):
        # 批量处理
        processor.batch_process(args.input, args.music)
    else:
        # 单文件处理
        result = processor.process_video(args.input, args.music, args.output)
        if result:
            print(f"\n🎉 处理完成: {result}")

if __name__ == "__main__":
    main()
