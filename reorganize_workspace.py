#!/usr/bin/env python3
"""
大师级文件整理脚本
功能：自动化重组Python工作区，遵循最佳实践
作者：Claude
日期：2026-02-01
"""

import os
import shutil
from pathlib import Path
from datetime import datetime
import json


class WorkspaceReorganizer:
    """工作区重组器"""

    def __init__(self, root_path: str):
        self.root = Path(root_path)
        self.backup_dir = self.root / f"_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.new_structure = {
            "00-docs": ["文档中心"],
            "01-core": ["核心工具库"],
            "02-projects": ["项目实战"],
            "03-learning": ["学习资源"],
            "04-research": ["研究项目"],
            "05-personal": ["个人管理"],
            "06-data": ["数据存储"],
            "07-config": ["配置文件"],
            "08-tests": ["测试文件"]
        }

        # 迁移映射表
        self.migration_map = {
            # PPT相关 → 核心工具
            "PPT": "01-core/automation/ppt_tools",

            # 办公能力 → 核心工具
            "办公能力": "01-core/automation/office_tools",

            # 录音和视频 → 媒体处理
            "录音和视频转文本": "06-data/media/audio_transcription",

            # 股市研究 → 金融研究
            "股市研究": "04-research/financial/stock_research",

            # 论文技术路线图 → 学术研究
            "论文-技术路线图": "04-research/academic/tech_roadmap",

            # Claude相关 → AI探索
            "claude code": "04-research/ai_exploration/claude_code",
            "claude 个人管理体系": "05-personal/life_system/claude_assistant",

            # 个人项目
            "projects": "02-projects/active",

            # 学习资源
            "exercises": "03-learning/exercises",

            # 知识管理
            "obsidian": "05-personal/knowledge_base/obsidian",

            # 数据分析
            "R分析": "01-core/data_analysis/r_analysis",

            # 归档
            "微信记录": "05-personal/archives/wechat_records",

            # 配置
            "设置": "07-config/settings",
        }

        self.log = []

    def create_backup(self):
        """创建备份"""
        print("🔄 创建备份...")
        self.backup_dir.mkdir(exist_ok=True)

        # 只备份重要文件，不备份大文件
        important_items = [
            "README.md",
            "LEARNING_PROGRESS.md",
            "requirements.txt",
            ".gitignore",
            ".git"
        ]

        for item in important_items:
            src = self.root / item
            if src.exists():
                if src.is_dir():
                    shutil.copytree(src, self.backup_dir / item, dirs_exist_ok=True)
                else:
                    shutil.copy2(src, self.backup_dir / item)

        self.log.append(f"✅ 备份创建完成: {self.backup_dir}")
        print(f"✅ 备份已创建: {self.backup_dir.name}")

    def create_new_structure(self):
        """创建新的目录结构"""
        print("\n📁 创建新目录结构...")

        structure = {
            "00-docs/guides": None,

            "01-core/automation/ppt_tools": None,
            "01-core/automation/office_tools": None,
            "01-core/automation/batch_processors": None,
            "01-core/media_processing/audio_transcription": None,
            "01-core/media_processing/video_editing": None,
            "01-core/media_processing/voice_memos": None,
            "01-core/data_analysis/stock_analysis": None,
            "01-core/data_analysis/r_analysis": None,

            "02-projects/active": None,
            "02-projects/completed": None,
            "02-projects/templates": None,

            "03-learning/exercises/basics": None,
            "03-learning/exercises/intermediate": None,
            "03-learning/exercises/advanced": None,
            "03-learning/tutorials": None,
            "03-learning/notebooks": None,

            "04-research/academic/tech_roadmap": None,
            "04-research/ai_exploration/claude_code": None,
            "04-research/ai_exploration/agent_systems": None,
            "04-research/financial/stock_research": None,

            "05-personal/knowledge_base/obsidian": None,
            "05-personal/life_system/claude_assistant": None,
            "05-personal/archives/wechat_records": None,
            "05-personal/archives/meeting_minutes": None,

            "06-data/raw": None,
            "06-data/processed": None,
            "06-data/media/audio": None,
            "06-data/media/video": None,
            "06-data/media/images": None,
            "06-data/outputs": None,

            "07-config/env_templates": None,
            "07-config/settings": None,
            "07-config/scripts": None,

            "08-tests/unit_tests": None,
            "08-tests/integration_tests": None,
            "08-tests/test_data": None,
        }

        for path_str in structure:
            path = self.root / path_str
            path.mkdir(parents=True, exist_ok=True)
            self.log.append(f"📁 创建目录: {path_str}")

        print("✅ 目录结构创建完成")

    def create_readmes(self):
        """创建README文件"""
        print("\n📝 创建README文件...")

        readmes = {
            "00-docs/README.md": "# 文档中心\n\n集中管理所有项目文档、指南和说明。",
            "01-core/README.md": "# 核心工具库\n\n可复用的工具和函数库。",
            "02-projects/README.md": "# 项目实战\n\n实际应用项目，分为进行中和已完成。",
            "03-learning/README.md": "# 学习资源\n\nPython学习练习和教程。",
            "04-research/README.md": "# 研究项目\n\n学术研究和技术探索。",
            "05-personal/README.md": "# 个人管理\n\n知识库、生活系统和归档。",
            "06-data/README.md": "# 数据存储\n\n原始数据、处理结果和媒体文件。\n\n⚠️ 注意：大文件建议使用Git LFS管理。",
            "07-config/README.md": "# 配置文件\n\n环境配置、设置和脚本。",
            "08-tests/README.md": "# 测试文件\n\n单元测试、集成测试和测试数据。",
        }

        for path_str, content in readmes.items():
            path = self.root / path_str
            if not path.exists():
                path.write_text(content, encoding='utf-8')
                self.log.append(f"📝 创建README: {path_str}")

        print("✅ README创建完成")

    def preview_migration(self):
        """预览迁移计划"""
        print("\n🔍 迁移预览:")
        print("=" * 60)

        for old_path, new_path in self.migration_map.items():
            old_full = self.root / old_path
            if old_full.exists():
                size = self._get_size(old_full)
                print(f"📦 {old_path:30} → {new_path}")
                print(f"   大小: {size}")
            else:
                print(f"⚠️  {old_path:30} (不存在)")

        print("=" * 60)

    def execute_migration(self, dry_run=True):
        """执行迁移"""
        if dry_run:
            print("\n🔍 [DRY RUN] 模拟迁移（不实际移动文件）")
        else:
            print("\n🚀 开始迁移...")

        for old_path, new_path in self.migration_map.items():
            src = self.root / old_path
            dst = self.root / new_path

            if not src.exists():
                self.log.append(f"⚠️  跳过（不存在）: {old_path}")
                continue

            if dst.exists() and list(dst.iterdir()):
                self.log.append(f"⚠️  目标已存在: {new_path}")
                continue

            try:
                if not dry_run:
                    # 确保目标目录存在
                    dst.parent.mkdir(parents=True, exist_ok=True)

                    # 移动文件/文件夹
                    shutil.move(str(src), str(dst))
                    self.log.append(f"✅ 迁移成功: {old_path} → {new_path}")
                    print(f"✅ {old_path} → {new_path}")
                else:
                    self.log.append(f"🔍 将迁移: {old_path} → {new_path}")
                    print(f"🔍 {old_path} → {new_path}")

            except Exception as e:
                self.log.append(f"❌ 迁移失败: {old_path} - {str(e)}")
                print(f"❌ 失败: {old_path} - {str(e)}")

    def cleanup(self):
        """清理临时文件"""
        print("\n🧹 清理临时文件...")

        # 删除.DS_Store
        ds_stores = list(self.root.rglob(".DS_Store"))
        for ds in ds_stores:
            try:
                ds.unlink()
                self.log.append(f"🗑️  删除: {ds.relative_to(self.root)}")
            except Exception as e:
                self.log.append(f"⚠️  无法删除: {ds} - {str(e)}")

        # 删除__pycache__
        pycaches = list(self.root.rglob("__pycache__"))
        for cache in pycaches:
            try:
                shutil.rmtree(cache)
                self.log.append(f"🗑️  删除: {cache.relative_to(self.root)}")
            except Exception as e:
                self.log.append(f"⚠️  无法删除: {cache} - {str(e)}")

        print(f"✅ 清理完成（删除 {len(ds_stores)} 个.DS_Store，{len(pycaches)} 个__pycache__）")

    def save_log(self):
        """保存日志"""
        log_file = self.root / "reorganization_log.txt"
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        with open(log_file, 'w', encoding='utf-8') as f:
            f.write(f"工作区重组日志\n")
            f.write(f"时间: {timestamp}\n")
            f.write("=" * 60 + "\n\n")
            for entry in self.log:
                f.write(entry + "\n")

        print(f"\n📋 日志已保存: {log_file.name}")

    def _get_size(self, path: Path) -> str:
        """获取文件/目录大小"""
        if path.is_file():
            size = path.stat().st_size
        else:
            size = sum(f.stat().st_size for f in path.rglob('*') if f.is_file())

        # 转换为可读格式
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024:
                return f"{size:.1f}{unit}"
            size /= 1024
        return f"{size:.1f}TB"


def main():
    """主函数"""
    print("=" * 60)
    print("🏆 大师级文件整理工具")
    print("=" * 60)

    root_path = "/Users/mac/Documents/python"
    reorganizer = WorkspaceReorganizer(root_path)

    # 1. 预览迁移计划
    reorganizer.preview_migration()

    print("\n" + "=" * 60)
    print("请选择操作:")
    print("1. 仅创建新目录结构（不迁移文件）")
    print("2. 预览迁移（Dry Run）")
    print("3. 执行完整迁移（会移动文件）")
    print("4. 仅清理临时文件")
    print("0. 退出")
    print("=" * 60)

    choice = input("\n请输入选项 (0-4): ").strip()

    if choice == "1":
        reorganizer.create_backup()
        reorganizer.create_new_structure()
        reorganizer.create_readmes()
        reorganizer.save_log()
        print("\n✅ 新目录结构已创建！")

    elif choice == "2":
        reorganizer.execute_migration(dry_run=True)
        reorganizer.save_log()
        print("\n✅ 预览完成！没有文件被移动。")

    elif choice == "3":
        confirm = input("\n⚠️  这将移动文件！确认执行？(yes/no): ").strip().lower()
        if confirm == "yes":
            reorganizer.create_backup()
            reorganizer.create_new_structure()
            reorganizer.create_readmes()
            reorganizer.execute_migration(dry_run=False)
            reorganizer.cleanup()
            reorganizer.save_log()
            print("\n🎉 迁移完成！")
        else:
            print("\n❌ 已取消")

    elif choice == "4":
        reorganizer.cleanup()
        reorganizer.save_log()
        print("\n✅ 清理完成！")

    else:
        print("\n👋 已退出")


if __name__ == "__main__":
    main()
