#!/bin/bash

# Cursor Codex 设置脚本
# 用于配置 Codex 环境变量和目录结构

echo "🚀 开始设置 Cursor Codex..."

# 设置 CODEX_HOME 环境变量（默认为 ~/.codex）
CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"

echo "📁 Codex 目录: $CODEX_HOME"

# 创建必要的目录结构
mkdir -p "$CODEX_HOME/skills"
mkdir -p "$CODEX_HOME/config"

echo "✅ 目录结构已创建"

# 检测使用的 shell
SHELL_NAME=$(basename "$SHELL")
SHELL_CONFIG=""

case "$SHELL_NAME" in
    bash)
        SHELL_CONFIG="$HOME/.bashrc"
        if [ -f "$HOME/.bash_profile" ]; then
            SHELL_CONFIG="$HOME/.bash_profile"
        fi
        ;;
    zsh)
        SHELL_CONFIG="$HOME/.zshrc"
        ;;
    fish)
        SHELL_CONFIG="$HOME/.config/fish/config.fish"
        ;;
    *)
        echo "⚠️  未识别的 shell: $SHELL_NAME"
        echo "请手动将以下内容添加到您的 shell 配置文件中："
        echo ""
        echo "export CODEX_HOME=\"$CODEX_HOME\""
        exit 0
        ;;
esac

# 检查是否已经设置了 CODEX_HOME
if grep -q "CODEX_HOME" "$SHELL_CONFIG" 2>/dev/null; then
    echo "ℹ️  CODEX_HOME 已在 $SHELL_CONFIG 中设置"
else
    # 添加环境变量到 shell 配置文件
    echo "" >> "$SHELL_CONFIG"
    echo "# Cursor Codex 配置" >> "$SHELL_CONFIG"
    echo "export CODEX_HOME=\"$CODEX_HOME\"" >> "$SHELL_CONFIG"
    echo "✅ 已添加 CODEX_HOME 到 $SHELL_CONFIG"
fi

# 创建 Codex 配置文件
CONFIG_FILE="$CODEX_HOME/config/codex.json"
if [ ! -f "$CONFIG_FILE" ]; then
    cat > "$CONFIG_FILE" <<EOF
{
  "version": "1.0.0",
  "skills_directory": "\$CODEX_HOME/skills",
  "auto_load": true,
  "log_level": "info"
}
EOF
    echo "✅ 已创建配置文件: $CONFIG_FILE"
else
    echo "ℹ️  配置文件已存在: $CONFIG_FILE"
fi

echo ""
echo "✨ Codex 设置完成！"
echo ""
echo "📝 下一步："
echo "1. 重新加载 shell 配置："
echo "   source $SHELL_CONFIG"
echo ""
echo "2. 或者重新打开终端窗口"
echo ""
echo "3. 验证设置："
echo "   echo \$CODEX_HOME"
echo ""
echo "4. 安装技能到: $CODEX_HOME/skills"
echo ""
