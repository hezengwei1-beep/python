#!/usr/bin/env python3
"""测试本地Whisper"""

from transcriber import LocalWhisperTranscriber

print("=== 本地Whisper测试 ===")
print(f"可用模型: {LocalWhisperTranscriber.get_available_models()}")

print("\n模型对比:")
for model in ["tiny", "small", "medium"]:
    info = LocalWhisperTranscriber.get_model_info(model)
    print(f"  {model}: 参数{info.get('params', '?')} | 速度{info.get('speed', '?')} | 内存{info.get('memory', '?')}")

print("\n✓ 模块导入成功!")
