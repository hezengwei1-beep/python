#!/bin/bash

# Logseq 快速整理脚本
# 一键执行所有整理操作

BASE_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$BASE_DIR"

echo "=========================================="
echo "  Logseq 快速整理"
echo "=========================================="
echo ""

# 检查 Python 脚本
if [ -f "scripts/organize-logseq.py" ]; then
    echo "📋 运行完整整理脚本..."
    python3 scripts/organize-logseq.py
    echo ""
fi

# 检查归档脚本
if [ -f "scripts/auto-archive.sh" ]; then
    echo "📦 运行归档脚本..."
    bash scripts/auto-archive.sh
    echo ""
fi

echo "✅ 整理完成！"
echo ""
echo "💡 提示："
echo "   - 查看 '05_Resources/Logseq自动整理指南.md' 了解详细说明"
echo "   - 可以设置定时任务自动运行整理脚本"
