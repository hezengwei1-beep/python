#!/usr/bin/env python3
"""
处理《孙子兵法》视频并生成转写文本
"""

import json
import os
from pathlib import Path

def process_sunzi_video(json_path: str, output_dir: str = "./sunzi_output"):
    """处理孙子兵法视频转写"""

    Path(output_dir).mkdir(parents=True, exist_ok=True)

    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    filename = Path(json_path).stem

    # 提取纯文本
    full_text = ""
    for seg in data.get('segments', []):
        full_text += seg.get('text', '')

    # 保存纯文本
    txt_file = os.path.join(output_dir, f"{filename}.txt")
    with open(txt_file, 'w', encoding='utf-8') as f:
        f.write(full_text)
    print(f"✓ 纯文本: {txt_file}")

    # 保存带时间戳版本
    timestamp_file = os.path.join(output_dir, f"{filename}_timestamps.txt")
    duration = data.get('duration') or 0
    with open(timestamp_file, 'w', encoding='utf-8') as f:
        f.write(f"# {filename}\n")
        f.write(f"语言: {data.get('language')}\n")
        f.write(f"时长: {duration:.1f}秒\n")
        f.write(f"片段数: {len(data.get('segments', []))}\n")
        f.write("\n" + "=" * 60 + "\n\n")

        for seg in data.get('segments', []):
            start = format_time(seg.get('start', 0))
            end = format_time(seg.get('end', 0))
            text = seg.get('text', '')
            f.write(f"[{start} --> {end}] {text}\n")

    print(f"✓ 带时间戳: {timestamp_file}")

    # 保存JSON
    json_out = os.path.join(output_dir, f"{filename}_processed.json")
    with open(json_out, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"✓ JSON: {json_out}")

    # 统计信息
    duration = data.get('duration') or 0
    print(f"\n{'=' * 60}")
    print("统计信息")
    print('=' * 60)
    print(f"  文件: {filename}")
    print(f"  语言: {data.get('language')}")
    print(f"  时长: {duration:.1f}秒 ({duration/60:.1f}分钟)")
    print(f"  片段数: {len(data.get('segments', []))}")
    print(f"  文本长度: {len(full_text)}字符")
    print(f"  字数: {len(full_text)}字")

    return full_text

def format_time(seconds: float) -> str:
    """格式化时间"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)

    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"

if __name__ == "__main__":
    json_path = "/tmp/1存亡之道 上.json"

    if os.path.exists(json_path):
        print(f"处理文件: {json_path}")
        text = process_sunzi_video(json_path, "./sunzi_output")

        print(f"\n{'=' * 60}")
        print("内容预览（前500字）：")
        print('=' * 60)
        print(text[:500] + "...")
    else:
        print(f"文件不存在: {json_path}")
