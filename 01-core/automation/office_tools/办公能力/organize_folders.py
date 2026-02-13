#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Downloads 文件夹中的文件夹整理脚本
功能：将 Downloads 文件夹中的文件夹按内容类型整理到 iCloud 目录结构中
"""

import os
import shutil
from datetime import datetime

def analyze_folder_content(folder_path):
    """分析文件夹内容，判断其类型"""
    try:
        items = os.listdir(folder_path)
        file_extensions = set()
        
        for item in items:
            item_path = os.path.join(folder_path, item)
            if os.path.isfile(item_path):
                ext = os.path.splitext(item)[1].lower()
                file_extensions.add(ext)
        
        # 根据文件类型判断文件夹类别
        if any(ext in ['.doc', '.docx', '.pdf'] for ext in file_extensions):
            return 'documents'
        elif any(ext in ['.xls', '.xlsx', '.csv'] for ext in file_extensions):
            return 'spreadsheets'
        elif any(ext in ['.ppt', '.pptx'] for ext in file_extensions):
            return 'presentations'
        elif any(ext in ['.jpg', '.jpeg', '.png', '.gif'] for ext in file_extensions):
            return 'images'
        elif any(ext in ['.mp4', '.avi', '.mov'] for ext in file_extensions):
            return 'videos'
        elif any(ext in ['.zip', '.rar', '.7z'] for ext in file_extensions):
            return 'archives'
        elif any(ext in ['.mmap', '.xmind'] for ext in file_extensions):
            return 'mindmaps'
        else:
            return 'others'
            
    except Exception:
        return 'others'

def organize_folders():
    """整理 Downloads 中的文件夹"""
    downloads_path = os.path.expanduser("~/Downloads")
    icloud_path = os.path.expanduser("~/Library/Mobile Documents/com~apple~CloudDocs")
    
    print(f"📁 Downloads 路径: {downloads_path}")
    print(f"☁️  iCloud 路径: {icloud_path}")
    print("=" * 50)
    
    # 目标目录映射
    target_mapping = {
        'documents': f"{icloud_path}/Work/30_Resources/Documents",
        'spreadsheets': f"{icloud_path}/Work/30_Resources/Spreadsheets",
        'presentations': f"{icloud_path}/Work/30_Resources/Presentations", 
        'images': f"{icloud_path}/Media/Photos/Exported",
        'videos': f"{icloud_path}/Media/Videos",
        'archives': f"{icloud_path}/Work/30_Resources/Archives",
        'mindmaps': f"{icloud_path}/Work/30_Resources/MindMaps",
        'others': f"{icloud_path}/Inbox/Others"
    }
    
    # 创建目标目录
    for dir_path in target_mapping.values():
        os.makedirs(dir_path, exist_ok=True)
    
    try:
        items = os.listdir(downloads_path)
    except PermissionError:
        print("❌ 没有权限访问 Downloads 目录!")
        return
    
    stats = {'total': 0, 'moved': 0, 'skipped': 0, 'errors': 0}
    
    for item in items:
        item_path = os.path.join(downloads_path, item)
        
        # 只处理文件夹
        if not os.path.isdir(item_path):
            continue
            
        stats['total'] += 1
        
        # 分析文件夹类型
        folder_type = analyze_folder_content(item_path)
        target_dir = target_mapping[folder_type]
        
        # 生成目标路径
        target_path = os.path.join(target_dir, item)
        
        # 如果目标已存在，添加时间戳
        if os.path.exists(target_path):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            new_name = f"{item}_{timestamp}"
            target_path = os.path.join(target_dir, new_name)
        
        try:
            shutil.move(item_path, target_path)
            print(f"✅ 移动文件夹: {item} → {folder_type}")
            stats['moved'] += 1
        except Exception as e:
            print(f"❌ 错误: {item} - {str(e)}")
            stats['errors'] += 1
    
    print("\n" + "=" * 50)
    print("📈 文件夹整理完成:")
    print(f"   总文件夹数: {stats['total']}")
    print(f"   成功移动: {stats['moved']}")
    print(f"   错误数量: {stats['errors']}")
    print("=" * 50)

if __name__ == "__main__":
    print("🚀 Downloads 文件夹整理工具")
    print("=" * 50)
    
    confirm = input("⚠️  此操作将移动 Downloads 文件夹中的所有文件夹，是否继续? (y/N): ")
    if confirm.lower() in ['y', 'yes', '是']:
        organize_folders()
    else:
        print("❌ 操作已取消")
