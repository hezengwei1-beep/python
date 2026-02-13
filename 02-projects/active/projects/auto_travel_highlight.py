#!/usr/bin/env python3
"""
全自动无人机航拍旅行视频剪辑脚本
- 自动分割镜头（画面变化检测）
- 自动筛选精彩片段（去除黑屏/静止/过短片段）
- 自动拼接成合集

用法：
python auto_travel_highlight.py --input video1.mp4 video2.mp4 --output travel_highlight.mp4
"""

import cv2
import numpy as np
import os
import argparse
from moviepy.editor import VideoFileClip, concatenate_videoclips

def shot_boundary_detection(video_path, threshold=0.6, min_len=1.0):
    """
    镜头分割：返回每个镜头的起止帧号
    threshold: 直方图差异阈值，越小越敏感
    min_len: 最短片段时长（秒）
    """
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    prev_hist = None
    boundaries = [0]
    frame_idx = 0
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = frame_count / fps if fps else 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        hist = cv2.calcHist([cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)], [0], None, [256], [0,256])
        hist = cv2.normalize(hist, hist).flatten()
        if prev_hist is not None:
            diff = cv2.compareHist(prev_hist, hist, cv2.HISTCMP_BHATTACHARYYA)
            if diff > threshold:
                # 只保留大于最短时长的片段
                if (frame_idx - boundaries[-1]) / fps >= min_len:
                    boundaries.append(frame_idx)
        prev_hist = hist
        frame_idx += 1
    cap.release()
    # 最后一段
    if boundaries[-1] != frame_count:
        boundaries.append(frame_count)
    return boundaries, fps, duration

def extract_highlight_clips(video_path, boundaries, fps, min_len=1.0, min_brightness=20):
    """
    提取精彩片段（去除黑屏/静止/过短片段）
    min_brightness: 片段平均亮度阈值
    """
    clips = []
    video = VideoFileClip(video_path)
    for i in range(len(boundaries)-1):
        start = boundaries[i] / fps
        end = boundaries[i+1] / fps
        if end - start < min_len:
            continue
        # 检查片段亮度
        try:
            frame = video.get_frame((start + end) / 2)
            brightness = np.mean(frame)
            if brightness < min_brightness:
                continue
        except Exception:
            continue
        clips.append(video.subclip(start, end))
    return clips

def main():
    parser = argparse.ArgumentParser(description="全自动无人机航拍旅行视频剪辑")
    parser.add_argument('--input', nargs='+', required=True, help='输入视频文件（支持多个）')
    parser.add_argument('--output', default='travel_highlight.mp4', help='输出合集文件名')
    parser.add_argument('--threshold', type=float, default=0.6, help='镜头切换灵敏度（默认0.6，越小越敏感）')
    parser.add_argument('--min-len', type=float, default=2.0, help='最短片段时长（秒）')
    parser.add_argument('--max-clips', type=int, default=20, help='最多保留片段数')
    args = parser.parse_args()

    all_clips = []
    for video_path in args.input:
        print(f"\n🎬 处理视频: {video_path}")
        boundaries, fps, duration = shot_boundary_detection(video_path, threshold=args.threshold, min_len=args.min_len)
        print(f"检测到 {len(boundaries)-1} 个镜头片段")
        clips = extract_highlight_clips(video_path, boundaries, fps, min_len=args.min_len)
        print(f"保留 {len(clips)} 个精彩片段")
        all_clips.extend(clips)

    # 只保留前max_clips个片段
    if len(all_clips) > args.max_clips:
        all_clips = all_clips[:args.max_clips]

    if not all_clips:
        print("❌ 未检测到精彩片段，请调整参数或检查视频内容")
        return

    print(f"\n⏳ 正在拼接 {len(all_clips)} 个片段...")
    final = concatenate_videoclips(all_clips, method="compose")
    final.write_videofile(args.output)
    print(f"\n✅ 合集导出完成: {args.output}")

if __name__ == "__main__":
    main()
