# OpenAI API Key Setup (Optional for meeting minutes)

export OPENAI_API_KEY="your-api-key-here"

# macOS Setup - Add to ~/.zshrc
echo 'export OPENAI_API_KEY="your-api-key-here"' >> ~/.zshrc

# Verify
echo $OPENAI_API_KEY

# ===========================================
# 使用本地Whisper (推荐，免费!)
# ===========================================

# 默认使用本地Whisper (medium模型)
python voice_to_minutes.py --file input.m4a

# 使用更小的模型（更快）
python voice_to_minutes.py --file input.m4a --model small
python voice_to_minutes.py --file input.m4a --model tiny

# 使用更大的模型（更准确）
python voice_to_minutes.py --file input.m4a --model large

# ===========================================
# 使用OpenAI API (需要API密钥)
# ===========================================

python voice_to_minutes.py --file input.m4a --api

# ===========================================
# 其他功能
# ===========================================

# 列出所有语音备忘录
python voice_to_minutes.py --list

# 处理最新的语音备忘录
python voice_to_minutes.py --latest

# 生成决策会议纪要（要点格式）
python voice_to_minutes.py --file input.m4a --type decision --format bullet

# 输出到指定目录
python voice_to_minutes.py --latest --output ./my_meetings

# ===========================================
# 本地Whisper模型选择
# ===========================================

# tiny   - 39M参数   | 速度32x | 内存~1GB   | 最快，最省资源
# base   - 74M参数   | 速度16x | 内存~1GB   |
# small  - 244M参数  | 速度6x  | 内存~2GB   | 推荐笔记本使用
# medium - 769M参数  | 速度2x  | 内存~5GB   | 默认，准确度平衡
# large  - 1550M参数 | 速度1x  | 内存~10GB  | 最准确，需要GPU

# ===========================================
# Features
# ===========================================

- ✓ 本地Whisper转写（免费，无需API密钥）
- ✓ OpenAI API转写（需要API密钥，云端处理）
- ✓ 自动检测Apple Voice Memos from iCloud
- ✓ AI智能生成会议纪要（需要OpenAI API）
- ✓ 行动项自动提取
- ✓ 多种输出格式（detailed/compact/bullet）
- ✓ 支持多种会议类型

# ===========================================
# Requirements
# ===========================================

# 本地Whisper
pip install openai-whisper

# OpenAI API (会议纪要生成需要)
pip install openai

# 验证安装
which whisper
whisper --help
