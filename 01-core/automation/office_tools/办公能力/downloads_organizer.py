#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Downloads 文件夹自动整理脚本
功能：将 Downloads 文件夹中的文件按类型自动分类整理到 iCloud 目录结构中
"""

import os
import shutil
import time
from datetime import datetime
from pathlib import Path

def get_file_category(filename):
    """根据文件名和扩展名判断文件类别"""
    name = filename.lower()
    ext = os.path.splitext(filename)[1].lower()
    
    # 临时文件
    if name.startswith('~$') or name.startswith('.~'):
        return 'temp'
    
    # 系统文件
    if name in ['.ds_store', 'thumbs.db', 'desktop.ini', '.localized']:
        return 'system'
    
    # 文档文件
    if ext in ['.doc', '.docx', '.pdf', '.txt', '.rtf']:
        return 'documents'
    
    # 表格文件
    if ext in ['.xls', '.xlsx', '.csv']:
        return 'spreadsheets'
    
    # 演示文件
    if ext in ['.ppt', '.pptx']:
        return 'presentations'
    
    # 图片文件
    if ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.svg']:
        return 'images'
    
    # 视频文件
    if ext in ['.mp4', '.avi', '.mov', '.wmv', '.flv', '.mkv']:
        return 'videos'
    
    # 音频文件
    if ext in ['.mp3', '.wav', '.flac', '.aac', '.m4a']:
        return 'audio'
    
    # 压缩文件
    if ext in ['.zip', '.rar', '.7z', '.tar', '.gz']:
        return 'archives'
    
    # 思维导图文件
    if ext in ['.mmap', '.xmind', '.mind']:
        return 'mindmaps'
    
    # 其他文件
    return 'others'

def create_target_directories(icloud_path):
    """创建目标目录结构"""
    directories = {
        'documents': f"{icloud_path}/Work/30_Resources/Documents",
        'spreadsheets': f"{icloud_path}/Work/30_Resources/Spreadsheets", 
        'presentations': f"{icloud_path}/Work/30_Resources/Presentations",
        'images': f"{icloud_path}/Media/Photos/Exported",
        'videos': f"{icloud_path}/Media/Videos",
        'audio': f"{icloud_path}/Media/Audio",
        'archives': f"{icloud_path}/Work/30_Resources/Archives",
        'mindmaps': f"{icloud_path}/Work/30_Resources/MindMaps",
        'others': f"{icloud_path}/Inbox/Others",
        'temp': f"{icloud_path}/Inbox/Temp",
        'system': f"{icloud_path}/Inbox/System"
    }
    
    for dir_path in directories.values():
        os.makedirs(dir_path, exist_ok=True)
        print(f"✅ 创建目录: {dir_path}")
    
    return directories

def organize_downloads():
    """主整理函数"""
    # 获取路径
    downloads_path = os.path.expanduser("~/Downloads")
    icloud_path = os.path.expanduser("~/Library/Mobile Documents/com~apple~CloudDocs")
    
    print(f"📁 Downloads 路径: {downloads_path}")
    print(f"☁️  iCloud 路径: {icloud_path}")
    print("=" * 50)
    
    # 检查路径是否存在
    if not os.path.exists(downloads_path):
        print("❌ Downloads 目录不存在!")
        return
    
    if not os.path.exists(icloud_path):
        print("❌ iCloud Drive 目录不存在!")
        return
    
    # 创建目标目录
    target_dirs = create_target_directories(icloud_path)
    
    # 获取 Downloads 中的所有文件
    try:
        items = os.listdir(downloads_path)
    except PermissionError:
        print("❌ 没有权限访问 Downloads 目录!")
        return
    
    # 统计信息
    stats = {
        'total': len(items),
        'moved': 0,
        'skipped': 0,
        'errors': 0
    }
    
    print(f"\n📊 开始整理 {stats['total']} 个项目...")
    print("=" * 50)
    
    for item in items:
        item_path = os.path.join(downloads_path, item)
        
        # 跳过目录（暂时不处理文件夹）
        if os.path.isdir(item_path):
            print(f"⏭️  跳过目录: {item}")
            stats['skipped'] += 1
            continue
        
        # 获取文件类别
        category = get_file_category(item)
        target_dir = target_dirs[category]
        
        # 生成目标路径
        target_path = os.path.join(target_dir, item)
        
        # 如果目标文件已存在，添加时间戳
        if os.path.exists(target_path):
            name, ext = os.path.splitext(item)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            new_name = f"{name}_{timestamp}{ext}"
            target_path = os.path.join(target_dir, new_name)
        
        try:
            # 移动文件
            shutil.move(item_path, target_path)
            print(f"✅ 移动: {item} → {category}")
            stats['moved'] += 1
            
        except Exception as e:
            print(f"❌ 错误: {item} - {str(e)}")
            stats['errors'] += 1
    
    # 输出统计结果
    print("\n" + "=" * 50)
    print("📈 整理完成统计:")
    print(f"   总项目数: {stats['total']}")
    print(f"   成功移动: {stats['moved']}")
    print(f"   跳过项目: {stats['skipped']}")
    print(f"   错误数量: {stats['errors']}")
    print("=" * 50)

if __name__ == "__main__":
    print("🚀 Downloads 文件夹自动整理工具")
    print("=" * 50)
    
    # 询问用户确认
    confirm = input("⚠️  此操作将移动 Downloads 文件夹中的所有文件，是否继续? (y/N): ")
    if confirm.lower() in ['y', 'yes', '是']:
        organize_downloads()
    else:
        print("❌ 操作已取消")
