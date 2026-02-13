#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NotePlan 桥接脚本
提供 URL Scheme 封装和文件操作功能
"""

import os
import re
import urllib.parse
import webbrowser
import logging
from typing import List, Dict, Optional
from datetime import datetime, date, timedelta
from pathlib import Path
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class NotePlanBridge:
    """NotePlan 桥接类"""
    
    def __init__(self):
        self.vault_path = os.getenv('NOTEPLAN_VAULT_PATH')
        if not self.vault_path:
            logger.warning("未配置 NOTEPLAN_VAULT_PATH，将使用 URL Scheme 模式")
            self.vault_path = None
    
    def add_todo(self, title: str, date_str: Optional[str] = None, 
                 priority: str = "", project: str = "") -> bool:
        """添加待办事项"""
        if not date_str:
            date_str = date.today().isoformat()
        
        # 构建待办标题
        todo_title = title
        if priority:
            todo_title = f"({priority}) {todo_title}"
        if project:
            todo_title = f"{todo_title} · {project}"
        
        # URL 编码
        encoded_todo = urllib.parse.quote(todo_title)
        encoded_date = urllib.parse.quote(date_str)
        
        # 构建 URL Scheme
        url = f"noteplan://x-callback-url/addTodo?noteDate={encoded_date}&todo={encoded_todo}"
        
        try:
            webbrowser.open(url)
            logger.info(f"已添加待办: {todo_title}")
            return True
        except Exception as e:
            logger.error(f"添加待办失败: {e}")
            return False
    
    def append_to_note(self, text: str, date_str: Optional[str] = None) -> bool:
        """追加文本到指定日期的笔记"""
        if not date_str:
            date_str = date.today().isoformat()
        
        encoded_text = urllib.parse.quote(text)
        encoded_date = urllib.parse.quote(date_str)
        
        url = f"noteplan://x-callback-url/append?noteDate={encoded_date}&text={encoded_text}"
        
        try:
            webbrowser.open(url)
            logger.info(f"已追加文本到 {date_str}")
            return True
        except Exception as e:
            logger.error(f"追加文本失败: {e}")
            return False
    
    def open_note(self, date_str: Optional[str] = None) -> bool:
        """打开指定日期的笔记"""
        if not date_str:
            date_str = date.today().isoformat()
        
        encoded_date = urllib.parse.quote(date_str)
        url = f"noteplan://x-callback-url/openNote?noteDate={encoded_date}"
        
        try:
            webbrowser.open(url)
            logger.info(f"已打开笔记: {date_str}")
            return True
        except Exception as e:
            logger.error(f"打开笔记失败: {e}")
            return False
    
    def create_today_template(self, tasks: List[Dict], date_str: Optional[str] = None) -> str:
        """创建今日模板"""
        if not date_str:
            date_str = date.today().isoformat()
        
        # 解析日期
        note_date = datetime.strptime(date_str, "%Y-%m-%d")
        weekday = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"][note_date.weekday()]
        
        # 构建模板
        template = f"""# Today — {date_str} {weekday}

## Today Focus
"""
        
        # 添加任务
        for task in tasks:
            priority = task.get('Priority', '')
            title = task.get('Title', '')
            project = task.get('Project', [{}])[0].get('text', '') if task.get('Project') else ''
            due = task.get('Due', '')
            
            task_line = f"- [ ] {title}"
            if priority:
                task_line = f"- [ ] ({priority}) {title}"
            if project:
                task_line = f"{task_line} · {project}"
            if due:
                task_line = f"{task_line} (due: {due})"
            
            template += f"{task_line}\n"
        
        template += """
## Time-blocks
- 09:00–11:00 Deep Work
- 14:00–15:00 Meetings
- 16:00–17:00 Review & Plan

## 3 Wins / 3 Fixes
- ✓ 
- ✓ 
- ✓ 

## Notes
"""
        
        return template
    
    def inject_today_tasks(self, tasks: List[Dict]) -> bool:
        """注入今日任务到 NotePlan"""
        try:
            # 创建今日模板
            template = self.create_today_template(tasks)
            
            # 追加到今日笔记
            return self.append_to_note(template)
        except Exception as e:
            logger.error(f"注入今日任务失败: {e}")
            return False
    
    def read_note_content(self, date_str: Optional[str] = None) -> Optional[str]:
        """读取指定日期的笔记内容（需要文件系统访问）"""
        if not self.vault_path:
            logger.warning("未配置 vault 路径，无法读取文件内容")
            return None
        
        if not date_str:
            date_str = date.today().isoformat()
        
        # 构建文件路径
        file_path = Path(self.vault_path) / f"{date_str}.md"
        
        try:
            if file_path.exists():
                with open(file_path, 'r', encoding='utf-8') as f:
                    return f.read()
            else:
                logger.info(f"笔记文件不存在: {file_path}")
                return None
        except Exception as e:
            logger.error(f"读取笔记内容失败: {e}")
            return None
    
    def extract_completed_tasks(self, date_str: Optional[str] = None) -> List[Dict]:
        """提取已完成的任务"""
        content = self.read_note_content(date_str)
        if not content:
            return []
        
        completed_tasks = []
        
        # 匹配已完成的任务行
        # 格式: - [x] (P0) 任务标题 · 项目名 (due: 2024-01-01)
        pattern = r'- \[x\]\s*(?:\(([^)]+)\)\s*)?([^·]+?)(?:\s*·\s*([^\s(]+))?(?:\s*\(due:\s*([^)]+)\))?'
        
        for line in content.split('\n'):
            if '- [x]' in line:
                match = re.search(pattern, line)
                if match:
                    priority = match.group(1) or ''
                    title = match.group(2).strip()
                    project = match.group(3) or ''
                    due = match.group(4) or ''
                    
                    completed_tasks.append({
                        'title': title,
                        'priority': priority,
                        'project': project,
                        'due': due,
                        'completed_at': datetime.now().isoformat()
                    })
        
        return completed_tasks
    
    def sync_completed_tasks(self, bitable_client, table_id: str) -> int:
        """同步已完成任务到 Bitable"""
        completed_tasks = self.extract_completed_tasks()
        synced_count = 0
        
        for task in completed_tasks:
            # 这里需要根据任务标题在 Bitable 中查找对应的记录
            # 实际实现中可能需要更复杂的匹配逻辑
            logger.info(f"发现已完成任务: {task['title']}")
            synced_count += 1
        
        return synced_count
    
    def create_weekly_template(self, week_start: Optional[str] = None) -> str:
        """创建周计划模板"""
        if not week_start:
            # 获取本周开始日期（周一）
            today = date.today()
            days_since_monday = today.weekday()
            week_start = (today - timedelta(days=days_since_monday)).isoformat()
        
        week_start_date = datetime.strptime(week_start, "%Y-%m-%d")
        week_end_date = week_start_date + timedelta(days=6)
        
        template = f"""# Week Plan — {week_start} to {week_end_date.isoformat()}

## Weekly Goals
- [ ] 
- [ ] 
- [ ] 

## Key Projects
- [ ] 
- [ ] 
- [ ] 

## Daily Focus
### Monday ({week_start})
- [ ] 

### Tuesday ({week_start_date + timedelta(days=1):%Y-%m-%d})
- [ ] 

### Wednesday ({week_start_date + timedelta(days=2):%Y-%m-%d})
- [ ] 

### Thursday ({week_start_date + timedelta(days=3):%Y-%m-%d})
- [ ] 

### Friday ({week_start_date + timedelta(days=4):%Y-%m-%d})
- [ ] 

## Weekly Review
### Wins
- 

### Challenges
- 

### Next Week
- 
"""
        
        return template

# 工具函数
def format_task_for_noteplan(task: Dict) -> str:
    """格式化任务为 NotePlan 格式"""
    priority = task.get('Priority', '')
    title = task.get('Title', '')
    project = task.get('Project', [{}])[0].get('text', '') if task.get('Project') else ''
    due = task.get('Due', '')
    
    task_line = f"- [ ] {title}"
    if priority:
        task_line = f"- [ ] ({priority}) {title}"
    if project:
        task_line = f"{task_line} · {project}"
    if due:
        task_line = f"{task_line} (due: {due})"
    
    return task_line

if __name__ == "__main__":
    # 测试代码
    bridge = NotePlanBridge()
    
    # 测试添加待办
    bridge.add_todo("测试任务", priority="P0", project="测试项目")
    
    # 测试创建今日模板
    test_tasks = [
        {
            'Priority': 'P0',
            'Title': '重要任务',
            'Project': [{'text': '核心项目'}],
            'Due': '2024-01-15'
        },
        {
            'Priority': 'P1',
            'Title': '普通任务',
            'Project': [{'text': '日常项目'}],
            'Due': '2024-01-16'
        }
    ]
    
    template = bridge.create_today_template(test_tasks)
    print("今日模板:")
    print(template)
