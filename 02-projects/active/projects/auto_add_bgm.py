#!/usr/bin/env python3
"""
自动为视频添加背景音乐
用法：
python auto_add_bgm.py --video input.mp4 --music music.mp3 --output output.mp4
"""
import argparse
import os
from moviepy.editor import VideoFileClip, AudioFileClip

def add_bgm_to_video(video_path, music_path, output_path, music_volume=0.8):
    video = VideoFileClip(video_path)
    music = AudioFileClip(music_path).volumex(music_volume)
    
    # 如果音乐比视频短，则循环；如果长则裁剪
    if music.duration < video.duration:
        n_loops = int(video.duration // music.duration) + 1
        music = music.fx(lambda clip: clip.loop(duration=video.duration))
    else:
        music = music.subclip(0, video.duration)
    
    # 如果视频本身有音频，可混合（此处只用BGM）
    final = video.set_audio(music)
    final.write_videofile(output_path)
    video.close()
    music.close()
    final.close()
    print(f"✅ 已为 {video_path} 添加配乐，输出: {output_path}")

def main():
    parser = argparse.ArgumentParser(description="自动为视频添加背景音乐")
    parser.add_argument('--video', required=True, help='输入视频文件')
    parser.add_argument('--music', required=True, help='背景音乐文件')
    parser.add_argument('--output', help='输出文件名（可选）')
    parser.add_argument('--volume', type=float, default=0.8, help='音乐音量（0~1，默认0.8）')
    args = parser.parse_args()

    output = args.output or os.path.splitext(args.video)[0] + '_with_bgm.mp4'
    add_bgm_to_video(args.video, args.music, output, music_volume=args.volume)

if __name__ == "__main__":
    main()

