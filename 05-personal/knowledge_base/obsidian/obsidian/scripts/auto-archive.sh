#!/bin/bash

# Logseq 自动归档脚本
# 将超过指定天数的项目文件自动移动到归档目录

BASE_DIR="$(cd "$(dirname "$0")/.." && pwd)"
PROJECTS_DIR="$BASE_DIR/03_Projects"
ARCHIVE_DIR="$BASE_DIR/06_Archive"
DAYS_OLD=90  # 归档超过 90 天的文件

# 颜色输出
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo "=========================================="
echo "  Logseq 自动归档脚本"
echo "=========================================="
echo ""

if [ ! -d "$PROJECTS_DIR" ]; then
    echo "❌ 项目目录不存在: $PROJECTS_DIR"
    exit 1
fi

mkdir -p "$ARCHIVE_DIR"

archived_count=0

# 遍历项目目录中的 Markdown 文件
find "$PROJECTS_DIR" -name "*.md" -type f | while read file; do
    # 跳过隐藏文件
    filename=$(basename "$file")
    if [[ "$filename" == .* ]]; then
        continue
    fi
    
    # 获取文件修改时间
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        file_date=$(stat -f "%Sm" -t "%Y-%m-%d" "$file")
        file_timestamp=$(stat -f "%m" "$file")
    else
        # Linux
        file_date=$(stat -c "%y" "$file" | cut -d' ' -f1)
        file_timestamp=$(stat -c "%Y" "$file")
    fi
    
    # 计算文件年龄（天数）
    current_timestamp=$(date +%s)
    age_days=$(( (current_timestamp - file_timestamp) / 86400 ))
    
    # 检查是否需要归档
    if [ $age_days -gt $DAYS_OLD ]; then
        # 提取文件中的创建日期（如果存在）
        created_date=$(grep -E "^created:" "$file" | head -1 | sed 's/created://' | tr -d '[:space:]' | tr -d '"' | tr -d "'")
        
        if [ -n "$created_date" ]; then
            # 使用创建日期计算年龄
            if [[ "$OSTYPE" == "darwin"* ]]; then
                created_timestamp=$(date -j -f "%Y-%m-%d" "$created_date" +%s 2>/dev/null)
            else
                created_timestamp=$(date -d "$created_date" +%s 2>/dev/null)
            fi
            
            if [ -n "$created_timestamp" ] && [ "$created_timestamp" -gt 0 ]; then
                age_days=$(( (current_timestamp - created_timestamp) / 86400 ))
            fi
        fi
        
        if [ $age_days -gt $DAYS_OLD ]; then
            target_file="$ARCHIVE_DIR/$filename"
            
            # 如果目标文件已存在，添加时间戳
            if [ -f "$target_file" ]; then
                name_without_ext="${filename%.*}"
                ext="${filename##*.}"
                timestamp=$(date +%Y%m%d)
                target_file="$ARCHIVE_DIR/${name_without_ext}_${timestamp}.${ext}"
            fi
            
            mv "$file" "$target_file"
            echo -e "${YELLOW}📦 归档:${NC} $filename (${age_days} 天前)"
            archived_count=$((archived_count + 1))
        fi
    fi
done

echo ""
echo "=========================================="
echo "归档完成！共归档 $archived_count 个文件"
echo "=========================================="
