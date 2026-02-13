#!/usr/bin/env python3
"""高效批量处理《孙子兵法》"""

import subprocess
import json
import os
from pathlib import Path
import glob

BASE_DIR = "/Users/mac/Downloads/00.孙子兵法【已完结】"
OUTPUT_DIR = "./sunzi_complete"
RAW_DIR = "/tmp/sunzi_raw"

Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
Path(RAW_DIR).mkdir(parents=True, exist_ok=True)

def get_video_files():
    """获取所有视频文件"""
    videos = []
    for path in Path(BASE_DIR).rglob("*.MOV"):
        if not path.name.startswith("IMG_"):
            videos.append(str(path))
    return sorted(videos)

def process_video(video_path: str) -> bool:
    """处理单个视频"""
    filename = Path(video_path).stem
    json_path = os.path.join(RAW_DIR, f"{filename}.json")
    txt_path = os.path.join(OUTPUT_DIR, f"{filename}.txt")
    
    # 检查是否已处理
    if os.path.exists(txt_path):
        return True
    
    print(f"处理: {filename}")
    
    # 运行whisper
    cmd = [
        "whisper", video_path,
        "--model", "small",
        "--language", "zh",
        "--output_dir", RAW_DIR,
        "--output_format", "json"
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode == 0:
        # 提取文本
        if os.path.exists(json_path):
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            text = ''.join(seg.get('text', '') for seg in data.get('segments', []))
            
            with open(txt_path, 'w', encoding='utf-8') as f:
                f.write(text)
            
            print(f"  ✓ {filename}.txt ({len(text)}字)")
            return True
    
    print(f"  ✗ 失败")
    return False

def main():
    videos = get_video_files()
    
    print("=" * 60)
    print(f"  《孙子兵法》批量转写")
    print(f"  共 {len(videos)} 个视频")
    print("=" * 60)
    
    success = 0
    failed = 0
    
    for i, video in enumerate(videos, 1):
        print(f"\n[{i}/{len(videos)}]", end=" ")
        if process_video(video):
            success += 1
        else:
            failed += 1
    
    print("\n" + "=" * 60)
    print(f"  完成: {success} 成功, {failed} 失败")
    print("=" * 60)
    
    # 统计输出
    txt_files = glob.glob(f"{OUTPUT_DIR}/*.txt")
    print(f"\n生成文件: {len(txt_files)} 个")
    
    total_chars = 0
    for f in txt_files[:10]:
        with open(f, 'r', encoding='utf-8') as fp:
            chars = len(fp.read())
            total_chars += chars
            print(f"  {Path(f).stem}: {chars}字")
    
    if len(txt_files) > 10:
        print(f"  ... 还有 {len(txt_files) - 10} 个文件")
    
    print(f"\n总字数: {total_chars:,} 字")

if __name__ == "__main__":
    main()
