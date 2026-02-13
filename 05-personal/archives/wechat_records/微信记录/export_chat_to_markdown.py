#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
提取所有文字聊天记录并导出为Markdown格式
"""

import json
import re
from pathlib import Path
from datetime import datetime
from collections import defaultdict
import subprocess

class ChatMarkdownExporter:
    def __init__(self, group_name="中易负责人"):
        self.group_name = group_name
        self.home = Path.home()
        self.wechat_base = self.home / "Library/Containers/com.tencent.xinWeChat/Data/Library/Application Support/com.tencent.xinWeChat/2.0b4.0.9"
        self.extracted_texts = []
        self.file_contents = []
        
    def extract_text_from_file(self, file_path):
        """从文件中提取文本内容"""
        file_path = Path(file_path)
        if not file_path.exists():
            return None
        
        ext = file_path.suffix.lower()
        content = None
        
        try:
            if ext == '.txt':
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
            
            elif ext in ['.docx', '.doc']:
                # 尝试使用textutil或python-docx
                try:
                    result = subprocess.run(
                        ['textutil', '-convert', 'txt', '-stdout', str(file_path)],
                        capture_output=True,
                        text=True,
                        timeout=10
                    )
                    if result.returncode == 0:
                        content = result.stdout
                except Exception:
                    pass
            
            elif ext == '.pdf':
                # 尝试使用pdftotext
                try:
                    result = subprocess.run(
                        ['pdftotext', str(file_path), '-'],
                        capture_output=True,
                        text=True,
                        timeout=10
                    )
                    if result.returncode == 0:
                        content = result.stdout
                except Exception:
                    pass
            
            elif ext == '.xlsx' or ext == '.xls':
                # Excel文件，尝试使用textutil
                try:
                    result = subprocess.run(
                        ['textutil', '-convert', 'txt', '-stdout', str(file_path)],
                        capture_output=True,
                        text=True,
                        timeout=10
                    )
                    if result.returncode == 0:
                        content = result.stdout
                except Exception:
                    pass
            
            elif ext in ['.json', '.xml', '.csv']:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
        
        except Exception as e:
            print(f"  提取 {file_path.name} 时出错: {e}")
            return None
        
        return content
    
    def find_all_text_files(self):
        """查找所有可能包含聊天记录的文件"""
        print("搜索所有文本文件...")
        
        text_files = []
        user_dirs = []
        
        # 查找所有用户目录
        if self.wechat_base.exists():
            for subdir in self.wechat_base.iterdir():
                if subdir.is_dir() and len(subdir.name) == 32:
                    user_dirs.append(subdir)
        
        # 在MessageTemp中查找文本文件
        for user_dir in user_dirs:
            message_temp = user_dir / "Message" / "MessageTemp"
            if not message_temp.exists():
                continue
            
            print(f"  搜索目录: {message_temp}")
            
            # 查找所有文本相关文件
            for root, dirs, files in os.walk(message_temp):
                for file in files:
                    file_path = Path(root) / file
                    ext = file_path.suffix.lower()
                    
                    # 检查是否与中易相关
                    filename = file_path.name
                    if '中易' in filename or self.group_name in filename:
                        if ext in ['.txt', '.docx', '.doc', '.pdf', '.xlsx', '.xls', '.json', '.xml', '.csv']:
                            text_files.append(file_path)
        
        print(f"找到 {len(text_files)} 个文本文件")
        return text_files
    
    def extract_from_extracted_files(self):
        """从已提取的文件中提取文本"""
        extracted_dir = Path("中易负责人群聊记录")
        if not extracted_dir.exists():
            return []
        
        print(f"\n从已提取的文件中提取文本: {extracted_dir}")
        
        text_contents = []
        
        for file_path in extracted_dir.rglob('*'):
            if not file_path.is_file():
                continue
            
            ext = file_path.suffix.lower()
            if ext not in ['.txt', '.docx', '.doc', '.pdf', '.xlsx', '.xls', '.json', '.xml', '.csv', '.md']:
                continue
            
            print(f"  提取: {file_path.name}")
            content = self.extract_text_from_file(file_path)
            
            if content and content.strip():
                text_contents.append({
                    "文件名": file_path.name,
                    "路径": str(file_path),
                    "内容": content.strip(),
                    "大小": len(content),
                    "类型": ext
                })
        
        return text_contents
    
    def search_chat_messages_in_files(self):
        """在文件中搜索可能的聊天记录"""
        print("\n搜索可能的聊天记录...")
        
        chat_messages = []
        user_dirs = []
        
        if self.wechat_base.exists():
            for subdir in self.wechat_base.iterdir():
                if subdir.is_dir() and len(subdir.name) == 32:
                    user_dirs.append(subdir)
        
        # 搜索文本文件中的聊天内容
        for user_dir in user_dirs:
            message_temp = user_dir / "Message" / "MessageTemp"
            if not message_temp.exists():
                continue
            
            for root, dirs, files in os.walk(message_temp):
                for file in files:
                    file_path = Path(root) / file
                    if file_path.suffix.lower() == '.txt':
                        try:
                            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                                content = f.read()
                                # 查找可能的聊天记录模式
                                if self.is_chat_content(content):
                                    chat_messages.append({
                                        "文件": file_path.name,
                                        "路径": str(file_path),
                                        "内容": content
                                    })
                        except Exception:
                            pass
        
        return chat_messages
    
    def is_chat_content(self, content):
        """判断内容是否可能是聊天记录"""
        # 简单的启发式判断
        patterns = [
            r'\d{4}[-/]\d{1,2}[-/]\d{1,2}',  # 日期
            r'\d{1,2}:\d{2}',  # 时间
            r'[：:]\s*',  # 冒号（可能是发言者）
        ]
        
        matches = sum(1 for pattern in patterns if re.search(pattern, content))
        return matches >= 2 and len(content) > 50
    
    def generate_markdown(self, output_file="中易负责人聊天记录.md"):
        """生成Markdown格式的聊天记录"""
        print("\n" + "="*60)
        print("开始提取聊天记录并生成Markdown...")
        print("="*60)
        
        md_lines = []
        
        # 标题
        md_lines.append(f"# {self.group_name} 聊天记录")
        md_lines.append("")
        md_lines.append(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        md_lines.append("")
        md_lines.append("---")
        md_lines.append("")
        
        # 从已提取的文件中提取文本
        print("\n1. 从已提取的文件中提取文本...")
        file_contents = self.extract_from_extracted_files()
        
        if file_contents:
            md_lines.append("## 文件内容提取")
            md_lines.append("")
            
            for i, file_info in enumerate(file_contents, 1):
                md_lines.append(f"### {i}. {file_info['文件名']}")
                md_lines.append("")
                md_lines.append(f"**文件类型**: {file_info['类型']}  |  **大小**: {file_info['大小']} 字符")
                md_lines.append("")
                md_lines.append("```")
                # 限制内容长度，避免Markdown文件过大
                content = file_info['内容']
                if len(content) > 5000:
                    content = content[:5000] + "\n\n... (内容过长，已截断) ..."
                md_lines.append(content)
                md_lines.append("```")
                md_lines.append("")
                md_lines.append("---")
                md_lines.append("")
        
        # 搜索聊天记录
        print("\n2. 搜索聊天记录...")
        chat_messages = self.search_chat_messages_in_files()
        
        if chat_messages:
            md_lines.append("## 聊天记录")
            md_lines.append("")
            
            for i, msg in enumerate(chat_messages, 1):
                md_lines.append(f"### 记录 {i}: {msg['文件']}")
                md_lines.append("")
                md_lines.append("```")
                content = msg['内容']
                if len(content) > 10000:
                    content = content[:10000] + "\n\n... (内容过长，已截断) ..."
                md_lines.append(content)
                md_lines.append("```")
                md_lines.append("")
                md_lines.append("---")
                md_lines.append("")
        
        # 从MessageTemp中提取所有文本文件
        print("\n3. 从MessageTemp中提取所有文本文件...")
        all_text_files = self.find_all_text_files()
        
        extracted_count = 0
        if all_text_files:
            md_lines.append("## 其他文本文件内容")
            md_lines.append("")
            
            for file_path in all_text_files[:50]:  # 限制数量
                print(f"  提取: {file_path.name}")
                content = self.extract_text_from_file(file_path)
                
                if content and content.strip():
                    extracted_count += 1
                    md_lines.append(f"### {file_path.name}")
                    md_lines.append("")
                    md_lines.append(f"**路径**: `{file_path}`")
                    md_lines.append("")
                    md_lines.append("```")
                    # 限制内容长度
                    if len(content) > 5000:
                        content = content[:5000] + "\n\n... (内容过长，已截断) ..."
                    md_lines.append(content)
                    md_lines.append("```")
                    md_lines.append("")
                    md_lines.append("---")
                    md_lines.append("")
        
        # 添加统计信息
        md_lines.append("## 统计信息")
        md_lines.append("")
        md_lines.append(f"- **提取的文件数**: {len(file_contents)}")
        md_lines.append(f"- **聊天记录数**: {len(chat_messages)}")
        md_lines.append(f"- **其他文本文件**: {extracted_count}")
        md_lines.append(f"- **总计文本内容**: {len(file_contents) + len(chat_messages) + extracted_count} 项")
        md_lines.append("")
        md_lines.append("---")
        md_lines.append("")
        md_lines.append(f"*报告生成于 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")
        
        # 写入文件
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(md_lines))
        
        print(f"\nMarkdown文件已生成: {output_file}")
        print(f"  总行数: {len(md_lines)}")
        print(f"  文件大小: {Path(output_file).stat().st_size / 1024:.2f} KB")
        
        return output_file

import os

def main():
    """主函数"""
    print("="*60)
    print("聊天记录Markdown导出工具")
    print("="*60)
    
    try:
        exporter = ChatMarkdownExporter(group_name="中易负责人")
        output_file = exporter.generate_markdown()
        
        print("\n" + "="*60)
        print("导出完成！")
        print("="*60)
        print(f"输出文件: {output_file}")
        print("="*60)
        
    except Exception as e:
        print(f"发生错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
