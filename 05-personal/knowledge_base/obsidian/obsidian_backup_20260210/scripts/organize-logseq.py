#!/usr/bin/env python3
"""
Logseq 自动整理脚本
功能：
1. 自动归档旧笔记
2. 整理标签
3. 清理空文件
4. 整理文件到对应目录
5. 更新索引页面
"""

import os
import re
import shutil
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict
import json

class LogseqOrganizer:
    def __init__(self, base_path):
        self.base_path = Path(base_path)
        self.journals_dir = self.base_path / "02_Daily Notes"
        self.projects_dir = self.base_path / "03_Projects"
        self.areas_dir = self.base_path / "04_Areas"
        self.resources_dir = self.base_path / "05_Resources"
        self.archive_dir = self.base_path / "06_Archive"
        self.inbox_dir = self.base_path / "01_Inbox"
        self.templates_dir = self.base_path / "00_Templates"
        
        # 归档规则：超过 90 天的项目自动归档
        self.archive_days = 90
        
    def get_file_metadata(self, file_path):
        """获取文件的元数据"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
            # 提取 frontmatter
            frontmatter = {}
            if content.startswith('---'):
                parts = content.split('---', 2)
                if len(parts) >= 3:
                    frontmatter_text = parts[1]
                    for line in frontmatter_text.split('\n'):
                        if ':' in line:
                            key, value = line.split(':', 1)
                            frontmatter[key.strip()] = value.strip().strip('"\'')
            
            # 提取标签
            tags = re.findall(r'#(\w+)', content)
            
            # 提取创建日期
            created = frontmatter.get('created', '')
            if not created:
                # 尝试从文件名提取日期
                date_match = re.search(r'(\d{4}-\d{2}-\d{2})', file_path.name)
                if date_match:
                    created = date_match.group(1)
            
            return {
                'frontmatter': frontmatter,
                'tags': tags,
                'created': created,
                'content': content,
                'size': len(content),
                'modified': datetime.fromtimestamp(file_path.stat().st_mtime)
            }
        except Exception as e:
            print(f"错误读取文件 {file_path}: {e}")
            return None
    
    def is_empty_file(self, file_path):
        """检查文件是否为空"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                # 移除 frontmatter
                if content.startswith('---'):
                    parts = content.split('---', 2)
                    if len(parts) >= 3:
                        content = parts[2].strip()
                return len(content) < 10  # 少于 10 个字符视为空
        except Exception:
            return False
    
    def should_archive(self, metadata):
        """判断是否应该归档"""
        if not metadata or not metadata.get('created'):
            return False
        
        try:
            created_date = datetime.strptime(metadata['created'], '%Y-%m-%d')
            days_old = (datetime.now() - created_date).days
            return days_old > self.archive_days
        except Exception:
            return False
    
    def organize_by_tags(self, file_path, metadata):
        """根据标签整理文件"""
        if not metadata or not metadata.get('tags'):
            return None
        
        tags = metadata['tags']
        
        # 标签到目录的映射
        tag_mapping = {
            'project': self.projects_dir,
            'area': self.areas_dir,
            'resource': self.resources_dir,
            'archive': self.archive_dir,
        }
        
        # 检查标签
        for tag in tags:
            tag_lower = tag.lower()
            if tag_lower in tag_mapping:
                return tag_mapping[tag_lower]
        
        return None
    
    def organize_inbox(self):
        """整理收件箱中的文件"""
        if not self.inbox_dir.exists():
            return
        
        moved_count = 0
        for file_path in self.inbox_dir.glob('*.md'):
            if file_path.name.startswith('.'):
                continue
            
            metadata = self.get_file_metadata(file_path)
            if not metadata:
                continue
            
            # 根据标签移动到对应目录
            target_dir = self.organize_by_tags(file_path, metadata)
            
            if target_dir:
                target_dir.mkdir(parents=True, exist_ok=True)
                target_path = target_dir / file_path.name
                
                # 避免覆盖
                if target_path.exists():
                    target_path = target_dir / f"{file_path.stem}_{datetime.now().strftime('%Y%m%d')}{file_path.suffix}"
                
                shutil.move(str(file_path), str(target_path))
                print(f"移动: {file_path.name} -> {target_dir.name}/")
                moved_count += 1
        
        return moved_count
    
    def archive_old_files(self):
        """归档旧文件"""
        archived_count = 0
        
        # 检查项目目录
        for file_path in self.projects_dir.glob('*.md'):
            if file_path.name.startswith('.'):
                continue
            
            metadata = self.get_file_metadata(file_path)
            if self.should_archive(metadata):
                self.archive_dir.mkdir(parents=True, exist_ok=True)
                target_path = self.archive_dir / file_path.name
                
                if target_path.exists():
                    target_path = self.archive_dir / f"{file_path.stem}_{datetime.now().strftime('%Y%m%d')}{file_path.suffix}"
                
                shutil.move(str(file_path), str(target_path))
                print(f"归档: {file_path.name}")
                archived_count += 1
        
        return archived_count
    
    def clean_empty_files(self):
        """清理空文件"""
        cleaned_count = 0
        
        for dir_path in [self.inbox_dir, self.projects_dir, self.areas_dir, self.resources_dir]:
            if not dir_path.exists():
                continue
            
            for file_path in dir_path.glob('*.md'):
                if file_path.name.startswith('.'):
                    continue
                
                if self.is_empty_file(file_path):
                    # 移动到归档或删除
                    print(f"清理空文件: {file_path.name}")
                    file_path.unlink()
                    cleaned_count += 1
        
        return cleaned_count
    
    def collect_tags(self):
        """收集所有标签并统计"""
        tag_stats = defaultdict(int)
        
        for dir_path in [self.projects_dir, self.areas_dir, self.resources_dir, 
                         self.journals_dir, self.inbox_dir]:
            if not dir_path.exists():
                continue
            
            for file_path in dir_path.glob('*.md'):
                if file_path.name.startswith('.'):
                    continue
                
                metadata = self.get_file_metadata(file_path)
                if metadata and metadata.get('tags'):
                    for tag in metadata['tags']:
                        tag_stats[tag] += 1
        
        return dict(sorted(tag_stats.items(), key=lambda x: x[1], reverse=True))
    
    def update_index(self):
        """更新索引页面的标签统计"""
        index_path = self.base_path / "00_HOME" / "Index.md"
        if not index_path.exists():
            return
        
        tag_stats = self.collect_tags()
        
        with open(index_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 更新标签统计部分
        tag_section = "### 🏷️ 标签统计\n\n"
        for tag, count in list(tag_stats.items())[:20]:  # 显示前 20 个
            tag_section += f"- #{tag} ({count})\n"
        
        # 替换标签统计部分
        pattern = r'### 🏷️ 标签统计.*?(?=##|\Z)'
        if re.search(pattern, content, re.DOTALL):
            content = re.sub(pattern, tag_section + '\n', content, flags=re.DOTALL)
        else:
            # 如果没有标签统计部分，添加到统计信息部分
            stats_pattern = r'(## 📊 统计信息.*?)(\n---|\Z)'
            replacement = r'\1\n\n' + tag_section + r'\2'
            content = re.sub(stats_pattern, replacement, content, flags=re.DOTALL)
        
        with open(index_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"更新索引页面: {len(tag_stats)} 个标签")
    
    def organize_all(self):
        """执行所有整理操作"""
        print("=" * 50)
        print("Logseq 自动整理开始")
        print("=" * 50)
        print()
        
        results = {
            'inbox_organized': 0,
            'archived': 0,
            'cleaned': 0,
            'tags_found': 0
        }
        
        # 整理收件箱
        print("📥 整理收件箱...")
        results['inbox_organized'] = self.organize_inbox()
        print(f"   移动了 {results['inbox_organized']} 个文件\n")
        
        # 归档旧文件
        print("📦 归档旧文件...")
        results['archived'] = self.archive_old_files()
        print(f"   归档了 {results['archived']} 个文件\n")
        
        # 清理空文件
        print("🧹 清理空文件...")
        results['cleaned'] = self.clean_empty_files()
        print(f"   清理了 {results['cleaned']} 个空文件\n")
        
        # 更新索引
        print("📊 更新索引页面...")
        tag_stats = self.collect_tags()
        results['tags_found'] = len(tag_stats)
        self.update_index()
        print()
        
        # 输出统计
        print("=" * 50)
        print("整理完成！")
        print("=" * 50)
        print(f"收件箱整理: {results['inbox_organized']} 个文件")
        print(f"归档文件: {results['archived']} 个文件")
        print(f"清理空文件: {results['cleaned']} 个文件")
        print(f"发现标签: {results['tags_found']} 个")
        print()
        
        return results

def main():
    # 获取脚本所在目录的父目录（知识库根目录）
    script_dir = Path(__file__).parent
    base_path = script_dir.parent
    
    organizer = LogseqOrganizer(base_path)
    organizer.organize_all()

if __name__ == '__main__':
    main()
