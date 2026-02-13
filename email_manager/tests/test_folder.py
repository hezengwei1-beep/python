"""测试文件夹管理模块"""

import pytest
import tempfile
import shutil
from pathlib import Path
from datetime import datetime, timedelta

from src.core.folder_manager import FolderManager
from src.models.folder import Folder


class TestFolderManager:
    """文件夹管理器测试类"""

    @pytest.fixture
    def temp_dir(self):
        """创建临时目录"""
        temp = tempfile.mkdtemp()
        yield temp
        shutil.rmtree(temp, ignore_errors=True)

    @pytest.fixture
    def folder_manager(self, temp_dir):
        """创建文件夹管理器实例"""
        import sys
        sys.path.insert(0, str(Path(__file__).parent.parent))

        from src.utils.config import Config
        from src.utils.logger import Logger

        Config._instance = None
        Logger._instance = None

        config_path = Path(temp_dir) / "config.yaml"
        config_path.write_text("""
email_client:
  data_directory: "~/Library/Application Support/MailMaster"
  cache_enabled: true
  cache_directory: "./data/emails"

folders:
  default_folder: "inbox"
  auto_sync: true
  sync_interval: 300

search:
  max_results: 1000
  default_page_size: 50

display:
  page_size: 25

logging:
  level: "INFO"
  file: "./logs/email_manager.log"

export:
  export_directory: "./exports"
  default_format: "csv"

ui:
  theme: "auto"
  language: "zh"
""")

        Config.set_config_path(str(config_path))
        config = Config()
        config.set('email_client.cache_directory', str(Path(temp_dir) / "data"))
        Path(temp_dir, "data").mkdir(parents=True, exist_ok=True)

        fm = FolderManager()
        return fm

    def test_create_default_folders(self, folder_manager):
        """测试创建默认文件夹"""
        folders = folder_manager.get_all_folders()

        assert len(folders) >= 5

        system_names = ['inbox', 'sent', 'drafts', 'trash', 'spam']
        folder_names = [f.name for f in folders]

        for name in system_names:
            assert name in folder_names

    def test_create_custom_folder(self, folder_manager):
        """测试创建自定义文件夹"""
        folder = folder_manager.create_folder("工作", folder_type="custom")

        assert folder is not None
        assert folder.name == "工作"
        assert folder.is_system == False

        retrieved = folder_manager.get_folder_by_name("工作")
        assert retrieved is not None
        assert retrieved.name == "工作"

    def test_rename_folder(self, folder_manager):
        """测试重命名文件夹"""
        folder = folder_manager.create_folder("测试文件夹")

        result = folder_manager.rename_folder(folder.folder_id, "新名称")

        assert result == True

        renamed = folder_manager.get_folder_by_name("新名称")
        assert renamed is not None

        old = folder_manager.get_folder_by_name("测试文件夹")
        assert old is None

    def test_delete_folder(self, folder_manager):
        """测试删除文件夹"""
        folder = folder_manager.create_folder("待删除")

        result = folder_manager.delete_folder(folder.folder_id)

        assert result == True

        deleted = folder_manager.get_folder(folder.folder_id)
        assert deleted is None

    def test_get_all_folders(self, folder_manager):
        """测试获取所有文件夹"""
        folders = folder_manager.get_all_folders()

        assert isinstance(folders, list)
        assert len(folders) > 0

        for folder in folders:
            assert isinstance(folder, Folder)

    def test_get_system_folders(self, folder_manager):
        """测试获取系统文件夹"""
        system_folders = folder_manager.get_system_folders()

        for folder in system_folders:
            assert folder.is_system == True

    def test_get_custom_folders(self, folder_manager):
        """测试获取自定义文件夹"""
        folder_manager.create_folder("自定义1")
        folder_manager.create_folder("自定义2")

        custom_folders = folder_manager.get_custom_folders()

        for folder in custom_folders:
            assert folder.is_system == False

    def test_folder_stats(self, folder_manager):
        """测试文件夹统计"""
        folder_manager.create_folder("统计测试")

        stats = folder_manager.get_folder_stats()

        assert 'total_count' in stats
        assert 'system_count' in stats
        assert 'custom_count' in stats
        assert 'total_emails' in stats

    def test_search_folders(self, folder_manager):
        """测试搜索文件夹"""
        folder_manager.create_folder("工作项目A")
        folder_manager.create_folder("工作项目B")
        folder_manager.create_folder("个人笔记")

        results = folder_manager.search_folders("工作")

        assert len(results) == 2

        for folder in results:
            assert "工作" in folder.name

    def test_hide_folder(self, folder_manager):
        """测试隐藏文件夹"""
        folder = folder_manager.create_folder("隐藏测试")

        result = folder_manager.hide_folder(folder.folder_id, True)

        assert result == True
        assert folder.is_hidden == True

        result = folder_manager.hide_folder(folder.folder_id, False)
        assert result == True
        assert folder.is_hidden == False

    def test_set_folder_color(self, folder_manager):
        """测试设置文件夹颜色"""
        folder = folder_manager.create_folder("彩色测试")

        result = folder_manager.set_folder_color(folder.folder_id, "#FF5733")

        assert result == True
        assert folder.color == "#FF5733"
