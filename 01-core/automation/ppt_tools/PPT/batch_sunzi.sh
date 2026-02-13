#!/bin/bash
# 批量转写《孙子兵法》

BASE_DIR="/Users/mac/Downloads/00.孙子兵法【已完结】"
OUTPUT_DIR="./sunzi_complete"
MODEL="small"
LANGUAGE="zh"

mkdir -p "$OUTPUT_DIR"
mkdir -p /tmp/sunzi_raw

echo "============================================================"
echo "  《孙子兵法》批量转写开始"
echo "============================================================"
echo ""

# 查找所有MOV文件（排除IMG开头的照片文件）
find "$BASE_DIR" -name "*.MOV" ! -name "IMG_*" | sort | while read video; do
    filename=$(basename "$video" .MOV)
    output_json="/tmp/sunzi_raw/${filename}.json"
    output_txt="$OUTPUT_DIR/${filename}.txt"
    
    # 如果已存在，跳过
    if [ -f "$output_txt" ]; then
        echo "✓ 已存在: $filename.txt"
        continue
    fi
    
    echo "处理: $filename"
    echo "  文件: $video"
    
    # 运行whisper
    whisper "$video" \
        --model "$MODEL" \
        --language "$LANGUAGE" \
        --output_dir /tmp/sunzi_raw \
        --output_format json \
        --verbose False
    
    # 提取纯文本
    if [ -f "$output_json" ]; then
        # 使用Python提取文本
        python3 << EOF
import json
with open("$output_json", 'r', encoding='utf-8') as f:
    data = json.load(f)
text = ''.join(seg.get('text', '') for seg in data.get('segments', []))
with open("$output_txt", 'w', encoding='utf-8') as f:
    f.write(text)
EOF
        echo "  ✓ 完成: ${filename}.txt"
    else
        echo "  ✗ 失败"
    fi
    
    echo ""
done

echo "============================================================"
echo "  转写完成！"
echo "============================================================"

# 统计结果
txt_count=$(ls "$OUTPUT_DIR"/*.txt 2>/dev/null | wc -l)
echo ""
echo "生成文件数: $txt_count"
echo ""
echo "文件列表:"
ls -la "$OUTPUT_DIR"/*.txt | awk '{print $9, $5}' | while read file size; do
    echo "  $(basename $file): $size bytes"
done
