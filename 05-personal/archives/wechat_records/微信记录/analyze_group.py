#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
分析特定微信群聊记录
专门用于分析"中易负责人"群的交流记录
"""

import sqlite3
import os
import json
import re
from datetime import datetime
from collections import Counter, defaultdict
from pathlib import Path
import subprocess
import shutil

class GroupAnalyzer:
    def __init__(self, group_name="中易负责人"):
        """
        初始化群聊分析器
        
        Args:
            group_name: 要分析的群名称
        """
        self.group_name = group_name
        self.home = Path.home()
        self.wechat_base = self.home / "Library/Containers/com.tencent.xinWeChat/Data/Library/Application Support/com.tencent.xinWeChat/2.0b4.0.9"
        self.user_dirs = []
        self.group_db_paths = []
        self.message_db_paths = []
        self.session_db_paths = []
        self.related_files = []
        
        self._find_user_dirs()
        self._find_group_databases()
        self._find_related_files()
    
    def _find_user_dirs(self):
        """查找所有用户目录"""
        if not self.wechat_base.exists():
            return
        
        for subdir in self.wechat_base.iterdir():
            if subdir.is_dir() and len(subdir.name) == 32:
                group_dir = subdir / "Group"
                if group_dir.exists():
                    self.user_dirs.append(subdir)
    
    def _find_group_databases(self):
        """查找群数据库文件"""
        for user_dir in self.user_dirs:
            group_db = user_dir / "Group" / "group_new.db"
            if group_db.exists():
                self.group_db_paths.append(group_db)
            
            # 查找消息数据库
            message_dir = user_dir / "Message"
            if message_dir.exists():
                for db_file in message_dir.glob("msg_*.db"):
                    if db_file.is_file() and not db_file.name.endswith("-backup"):
                        if db_file not in self.message_db_paths:
                            self.message_db_paths.append(db_file)
            
            # 查找会话数据库
            session_db = user_dir / "Session" / "session_new.db"
            if session_db.exists():
                self.session_db_paths.append(session_db)
    
    def _find_related_files(self):
        """查找与群相关的文件"""
        print(f"\n搜索与'{self.group_name}'相关的文件...")
        
        for user_dir in self.user_dirs:
            message_temp = user_dir / "Message" / "MessageTemp"
            if not message_temp.exists():
                continue
            
            # 搜索文本文件
            for root, dirs, files in os.walk(message_temp):
                for file in files:
                    file_path = Path(root) / file
                    try:
                        # 检查文件名
                        if self.group_name in file or "中易" in file:
                            self.related_files.append({
                                "路径": str(file_path),
                                "类型": "文件名匹配",
                                "大小": file_path.stat().st_size
                            })
                        # 检查文本文件内容
                        elif file_path.suffix.lower() in ['.txt', '.docx', '.xlsx', '.csv', '.json']:
                            try:
                                if file_path.suffix == '.txt':
                                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                                        content = f.read(5000)
                                        if self.group_name in content or "中易" in content:
                                            self.related_files.append({
                                                "路径": str(file_path),
                                                "类型": "内容匹配",
                                                "大小": file_path.stat().st_size,
                                                "预览": content[:500]
                                            })
                            except Exception:
                                pass
                    except Exception:
                        continue
        
        print(f"找到 {len(self.related_files)} 个相关文件")
    
    def _try_connect_db(self, db_path):
        """尝试连接数据库"""
        try:
            with open(db_path, 'rb') as f:
                header = f.read(16)
                if header.startswith(b'SQLite format 3'):
                    conn = sqlite3.connect(str(db_path))
                    return conn
        except Exception:
            pass
        return None
    
    def analyze_group_database(self):
        """分析群数据库"""
        print(f"\n分析群数据库...")
        group_info = []
        
        for group_db in self.group_db_paths:
            conn = self._try_connect_db(group_db)
            if conn is None:
                print(f"  无法打开数据库: {group_db.name} (可能已加密)")
                continue
            
            try:
                cursor = conn.cursor()
                
                # 获取所有表
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
                tables = [row[0] for row in cursor.fetchall()]
                print(f"  数据库 {group_db.name} 包含表: {tables}")
                
                # 尝试查找群信息
                for table in tables:
                    try:
                        # 获取表结构
                        cursor.execute(f"PRAGMA table_info({table})")
                        columns = cursor.fetchall()
                        col_names = [col[1] for col in columns]
                        
                        # 尝试查找包含群名称的字段
                        cursor.execute(f"SELECT * FROM {table} LIMIT 100")
                        rows = cursor.fetchall()
                        
                        for row in rows:
                            row_dict = dict(zip(col_names, row))
                            row_str = str(row_dict).lower()
                            if self.group_name.lower() in row_str or "中易" in row_str:
                                group_info.append({
                                    "表": table,
                                    "数据": row_dict
                                })
                    except Exception as e:
                        continue
                
            except Exception as e:
                print(f"  分析数据库时出错: {e}")
            finally:
                conn.close()
        
        return group_info
    
    def analyze_session_database(self):
        """分析会话数据库"""
        print(f"\n分析会话数据库...")
        session_info = []
        
        for session_db in self.session_db_paths:
            conn = self._try_connect_db(session_db)
            if conn is None:
                continue
            
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
                tables = [row[0] for row in cursor.fetchall()]
                
                for table in tables:
                    try:
                        cursor.execute(f"SELECT * FROM {table} LIMIT 1000")
                        rows = cursor.fetchall()
                        
                        # 获取列名
                        cursor.execute(f"PRAGMA table_info({table})")
                        columns = cursor.fetchall()
                        col_names = [col[1] for col in columns]
                        
                        for row in rows:
                            row_dict = dict(zip(col_names, row))
                            row_str = str(row_dict).lower()
                            if self.group_name.lower() in row_str or "中易" in row_str:
                                session_info.append({
                                    "表": table,
                                    "数据": row_dict
                                })
                    except Exception:
                        pass
            except Exception:
                pass
            finally:
                if conn:
                    conn.close()
        
        return session_info
    
    def extract_group_files(self, output_dir="中易负责人群聊记录"):
        """提取群相关文件到输出目录"""
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        print(f"\n提取文件到: {output_path}")
        
        extracted_files = []
        
        for file_info in self.related_files:
            source_path = Path(file_info["路径"])
            if not source_path.exists():
                continue
            
            # 创建相对路径
            rel_path = source_path.name
            dest_path = output_path / rel_path
            
            # 如果文件已存在，添加序号
            counter = 1
            while dest_path.exists():
                name_parts = source_path.stem, source_path.suffix
                dest_path = output_path / f"{name_parts[0]}_{counter}{name_parts[1]}"
                counter += 1
            
            try:
                shutil.copy2(source_path, dest_path)
                extracted_files.append({
                    "源文件": str(source_path),
                    "目标文件": str(dest_path),
                    "大小": file_info["大小"]
                })
                print(f"  已复制: {source_path.name}")
            except Exception as e:
                print(f"  复制失败 {source_path.name}: {e}")
        
        return extracted_files
    
    def generate_report(self, output_file="中易负责人群聊分析报告.json"):
        """生成分析报告"""
        print("\n" + "="*60)
        print(f"开始分析'{self.group_name}'群聊记录...")
        print("="*60)
        
        report = {
            "分析时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "群名称": self.group_name,
            "用户目录数": len(self.user_dirs),
            "群数据库数": len(self.group_db_paths),
            "消息数据库数": len(self.message_db_paths),
            "会话数据库数": len(self.session_db_paths),
            "相关文件数": len(self.related_files)
        }
        
        # 分析群数据库
        group_info = self.analyze_group_database()
        report["群数据库信息"] = group_info
        
        # 分析会话数据库
        session_info = self.analyze_session_database()
        report["会话信息"] = session_info
        
        # 相关文件信息
        report["相关文件"] = self.related_files[:100]  # 只保存前100个
        
        # 提取文件
        print(f"\n提取相关文件...")
        extracted = self.extract_group_files()
        report["已提取文件"] = extracted
        
        # 保存报告
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2, default=str)
        
        print(f"\n分析报告已保存到: {output_file}")
        print("="*60)
        
        return report


def main():
    """主函数"""
    print("="*60)
    print("微信群聊记录分析工具 - 中易负责人")
    print("="*60)
    
    try:
        analyzer = GroupAnalyzer(group_name="中易负责人")
        report = analyzer.generate_report()
        
        # 打印摘要
        print("\n" + "="*60)
        print("分析摘要")
        print("="*60)
        print(f"群名称: {report['群名称']}")
        print(f"用户目录数: {report['用户目录数']}")
        print(f"群数据库数: {report['群数据库数']}")
        print(f"消息数据库数: {report['消息数据库数']}")
        print(f"相关文件数: {report['相关文件数']}")
        print(f"已提取文件数: {len(report.get('已提取文件', []))}")
        
        if report.get('相关文件'):
            print(f"\n相关文件示例 (前10个):")
            for i, file_info in enumerate(report['相关文件'][:10], 1):
                print(f"  {i}. {Path(file_info['路径']).name} ({file_info.get('类型', '未知')})")
        
        print("\n" + "="*60)
        print("分析完成！")
        print("="*60)
        print(f"详细报告: 中易负责人群聊分析报告.json")
        print(f"提取的文件目录: 中易负责人群聊记录/")
        print("="*60)
        
    except Exception as e:
        print(f"发生错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
