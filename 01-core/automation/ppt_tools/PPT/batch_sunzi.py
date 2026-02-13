#!/usr/bin/env python3
"""
批量处理《孙子兵法》所有视频文件
"""

import os
import subprocess
from pathlib import Path
import json

BASE_DIR = "/Users/mac/Downloads/00.孙子兵法【已完结】"
OUTPUT_DIR = "./sunzi_complete"

def get_video_files():
    """获取所有MOV视频文件"""
    videos = []
    for root, dirs, files in os.walk(BASE_DIR):
        for file in sorted(files):
            if file.endswith('.MOV'):
                full_path = os.path.join(root, file)
                videos.append(full_path)
    return videos

def process_video(video_path: str) -> bool:
    """处理单个视频"""
    print(f"\n处理: {os.path.basename(video_path)}")
    
    output_json = "/tmp/" + Path(video_path).stem + ".json"
    
    # 检查是否已处理
    if os.path.exists(output_json):
        print(f"  ✓ 已存在，跳过")
        return True
    
    # 运行whisper
    cmd = [
        "whisper", video_path,
        "--model", "small",
        "--language", "zh",
        "--output_dir", "/tmp",
        "--output_format", "json"
    ]
    
    print(f"  转写中...")
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode == 0:
        print(f"  ✓ 转写完成")
        return True
    else:
        print(f"  ✗ 转写失败: {result.stderr[:100]}")
        return False

def main():
    print("=" * 60)
    print("  《孙子兵法》完整转写")
    print("=" * 60)
    
    Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
    
    videos = get_video_files()
    print(f"\n找到 {len(videos)} 个视频文件")
    
    # 统计目录
    chapters = {}
    for video in videos:
        chapter = os.path.basename(os.path.dirname(video))
        if chapter not in chapters:
            chapters[chapter] = []
        chapters[chapter].append(os.path.basename(video))
    
    for chapter, files in sorted(chapters.items()):
        print(f"\n{chapter}: {len(files)}个视频")
    
    print("\n" + "-" * 60)
    
    success = 0
    failed = 0
    
    for video in videos:
        if process_video(video):
            success += 1
        else:
            failed += 1
    
    print("\n" + "=" * 60)
    print(f"  完成: {success} 成功, {failed} 失败")
    print("=" * 60)
    
    # 汇总
    print("\n处理完成的文件:")
    for f in os.listdir("/tmp"):
        if f.endswith('.json') and not f.endswith('_processed.json'):
            print(f"  ✓ {f}")

if __name__ == "__main__":
    main()
