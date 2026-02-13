#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微信聊天记录分析工具
用于提取和分析微信聊天记录中的有价值信息
"""

import sqlite3
import os
import json
import re
from datetime import datetime
from collections import Counter, defaultdict
from pathlib import Path
import sys
import subprocess
import hashlib
from typing import List, Dict, Any, Optional

class WeChatAnalyzer:
    def __init__(self, base_path=None, analyze_all_users=False):
        """
        初始化微信分析器
        
        Args:
            base_path: 微信数据目录路径，如果为None则自动查找
            analyze_all_users: 是否分析所有用户目录
        """
        self.analyze_all_users = analyze_all_users
        
        if base_path is None:
            self.base_paths = self._find_wechat_paths()
            if not self.analyze_all_users:
                self.base_path = self.base_paths[0] if self.base_paths else None
            else:
                self.base_path = None  # 使用base_paths
        else:
            self.base_path = Path(base_path)
            self.base_paths = [self.base_path]
        
        self.message_db_paths = []
        self.contact_db_path = None
        self.session_db_path = None
        self._find_databases()
    
    def _find_wechat_paths(self):
        """自动查找所有微信数据目录"""
        home = Path.home()
        possible_paths = [
            home / "Library/Containers/com.tencent.xinWeChat/Data/Library/Application Support/com.tencent.xinWeChat/2.0b4.0.9",
        ]
        
        user_dirs = []
        for path in possible_paths:
            if path.exists():
                # 查找所有用户目录
                for subdir in path.iterdir():
                    if subdir.is_dir() and len(subdir.name) == 32:  # 用户目录通常是32位哈希
                        msg_path = subdir / "Message"
                        if msg_path.exists():
                            # 计算该目录的大小
                            try:
                                # 使用du命令获取目录大小（更准确）
                                result = subprocess.run(
                                    ['du', '-sk', str(subdir)],
                                    capture_output=True,
                                    text=True,
                                    timeout=10
                                )
                                if result.returncode == 0:
                                    size_kb = int(result.stdout.split()[0])
                                    user_dirs.append((path / subdir.name, size_kb))
                                else:
                                    user_dirs.append((path / subdir.name, 0))
                            except Exception:
                                user_dirs.append((path / subdir.name, 0))
        
        if not user_dirs:
            raise FileNotFoundError("未找到微信数据目录，请手动指定路径")
        
        # 按大小排序
        user_dirs.sort(key=lambda x: x[1], reverse=True)
        
        if not self.analyze_all_users:
            selected_path = user_dirs[0][0]
            size_mb = user_dirs[0][1] / 1024
            print(f"找到 {len(user_dirs)} 个用户目录，选择: {selected_path.name} (大小: {size_mb:.1f} MB)")
            return [selected_path]
        else:
            print(f"找到 {len(user_dirs)} 个用户目录，将分析所有目录")
            return [path for path, _ in user_dirs]
    
    def _find_databases(self):
        """查找所有数据库文件"""
        base_paths = self.base_paths if hasattr(self, 'base_paths') and self.base_paths else ([self.base_path] if self.base_path else [])
        
        for base_path in base_paths:
            if base_path is None:
                continue
            
            message_dir = base_path / "Message"
            if message_dir.exists():
                # 查找所有msg_*.db文件
                for db_file in message_dir.glob("msg_*.db"):
                    if db_file.is_file() and not db_file.name.endswith("-backup"):
                        if db_file not in self.message_db_paths:
                            self.message_db_paths.append(db_file)
            
            # 查找联系人数据库（只取第一个）
            if self.contact_db_path is None:
                contact_dir = base_path / "Contact"
                if contact_dir.exists():
                    contact_db = contact_dir / "wccontact_new2.db"
                    if contact_db.exists():
                        self.contact_db_path = contact_db
            
            # 查找会话数据库（只取第一个）
            if self.session_db_path is None:
                session_dir = base_path / "Session"
                if session_dir.exists():
                    session_db = session_dir / "session_new.db"
                    if session_db.exists():
                        self.session_db_path = session_db
    
    def _decrypt_key(self, db_path):
        """
        尝试获取数据库解密密钥
        微信Mac版数据库通常使用系统Keychain存储密钥
        """
        try:
            # 尝试从Keychain获取密钥
            # 微信Mac版使用特定的服务名称
            service = "com.tencent.xinWeChat"
            account = "WeChat"
            
            # 使用security命令从Keychain获取密码
            cmd = [
                'security', 'find-generic-password',
                '-s', service,
                '-a', account,
                '-w'
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
            if result.returncode == 0 and result.stdout.strip():
                return result.stdout.strip()
        except Exception as e:
            print(f"从Keychain获取密钥失败: {e}")
        
        return None
    
    def _decrypt_database(self, db_path):
        """
        尝试解密数据库
        微信Mac版数据库使用WCDB格式，需要特殊处理
        """
        # 这里需要实现WCDB解密逻辑
        # 可以使用一些开源工具如wechat-dump等
        return None
    
    def _try_connect_db(self, db_path):
        """尝试连接数据库"""
        try:
            # 检查文件是否是SQLite格式
            with open(db_path, 'rb') as f:
                header = f.read(16)
                # SQLite数据库通常以"SQLite format 3\000"开头
                if header.startswith(b'SQLite format 3'):
                    conn = sqlite3.connect(str(db_path))
                    return conn
                else:
                    # 可能是加密的数据库
                    print(f"数据库 {db_path.name} 可能是加密的（不是标准SQLite格式）")
                    return None
        except Exception as e:
            print(f"无法连接数据库 {db_path}: {e}")
            return None
    
    def get_tables(self, db_path):
        """获取数据库中的所有表"""
        conn = self._try_connect_db(db_path)
        if conn is None:
            return []
        
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = [row[0] for row in cursor.fetchall()]
            return tables
        except Exception as e:
            print(f"读取表列表失败: {e}")
            return []
        finally:
            conn.close()
    
    def analyze_message_structure(self):
        """分析消息数据库结构"""
        if not self.message_db_paths:
            print("未找到消息数据库文件")
            return None
        
        print(f"找到 {len(self.message_db_paths)} 个消息数据库文件")
        
        # 分析第一个数据库
        db_path = self.message_db_paths[0]
        print(f"\n分析数据库: {db_path.name}")
        
        conn = self._try_connect_db(db_path)
        if conn is None:
            return None
        
        try:
            cursor = conn.cursor()
            
            # 获取所有表
            tables = self.get_tables(db_path)
            print(f"\n数据库表: {tables}")
            
            # 尝试查找消息表（通常是Chat或Message相关）
            message_tables = [t for t in tables if 'chat' in t.lower() or 'message' in t.lower()]
            
            if message_tables:
                for table in message_tables:
                    print(f"\n分析表: {table}")
                    try:
                        cursor.execute(f"SELECT COUNT(*) FROM {table}")
                        count = cursor.fetchone()[0]
                        print(f"  记录数: {count}")
                        
                        # 获取表结构
                        cursor.execute(f"PRAGMA table_info({table})")
                        columns = cursor.fetchall()
                        print(f"  字段:")
                        for col in columns:
                            print(f"    - {col[1]} ({col[2]})")
                        
                        # 获取前几条记录示例
                        cursor.execute(f"SELECT * FROM {table} LIMIT 3")
                        rows = cursor.fetchall()
                        if rows:
                            print(f"  示例数据:")
                            for i, row in enumerate(rows[:2], 1):
                                print(f"    记录 {i}: {row[:5]}...")  # 只显示前5个字段
                    except Exception as e:
                        print(f"  分析表 {table} 时出错: {e}")
            
            return tables
            
        except Exception as e:
            print(f"分析数据库结构时出错: {e}")
            return None
        finally:
            conn.close()
    
    def extract_contacts(self):
        """提取联系人信息"""
        if self.contact_db_path is None or not self.contact_db_path.exists():
            print("未找到联系人数据库")
            return []
        
        conn = self._try_connect_db(self.contact_db_path)
        if conn is None:
            return []
        
        contacts = []
        try:
            cursor = conn.cursor()
            tables = self.get_tables(self.contact_db_path)
            print(f"联系人数据库表: {tables}")
            
            # 尝试查找联系人表
            contact_tables = [t for t in tables if 'contact' in t.lower() or 'friend' in t.lower()]
            
            for table in contact_tables:
                try:
                    cursor.execute(f"SELECT * FROM {table} LIMIT 100")
                    rows = cursor.fetchall()
                    contacts.extend(rows)
                except Exception:
                    pass
            
        except Exception as e:
            print(f"提取联系人时出错: {e}")
        finally:
            conn.close()
        
        return contacts
    
    def extract_messages(self, limit=1000):
        """提取聊天消息"""
        all_messages = []
        
        for db_path in self.message_db_paths:
            conn = self._try_connect_db(db_path)
            if conn is None:
                continue
            
            try:
                cursor = conn.cursor()
                tables = self.get_tables(db_path)
                
                # 查找消息表
                message_tables = [t for t in tables if 'chat' in t.lower() or 'message' in t.lower()]
                
                for table in message_tables:
                    try:
                        # 尝试获取消息
                        cursor.execute(f"SELECT * FROM {table} LIMIT {limit}")
                        rows = cursor.fetchall()
                        all_messages.extend(rows)
                        print(f"从 {db_path.name}.{table} 提取了 {len(rows)} 条消息")
                    except Exception as e:
                        print(f"从 {table} 提取消息失败: {e}")
            
            except Exception as e:
                print(f"处理数据库 {db_path} 时出错: {e}")
            finally:
                conn.close()
        
        return all_messages
    
    def analyze_keywords(self, messages, top_n=20):
        """分析关键词频率"""
        if not messages:
            return {}
        
        # 这里需要根据实际的消息格式来提取文本
        # 假设消息是元组格式，需要找到文本字段
        text_counter = Counter()
        
        # 尝试从消息中提取文本（需要根据实际数据库结构调整）
        for msg in messages:
            if isinstance(msg, (list, tuple)) and len(msg) > 0:
                # 尝试找到文本字段
                for field in msg:
                    if isinstance(field, str) and len(field) > 1:
                        # 简单的中文分词（可以使用jieba等库改进）
                        words = re.findall(r'[\u4e00-\u9fa5]+', field)
                        text_counter.update(words)
        
        return dict(text_counter.most_common(top_n))
    
    def analyze_message_temp_files(self):
        """分析MessageTemp目录中的文件"""
        base_paths = self.base_paths if hasattr(self, 'base_paths') and self.base_paths else ([self.base_path] if self.base_path else [])
        
        if not base_paths:
            return {}
        
        file_stats = {
            "总文件数": 0,
            "文件类型统计": Counter(),
            "文件大小统计": {"总大小": 0, "平均大小": 0},
            "文本文件内容": [],
            "图片文件": [],
            "视频文件": [],
            "文档文件": [],
            "分析的目录": []
        }
        
        text_extensions = {'.txt', '.md', '.log', '.json', '.xml', '.csv'}
        image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.heic'}
        video_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv'}
        doc_extensions = {'.pdf', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx'}
        
        total_size = 0
        file_count = 0
        
        # 分析所有用户目录
        for base_path in base_paths:
            message_temp_dir = base_path / "Message" / "MessageTemp"
            if not message_temp_dir.exists():
                continue
            
            print(f"\n分析MessageTemp目录: {message_temp_dir}")
            file_stats["分析的目录"].append(str(message_temp_dir))
            
            # 遍历所有文件
            for root, dirs, files in os.walk(message_temp_dir):
                for file in files:
                    file_path = Path(root) / file
                    try:
                        file_size = file_path.stat().st_size
                        total_size += file_size
                        file_count += 1
                        
                        ext = file_path.suffix.lower()
                        file_stats["文件类型统计"][ext] += 1
                        
                        # 分类文件
                        if ext in text_extensions:
                            file_stats["文档文件"].append({
                                "路径": str(file_path.relative_to(message_temp_dir)),
                                "大小": file_size,
                                "类型": "文本"
                            })
                            # 尝试读取文本内容
                            try:
                                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                                    content = f.read(1000)  # 只读前1000字符
                                    if content.strip():
                                        file_stats["文本文件内容"].append({
                                            "文件": file_path.name,
                                            "预览": content[:200] + "..." if len(content) > 200 else content
                                        })
                            except Exception:
                                pass
                        elif ext in image_extensions:
                            file_stats["图片文件"].append({
                                "路径": str(file_path.relative_to(message_temp_dir)),
                                "大小": file_size
                            })
                        elif ext in video_extensions:
                            file_stats["视频文件"].append({
                                "路径": str(file_path.relative_to(message_temp_dir)),
                                "大小": file_size
                            })
                        elif ext in doc_extensions:
                            file_stats["文档文件"].append({
                                "路径": str(file_path.relative_to(message_temp_dir)),
                                "大小": file_size,
                                "类型": "文档"
                            })
                    
                    except Exception as e:
                        continue
        
        file_stats["总文件数"] = file_count
        file_stats["文件大小统计"]["总大小"] = total_size
        file_stats["文件大小统计"]["平均大小"] = total_size / file_count if file_count > 0 else 0
        
        # 只保留前50个文本文件预览
        file_stats["文本文件内容"] = file_stats["文本文件内容"][:50]
        
        return file_stats
    
    def extract_keywords_from_files(self, file_stats):
        """从文件中提取关键词"""
        all_text = ""
        for text_file in file_stats.get("文本文件内容", []):
            all_text += text_file.get("预览", "") + " "
        
        if not all_text:
            return {}
        
        # 提取中文关键词
        words = re.findall(r'[\u4e00-\u9fa5]{2,}', all_text)
        keyword_counter = Counter(words)
        
        return dict(keyword_counter.most_common(30))
    
    def generate_report(self, output_file="wechat_report.json"):
        """生成分析报告"""
        print("\n" + "="*50)
        print("开始分析微信聊天记录...")
        print("="*50)
        
        report = {
            "分析时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "数据库路径": str(self.base_path),
            "消息数据库数量": len(self.message_db_paths),
        }
        
        # 分析数据库结构
        print("\n1. 分析数据库结构...")
        tables = self.analyze_message_structure()
        report["数据库表"] = tables
        
        # 提取联系人
        print("\n2. 提取联系人信息...")
        contacts = self.extract_contacts()
        report["联系人数量"] = len(contacts)
        
        # 提取消息
        print("\n3. 提取聊天消息...")
        messages = self.extract_messages(limit=5000)
        report["消息总数"] = len(messages)
        
        # 分析关键词
        if messages:
            print("\n4. 分析关键词...")
            keywords = self.analyze_keywords(messages)
            report["热门关键词"] = keywords
        
        # 分析MessageTemp文件
        print("\n5. 分析MessageTemp中的文件...")
        file_stats = self.analyze_message_temp_files()
        report["文件统计"] = {
            "总文件数": file_stats.get("总文件数", 0),
            "文件类型": dict(file_stats.get("文件类型统计", {})),
            "总大小_MB": round(file_stats.get("文件大小统计", {}).get("总大小", 0) / (1024*1024), 2),
            "文本文件数": len(file_stats.get("文本文件内容", [])),
            "图片文件数": len(file_stats.get("图片文件", [])),
            "视频文件数": len(file_stats.get("视频文件", [])),
        }
        
        # 从文件中提取关键词
        if file_stats.get("文本文件内容"):
            print("\n6. 从文件中提取关键词...")
            file_keywords = self.extract_keywords_from_files(file_stats)
            report["文件关键词"] = file_keywords
        
        # 保存报告
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        print(f"\n分析报告已保存到: {output_file}")
        print("\n" + "="*50)
        print("分析完成！")
        print("="*50)
        
        return report


def main():
    """主函数"""
    print("微信聊天记录分析工具")
    print("-" * 50)
    
    try:
        # 默认分析文件最多的用户目录
        analyzer = WeChatAnalyzer()
        report = analyzer.generate_report()
        
        # 打印摘要
        print("\n分析摘要:")
        print(f"  - 消息数据库: {report['消息数据库数量']} 个")
        print(f"  - 联系人数量: {report['联系人数量']}")
        print(f"  - 消息总数: {report['消息总数']}")
        
        if '文件统计' in report:
            fs = report['文件统计']
            print(f"\n文件统计:")
            print(f"  - 总文件数: {fs.get('总文件数', 0)}")
            print(f"  - 总大小: {fs.get('总大小_MB', 0)} MB")
            print(f"  - 文本文件: {fs.get('文本文件数', 0)}")
            print(f"  - 图片文件: {fs.get('图片文件数', 0)}")
            print(f"  - 视频文件: {fs.get('视频文件数', 0)}")
        
        if '热门关键词' in report and report['热门关键词']:
            print(f"\n热门关键词 (Top 10):")
            for i, (word, count) in enumerate(list(report['热门关键词'].items())[:10], 1):
                print(f"  {i}. {word}: {count}")
        
        if '文件关键词' in report and report['文件关键词']:
            print(f"\n文件中的关键词 (Top 10):")
            for i, (word, count) in enumerate(list(report['文件关键词'].items())[:10], 1):
                print(f"  {i}. {word}: {count}")
    
    except FileNotFoundError as e:
        print(f"错误: {e}")
        print("\n请手动指定微信数据目录路径:")
        print("analyzer = WeChatAnalyzer(base_path=Path('你的路径'))")
    except Exception as e:
        print(f"发生错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
