#!/bin/bash
# 批量处理《孙子兵法》- 修复版

BASE_DIR="/Users/mac/Downloads/00.孙子兵法【已完结】"
OUTPUT_DIR="./sunzi_complete"
RAW_DIR="/tmp/sunzi_raw"

mkdir -p "$OUTPUT_DIR" "$RAW_DIR"

echo "============================================================"
echo "  《孙子兵法》批量转写"
echo "============================================================"

# 使用Python来遍历文件
python3 << 'PYEOF'
import subprocess
import json
import os
import glob
from pathlib import Path

BASE_DIR = "/Users/mac/Downloads/00.孙子兵法【已完结】"
OUTPUT_DIR = "./sunzi_complete"
RAW_DIR = "/tmp/sunzi_raw"

Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
Path(RAW_DIR).mkdir(parents=True, exist_ok=True)

# 获取所有视频
videos = []
for p in Path(BASE_DIR).rglob("*.MOV"):
    if not p.name.startswith("IMG_"):
        videos.append(str(p))

videos.sort()
total = len(videos)
current = 0

print(f"共 {total} 个视频\n")

for video in videos:
    filename = Path(video).stem
    txt_file = f"{OUTPUT_DIR}/{filename}.txt"
    json_file = f"{RAW_DIR}/{filename}.json"
    
    # 跳过已处理的
    if os.path.exists(txt_file):
        print(f"[✓] {filename}")
        continue
    
    current += 1
    print(f"[{current}/{total}] 处理: {filename}")
    
    # 运行whisper
    cmd = [
        "whisper", video,
        "--model", "small",
        "--language", "zh",
        "--output_dir", RAW_DIR,
        "--output_format", "json"
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    # 提取文本
    if os.path.exists(json_file):
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        text = ''.join(seg.get('text', '') for seg in data.get('segments', []))
        with open(txt_file, 'w', encoding='utf-8') as f:
            f.write(text)
        print(f"  ✓ {len(text)}字")

print("\n============================================================")
print("  完成!")
print("============================================================")

# 统计
txt_files = glob.glob(f"{OUTPUT_DIR}/*.txt")
print(f"\n生成文件: {len(txt_files)} 个")

total_chars = 0
for f in txt_files[:5]:
    with open(f, 'r', encoding='utf-8') as fp:
        chars = len(fp.read())
        total_chars += chars
        print(f"  {Path(f).stem}: {chars}字")

if len(txt_files) > 5:
    print(f"  ... 还有 {len(txt_files) - 5} 个文件")

print(f"\n总字数: {total_chars:,}")
PYEOF
