#!/bin/bash

# Logseq 设置验证脚本
# 用于快速检查 Logseq 专家级设置是否已正确配置

echo "=========================================="
echo "  Logseq 专家设置验证脚本"
echo "=========================================="
echo ""

# 颜色定义
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查配置文件
echo "📁 检查配置文件..."
echo ""

# 检查 config.edn
if [ -f ".logseq/config.edn" ]; then
    echo -e "${GREEN}✅ config.edn 存在${NC}"
    SIZE=$(stat -f%z ".logseq/config.edn" 2>/dev/null || stat -c%s ".logseq/config.edn" 2>/dev/null)
    echo "   文件大小: $(numfmt --to=iec-i --suffix=B $SIZE 2>/dev/null || echo "${SIZE} bytes")"
else
    echo -e "${RED}❌ config.edn 缺失${NC}"
fi

# 检查 custom.css
if [ -f ".logseq/custom.css" ]; then
    echo -e "${GREEN}✅ custom.css 存在${NC}"
    SIZE=$(stat -f%z ".logseq/custom.css" 2>/dev/null || stat -c%s ".logseq/custom.css" 2>/dev/null)
    echo "   文件大小: $(numfmt --to=iec-i --suffix=B $SIZE 2>/dev/null || echo "${SIZE} bytes")"
else
    echo -e "${RED}❌ custom.css 缺失${NC}"
fi

echo ""
echo "🔍 检查关键配置项..."
echo ""

# 检查关键配置
if [ -f ".logseq/config.edn" ]; then
    # 检查主页配置
    if grep -q "default-home" ".logseq/config.edn"; then
        echo -e "${GREEN}✅ 主页配置存在${NC}"
        grep "default-home" ".logseq/config.edn" | head -1 | sed 's/^/   /'
    else
        echo -e "${RED}❌ 主页配置缺失${NC}"
    fi
    
    # 检查日记目录配置
    if grep -q "journals-directory" ".logseq/config.edn"; then
        echo -e "${GREEN}✅ 日记目录配置存在${NC}"
        grep "journals-directory" ".logseq/config.edn" | head -1 | sed 's/^/   /'
    else
        echo -e "${RED}❌ 日记目录配置缺失${NC}"
    fi
    
    # 检查 CSS 主题配置
    if grep -q "custom-css-theme" ".logseq/config.edn"; then
        echo -e "${GREEN}✅ CSS 主题配置存在${NC}"
        grep "custom-css-theme" ".logseq/config.edn" | head -1 | sed 's/^/   /'
    else
        echo -e "${RED}❌ CSS 主题配置缺失${NC}"
    fi
    
    # 检查自动保存配置
    if grep -q "auto-save-timeout" ".logseq/config.edn"; then
        echo -e "${GREEN}✅ 自动保存配置存在${NC}"
        grep "auto-save-timeout" ".logseq/config.edn" | head -1 | sed 's/^/   /'
    else
        echo -e "${YELLOW}⚠️  自动保存配置缺失（可选）${NC}"
    fi
fi

echo ""
echo "📋 检查目录结构..."
echo ""

# 检查必要的目录
DIRS=("00_HOME" "02_Daily Notes" "03_Projects" "04_Areas" "05_Resources" "06_Archive")
for dir in "${DIRS[@]}"; do
    if [ -d "$dir" ]; then
        echo -e "${GREEN}✅ $dir/ 目录存在${NC}"
    else
        echo -e "${YELLOW}⚠️  $dir/ 目录不存在（可选）${NC}"
    fi
done

echo ""
echo "📄 检查设置指南文档..."
echo ""

if [ -f "05_Resources/Logseq专家设置指南.md" ]; then
    echo -e "${GREEN}✅ 设置指南文档存在${NC}"
else
    echo -e "${YELLOW}⚠️  设置指南文档不存在${NC}"
fi

echo ""
echo "=========================================="
echo "  验证完成！"
echo "=========================================="
echo ""
echo "💡 提示："
echo "   1. 如果所有配置都显示 ✅，说明设置已完成"
echo "   2. 在 Logseq 中重启应用以使配置生效"
echo "   3. 查看 '05_Resources/Logseq专家设置指南.md' 了解详细验证步骤"
echo ""
