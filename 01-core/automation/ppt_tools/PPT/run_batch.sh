#!/bin/bash
# 逐个处理《孙子兵法》视频

BASE_DIR="/Users/mac/Downloads/00.孙子兵法【已完结】"
OUTPUT_DIR="./sunzi_complete"
RAW_DIR="/tmp/sunzi_raw"

mkdir -p "$OUTPUT_DIR" "$RAW_DIR"

# 获取所有视频（排除IMG开头的）
videos=$(find "$BASE_DIR" -name "*.MOV" ! -name "IMG_*" | sort)

total=$(echo "$videos" | wc -l)
current=0

echo "============================================================"
echo "  《孙子兵法》批量转写"
echo "  共 $total 个视频"
echo "============================================================"

for video in $videos; do
    filename=$(basename "$video" .MOV)
    txt_file="$OUTPUT_DIR/${filename}.txt"
    
    # 跳过已处理的
    if [ -f "$txt_file" ]; then
        echo "[$(($current+1))/$total] ✓ $filename (已存在)"
        continue
    fi
    
    current=$(($current+1))
    echo "[$current/$total] 处理: $filename"
    
    # 运行whisper
    whisper "$video" \
        --model small \
        --language zh \
        --output_dir "$RAW_DIR" \
        --output_format json \
        --verbose False
    
    # 提取文本
    json_file="$RAW_DIR/${filename}.json"
    if [ -f "$json_file" ]; then
        python3 -c "
import json
with open('$json_file', 'r', encoding='utf-8') as f:
    data = json.load(f)
text = ''.join(seg.get('text', '') for seg in data.get('segments', []))
with open('$txt_file', 'w', encoding='utf-8') as f:
    f.write(text)
print('  ✓ $(($(wc -c < $txt_file)/2)) 字')
"
    fi
done

echo ""
echo "============================================================"
echo "  完成!"
echo "============================================================"

# 统计
count=$(ls "$OUTPUT_DIR"/*.txt 2>/dev/null | wc -l)
echo "生成文件: $count 个"
ls -la "$OUTPUT_DIR"/*.txt | awk '{sum+=$5; print "  " $9, $5 "bytes"} END {print "\n总大小:", sum "bytes"}'
