from pathlib import Path
from typing import Optional
import subprocess
import json
import os


class LocalWhisperTranscriber:
    """本地Whisper转录器（使用openai-whisper包）"""

    def __init__(self, model: str = "medium"):
        """
        初始化本地Whisper转录器

        Args:
            model: 模型大小 (tiny/base/small/medium/large)
                  medium 在CPU上效果不错，large效果最好但需要更多内存
        """
        self.model = model
        self._check_whisper_available()

    def _check_whisper_available(self):
        """检查whisper是否可用"""
        try:
            subprocess.run(
                ["whisper", "--help"],
                capture_output=True,
                check=True
            )
        except (subprocess.CalledProcessError, FileNotFoundError):
            raise RuntimeError(
                "本地whisper未安装。请运行: pip install openai-whisper"
            )

    def transcribe_audio(
        self,
        audio_path: str,
        language: str = "zh",
        output_format: str = "json"
    ) -> dict:
        """
        转写音频文件

        Args:
            audio_path: 音频文件路径
            language: 语言代码 (zh/en/ja等)
            output_format: 输出格式 (json/srt/txt/vtt)

        Returns:
            包含转写结果的字典
        """
        audio_file = Path(audio_path)
        if not audio_file.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        output_dir = audio_file.parent

        cmd = [
            "whisper",
            str(audio_file),
            "--model", self.model,
            "--language", language,
            "--output_dir", str(output_dir),
            "--output_format", output_format,
            "--word_timestamps", "True"
        ]

        print(f"  运行本地Whisper ({self.model}模型)...")

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            raise RuntimeError(f"Whisper转写失败: {result.stderr}")

        # Whisper输出格式：audio.m4a -> audio.json
        if output_format == "json":
            json_file = audio_file.with_suffix(".json")
        else:
            json_file = audio_file.with_suffix(f".{output_format}.json")

        if json_file.exists():
            with open(json_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            return self._format_result(data, audio_file.name)
        else:
            raise FileNotFoundError(f"输出文件未生成: {json_file}")

    def _format_result(self, data: dict, filename: str) -> dict:
        """格式化转写结果"""
        segments = []
        for seg in data.get("segments", []):
            segments.append({
                "start": seg.get("start", 0),
                "end": seg.get("end", 0),
                "text": seg.get("text", "").strip()
            })

        full_text = "".join(seg["text"] for seg in segments)

        return {
            "filename": filename,
            "full_text": full_text,
            "segments": segments,
            "duration": data.get("duration", 0),
            "language": data.get("language", "unknown")
        }

    def transcribe_with_timestamps(self, audio_path: str, language: str = "zh") -> str:
        """转写并返回带时间戳的文本"""
        result = self.transcribe_audio(audio_path, language, "json")

        formatted = []
        for seg in result["segments"]:
            start = self._format_time(seg["start"])
            formatted.append(f"[{start}] {seg['text']}")

        return "\n".join(formatted)

    @staticmethod
    def _format_time(seconds: float) -> str:
        """将秒数格式化为 MM:SS 或 HH:MM:SS"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)

        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{secs:02d}"
        return f"{minutes:02d}:{secs:02d}"

    @staticmethod
    def get_available_models() -> list:
        """获取可用的模型列表"""
        return ["tiny", "base", "small", "medium", "large"]

    @staticmethod
    def get_model_info(model: str) -> dict:
        """获取模型信息"""
        info = {
            "tiny": {"params": "39M", "speed": "32x", "memory": "~1GB"},
            "base": {"params": "74M", "speed": "16x", "memory": "~1GB"},
            "small": {"params": "244M", "speed": "6x", "memory": "~2GB"},
            "medium": {"params": "769M", "speed": "2x", "memory": "~5GB"},
            "large": {"params": "1550M", "speed": "1x", "memory": "~10GB"}
        }
        return info.get(model, {})


class Transcriber:
    """统一的转录器，支持本地和OpenAI API"""

    def __init__(
        self,
        use_local: bool = True,
        api_key: Optional[str] = None,
        local_model: str = "medium"
    ):
        """
        初始化转录器

        Args:
            use_local: 是否使用本地whisper (默认True)
            api_key: OpenAI API密钥 (仅当use_local=False时需要)
            local_model: 本地模型大小
        """
        if use_local:
            self.mode = "local"
            self.transcriber = LocalWhisperTranscriber(model=local_model)
        else:
            self.mode = "api"
            from transcriber import OpenAITranscriber
            api_key = api_key or os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY environment variable is not set")
            self.transcriber = OpenAITranscriber(api_key)

    def transcribe_audio(
        self,
        audio_path: str,
        language: str = "zh"
    ) -> dict:
        """转写音频"""
        return self.transcriber.transcribe_audio(audio_path, language=language)

    def transcribe_with_timestamps(self, audio_path: str, language: str = "zh") -> str:
        """带时间戳转写"""
        return self.transcriber.transcribe_with_timestamps(audio_path, language)

    def get_mode(self) -> str:
        """获取当前模式"""
        return self.mode


class OpenAITranscriber:
    """OpenAI API转录器（保留原有实现）"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        from openai import OpenAI
        self.client = OpenAI(api_key=api_key)

    def transcribe_audio(self, audio_path: str, language: str = "zh") -> dict:
        """通过OpenAI API转写"""
        audio_file = Path(audio_path)

        if not audio_file.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        with open(audio_file, "rb") as audio:
            response = self.client.audio.transcriptions.create(
                model="whisper-1",
                file=audio,
                response_format="verbose_json",
                timestamp_granularities=["segment"]
            )

        return self._format_transcription(response, audio_file.name)

    def _format_transcription(self, response, filename: str) -> dict:
        segments = []
        for seg in response.segments:
            segments.append({
                "start": seg.start,
                "end": seg.end,
                "text": seg.text.strip()
            })

        full_text = "".join(seg["text"] for seg in segments)

        return {
            "filename": filename,
            "full_text": full_text,
            "segments": segments,
            "duration": response.duration if hasattr(response, 'duration') else 0
        }

    def transcribe_with_timestamps(self, audio_path: str, language: str = "zh") -> str:
        result = self.transcribe_audio(audio_path, language)

        formatted = []
        for seg in result["segments"]:
            start = self._format_time(seg["start"])
            formatted.append(f"[{start}] {seg['text']}")

        return "\n".join(formatted)

    @staticmethod
    def _format_time(seconds: float) -> str:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)

        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{secs:02d}"
        return f"{minutes:02d}:{secs:02d}"
