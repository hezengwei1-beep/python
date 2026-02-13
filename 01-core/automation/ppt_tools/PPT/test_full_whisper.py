#!/usr/bin/env python3
"""创建测试音频并测试本地Whisper"""

import os
import subprocess
from pathlib import Path

def create_test_audio():
    """使用macOS say命令创建测试音频"""
    test_text = """
    大家好，今天我们召开产品规划会议。
    首先，请李四介绍一下市场情况。
    根据最近的用户反馈，移动端体验需要优化。
    技术团队需要在两周内完成代码重构。
    下周一之前，请各负责人提交详细计划。
    今天的会议就到这里，谢谢大家。
    """
    
    test_file = Path("./test_audio.m4a")
    
    if test_file.exists():
        print(f"✓ 测试音频已存在: {test_file}")
        return str(test_file)
    
    print("正在创建测试音频...")
    print("使用macOS say命令生成语音...")
    
    # 使用say命令创建音频（中文语音需要设置）
    try:
        # 尝试使用中文语音
        subprocess.run([
            "say",
            "-v", "Ting-Ting",  # 中文语音
            "-o", str(test_file),
            test_text
        ], check=True)
        print(f"✓ 测试音频创建成功: {test_file}")
        return str(test_file)
    except subprocess.CalledProcessError:
        print("中文语音不可用，使用英文语音...")
        try:
            subprocess.run([
                "say",
                "-v", "Samantha",  # 英文语音
                "-o", str(test_file),
                "Hello everyone. Today we are having a product planning meeting. Let me introduce the market situation. According to recent user feedback, mobile experience needs optimization. The technical team needs to complete code refactoring within two weeks. Please submit detailed plans before next Monday. That's all for today's meeting. Thank you."
            ], check=True)
            print(f"✓ 测试音频创建成功: {test_file}")
            return str(test_file)
        except subprocess.CalledProcessError as e:
            print(f"✗ 创建测试音频失败: {e}")
            return None


def test_whisper_transcription(audio_path: str):
    """测试Whisper转写"""
    from transcriber import LocalWhisperTranscriber
    
    print(f"\n{'='*60}")
    print("测试本地Whisper转写")
    print('='*60)
    
    # 使用small模型（快速测试）
    transcriber = LocalWhisperTranscriber(model="small")
    
    print(f"\n输入音频: {audio_path}")
    print(f"文件大小: {os.path.getsize(audio_path) / 1024:.1f} KB")
    
    print("\n开始转写...")
    result = transcriber.transcribe_audio(audio_path, language="zh")
    
    print(f"\n转写结果:")
    print("-" * 40)
    print(result["full_text"])
    print("-" * 40)
    
    print(f"\n统计信息:")
    print(f"  - 语言: {result.get('language', 'unknown')}")
    print(f"  - 时长: {result.get('duration', 0):.1f}秒")
    print(f"  - 片段数: {len(result.get('segments', []))}")
    print(f"  - 文本长度: {len(result['full_text'])}字符")
    
    # 保存转写结果
    output_file = Path("./test_transcription.txt")
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(result["full_text"])
    print(f"\n✓ 转写结果已保存: {output_file}")
    
    return result


def test_timestamp_output(audio_path: str):
    """测试带时间戳的输出"""
    from transcriber import LocalWhisperTranscriber
    
    print(f"\n{'='*60}")
    print("测试带时间戳的输出")
    print('='*60)
    
    transcriber = LocalWhisperTranscriber(model="small")
    timestamped = transcriber.transcribe_with_timestamps(audio_path, language="zh")
    
    print(timestamped)
    
    # 保存带时间戳的版本
    output_file = Path("./test_transcription_with_timestamps.txt")
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(timestamped)
    print(f"\n✓ 带时间戳的版本已保存: {output_file}")


def main():
    print("=" * 60)
    print("  本地Whisper转写测试")
    print("=" * 60)
    
    # 步骤1: 创建测试音频
    print("\n[步骤1/3] 创建测试音频...")
    audio_path = create_test_audio()
    
    if not audio_path or not Path(audio_path).exists():
        print("✗ 无法创建测试音频，测试终止")
        return False
    
    # 步骤2: 测试转写
    print("\n[步骤2/3] 测试Whisper转写...")
    try:
        test_whisper_transcription(audio_path)
    except Exception as e:
        print(f"✗ 转写测试失败: {e}")
        return False
    
    # 步骤3: 测试时间戳输出
    print("\n[步骤3/3] 测试带时间戳的输出...")
    try:
        test_timestamp_output(audio_path)
    except Exception as e:
        print(f"✗ 时间戳测试失败: {e}")
        return False
    
    print("\n" + "=" * 60)
    print("  ✓ 所有测试通过！")
    print("=" * 60)
    
    print("\n生成的文件:")
    print("  - test_audio.m4a (测试音频)")
    print("  - test_transcription.txt (纯文本)")
    print("  - test_transcription_with_timestamps.txt (带时间戳)")
    
    return True


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
