from pathlib import Path
import shutil

class VoiceMemoFinder:
    """Apple语音备忘录文件获取器"""

    # Apple语音备忘录的iCloud路径
    ICLOUD_PATH = Path.home() / "Library" / "Mobile Documents" / "com~apple~CloudDocs" / "Recordings"

    # 本地路径（如果有同步到本地）
    LOCAL_PATH = Path.home() / "Library" / "Application Support" / "VoiceMemos" / "Assets"

    @staticmethod
    def find_voice_memos(days: int = 7) -> list[dict]:
        """查找最近N天的语音备忘录"""
        memos = []

        # 检查iCloud路径
        if VoiceMemoFinder.ICLOUD_PATH.exists():
            for audio_file in VoiceMemoFinder.ICLOUD_PATH.glob("*.m4a"):
                if VoiceMemoFinder._is_recent(audio_file, days):
                    memos.append({
                        "path": str(audio_file),
                        "name": audio_file.name,
                        "modified": audio_file.stat().st_mtime,
                        "source": "iCloud"
                    })

        # 检查本地路径
        if VoiceMemoFinder.LOCAL_PATH.exists():
            for audio_file in VoiceMemoFinder.LOCAL_PATH.glob("*.m4a"):
                if VoiceMemoFinder._is_recent(audio_file, days):
                    memos.append({
                        "path": str(audio_file),
                        "name": audio_file.name,
                        "modified": audio_file.stat().st_mtime,
                        "source": "local"
                    })

        # 按修改时间排序
        memos.sort(key=lambda x: x["modified"], reverse=True)
        return memos

    @staticmethod
    def _is_recent(file_path: Path, days: int) -> bool:
        """检查文件是否是最近N天修改的"""
        from datetime import datetime, timedelta
        file_time = datetime.fromtimestamp(file_path.stat().st_mtime)
        threshold = datetime.now() - timedelta(days=days)
        return file_time > threshold

    @staticmethod
    def copy_to_local(audio_path: str, output_dir: str = "./input") -> str:
        """复制语音备忘录到本地目录"""
        src = Path(audio_path)
        dest_dir = Path(output_dir)
        dest_dir.mkdir(parents=True, exist_ok=True)

        dest = dest_dir / src.name
        shutil.copy2(src, dest)
        return str(dest)

    @staticmethod
    def get_all_memos_directory() -> dict:
        """获取所有语音备忘录目录信息"""
        result = {
            "iCloud": {
                "exists": False,
                "path": str(VoiceMemoFinder.ICLOUD_PATH),
                "files": []
            },
            "local": {
                "exists": False,
                "path": str(VoiceMemoFinder.LOCAL_PATH),
                "files": []
            }
        }

        if VoiceMemoFinder.ICLOUD_PATH.exists():
            result["iCloud"]["exists"] = True
            result["iCloud"]["files"] = [
                f.name for f in VoiceMemoFinder.ICLOUD_PATH.glob("*.m4a")
            ]

        if VoiceMemoFinder.LOCAL_PATH.exists():
            result["local"]["exists"] = True
            result["local"]["files"] = [
                f.name for f in VoiceMemoFinder.LOCAL_PATH.glob("*.m4a")
            ]

        return result
