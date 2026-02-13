#!/usr/bin/env python3
"""
Apple语音备忘录转会议纪要工具

Usage:
    python voice_to_minutes.py                    # 交互式模式（本地Whisper）
    python voice_to_minutes.py --latest           # 处理最近的语音备忘录
    python voice_to_minutes.py --file <path>      # 处理指定文件
    python voice_to_minutes.py --list             # 列出所有语音备忘录
    python voice_to_minutes.py --output <dir>     # 指定输出目录
    python voice_to_minutes.py --api              # 使用OpenAI API模式
"""

import argparse
import sys
import os
from pathlib import Path
from datetime import datetime

from voice_memo_finder import VoiceMemoFinder
from transcriber import Transcriber, LocalWhisperTranscriber
from meeting_minutes import MeetingMinutesGenerator


def setup_api_key():
    """确保API密钥已设置"""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("错误: 请设置 OPENAI_API_KEY 环境变量")
        print("执行: export OPENAI_API_KEY='your-api-key'")
        sys.exit(1)
    return api_key


def format_timestamp():
    """生成时间戳"""
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def list_voice_memos(days: int = 7):
    """列出最近的语音备忘录"""
    print(f"\n查找最近 {days} 天的语音备忘录...\n")

    memos = VoiceMemoFinder.find_voice_memos(days)

    if not memos:
        print("未找到语音备忘录")
        return []

    print(f"找到 {len(memos)} 个语音备忘录:\n")
    for i, memo in enumerate(memos, 1):
        modified = datetime.fromtimestamp(memo["modified"]).strftime("%Y-%m-%d %H:%M")
        print(f"{i}. {memo['name']}")
        print(f"   时间: {modified}")
        print(f"   来源: {memo['source']}")
        print(f"   路径: {memo['path']}\n")

    return memos


def process_single_audio(
    audio_path: str,
    output_dir: str = "./output",
    meeting_type: str = "general",
    output_format: str = "detailed",
    use_local: bool = True,
    local_model: str = "medium"
) -> dict:
    """处理单个音频文件"""
    print(f"\n处理音频: {audio_path}")

    if use_local:
        print(f"  使用本地Whisper ({local_model}模型)")
        transcriber = Transcriber(use_local=True, local_model=local_model)
    else:
        api_key = setup_api_key()
        print("  使用OpenAI API")
        transcriber = Transcriber(use_local=False, api_key=api_key)

    minutes_generator = MeetingMinutesGenerator()

    Path(output_dir).mkdir(parents=True, exist_ok=True)

    print("  [1/3] 转写音频中...")
    transcription_result = transcriber.transcribe_audio(audio_path)
    full_transcription = transcription_result["full_text"]

    timestamp_file = os.path.join(output_dir, "transcription.txt")
    with open(timestamp_file, "w", encoding="utf-8") as f:
        f.write(full_transcription)
    print(f"      转写完成，保存在: {timestamp_file}")

    print("  [2/3] 生成会议纪要中...")
    minutes = minutes_generator.generate_minutes(
        full_transcription,
        meeting_type=meeting_type,
        output_format=output_format
    )

    print("  [3/3] 提取行动项中...")
    action_items = minutes_generator.generate_action_items(full_transcription)

    result = {
        "transcription": full_transcription,
        "minutes": minutes["content"],
        "action_items": action_items,
        "audio_file": audio_path
    }

    base_name = Path(audio_path).stem
    timestamp = format_timestamp()

    minutes_file = os.path.join(output_dir, f"minutes_{base_name}_{timestamp}.md")
    with open(minutes_file, "w", encoding="utf-8") as f:
        f.write("# 会议纪要\n\n")
        f.write(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write("---\n\n")
        f.write("## 原始转写\n\n")
        f.write(full_transcription)
        f.write("\n\n---\n\n")
        f.write("## 会议纪要\n\n")
        f.write(minutes["content"])
        f.write("\n\n---\n\n")
        f.write("## 行动项\n\n")
        if action_items:
            for item in action_items:
                f.write(f"- [ ] **{item.get('task', '未命名任务')}**\n")
                if item.get('assignee'):
                    f.write(f"  - 负责人: {item['assignee']}\n")
                if item.get('deadline'):
                    f.write(f"  - 截止时间: {item['deadline']}\n")
                if item.get('priority'):
                    f.write(f"  - 优先级: {item['priority']}\n")
                f.write("\n")
        else:
            f.write("未检测到明确的行动项\n")

    print(f"      会议纪要保存至: {minutes_file}")

    return result


def interactive_mode():
    """交互式模式"""
    setup_api_key()

    print("\n" + "="*50)
    print("Apple语音备忘录转会议纪要")
    print("="*50)

    while True:
        print("\n选项:")
        print("1. 列出最近的语音备忘录")
        print("2. 处理最新的语音备忘录")
        print("3. 输入音频文件路径处理")
        print("4. 退出")

        choice = input("\n请选择 (1-4): ").strip()

        if choice == "1":
            list_voice_memos()

        elif choice == "2":
            memos = list_voice_memos()
            if memos:
                process_single_audio(memos[0]["path"])

        elif choice == "3":
            path = input("请输入音频文件路径: ").strip()
            if os.path.exists(path):
                process_single_audio(path)
            else:
                print(f"文件不存在: {path}")

        elif choice == "4":
            print("再见!")
            break

        else:
            print("无效选择，请重新输入")


def main():
    parser = argparse.ArgumentParser(
        description="Apple语音备忘录转会议纪要工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
    python voice_to_minutes.py --list                    列出所有语音备忘录
    python voice_to_minutes.py --latest                  处理最新的语音备忘录
    python voice_to_minutes.py --file input.m4a          处理指定文件
    python voice_to_minutes.py --type decision           决策会议类型
    python voice_to_minutes.py --format bullet           输出为要点格式
    python voice_to_minutes.py --api                     使用OpenAI API模式
    python voice_to_minutes.py --model small             使用small模型(更快)
        """
    )

    parser.add_argument("--list", action="store_true",
                        help="列出所有语音备忘录")
    parser.add_argument("--latest", action="store_true",
                        help="处理最近的语音备忘录")
    parser.add_argument("--file", type=str,
                        help="指定音频文件路径")
    parser.add_argument("--output", type=str, default="./output",
                        help="输出目录 (默认: ./output)")
    parser.add_argument("--type", type=str, default="general",
                        choices=["general", "brainstorming", "decision", "weekly"],
                        help="会议类型 (默认: general)")
    parser.add_argument("--format", type=str, default="detailed",
                        choices=["detailed", "compact", "bullet"],
                        help="输出格式 (默认: detailed)")
    parser.add_argument("--days", type=int, default=7,
                        help="查找最近N天的语音备忘录 (默认: 7)")
    parser.add_argument("--api", action="store_true",
                        help="使用OpenAI API进行转写 (默认使用本地Whisper)")
    parser.add_argument("--model", type=str, default="medium",
                        choices=["tiny", "base", "small", "medium", "large"],
                        help="本地Whisper模型大小 (默认: medium)")

    args = parser.parse_args()

    if not any([args.list, args.latest, args.file]):
        interactive_mode()
        return

    if args.list:
        list_voice_memos(args.days)
        return

    if args.latest:
        memos = VoiceMemoFinder.find_voice_memos(args.days)
        if memos:
            process_single_audio(
                memos[0]["path"],
                output_dir=args.output,
                meeting_type=args.type,
                output_format=args.format,
                use_local=not args.api,
                local_model=args.model
            )
        else:
            print("未找到语音备忘录")
        return

    if args.file:
        if os.path.exists(args.file):
            process_single_audio(
                args.file,
                output_dir=args.output,
                meeting_type=args.type,
                output_format=args.format,
                use_local=not args.api,
                local_model=args.model
            )
        else:
            print(f"文件不存在: {args.file}")
        return


if __name__ == "__main__":
    main()
