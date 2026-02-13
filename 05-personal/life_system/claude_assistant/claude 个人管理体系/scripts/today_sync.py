#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
今日同步脚本
从 Bitable 获取今日任务并同步到 NotePlan
"""

import os
import sys
import logging
from datetime import datetime, date
from typing import List, Dict
from dotenv import load_dotenv

# 添加项目根目录到 Python 路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.bitable_client import BitableClient
from scripts.noteplan_bridge import NotePlanBridge

# 加载环境变量
load_dotenv()

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/today_sync.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class TodaySync:
    """今日同步类"""
    
    def __init__(self):
        self.bitable_client = BitableClient()
        self.noteplan_bridge = NotePlanBridge()
        
        # 从环境变量获取配置
        self.tasks_table_id = os.getenv('TABLE_TASKS')
        self.today_view_id = os.getenv('VIEW_TODAY')
        self.logs_table_id = os.getenv('TABLE_LOGS')
        
        if not all([self.tasks_table_id, self.today_view_id]):
            raise ValueError("请配置 TABLE_TASKS 和 VIEW_TODAY")
    
    def get_today_tasks(self) -> List[Dict]:
        """获取今日任务"""
        try:
            tasks = self.bitable_client.get_today_tasks(self.tasks_table_id, self.today_view_id)
            logger.info(f"获取到 {len(tasks)} 个今日任务")
            return tasks
        except Exception as e:
            logger.error(f"获取今日任务失败: {e}")
            return []
    
    def process_tasks(self, tasks: List[Dict]) -> List[Dict]:
        """处理任务数据，计算衍生字段"""
        processed_tasks = []
        
        for task in tasks:
            try:
                fields = task.get('fields', {})
                
                # 计算距离到期天数
                due_date = fields.get('Due')
                if due_date:
                    days_to_due = self.bitable_client.calculate_days_to_due(due_date)
                    fields['DaysToDue'] = days_to_due
                    fields['Overdue'] = self.bitable_client.is_overdue(days_to_due)
                    fields['TodayFlag'] = self.bitable_client.is_today_flag(
                        days_to_due, fields.get('Priority', '')
                    )
                
                # 计算 RICE 评分
                reach = fields.get('Reach', 0)
                impact = fields.get('Impact', 0)
                confidence = fields.get('Confidence', 0)
                effort = fields.get('Effort', 0)
                
                if all([reach, impact, confidence, effort]):
                    rice_score = self.bitable_client.calculate_rice_score(
                        reach, impact, confidence, effort
                    )
                    fields['RICE_Score'] = rice_score
                
                processed_task = {
                    'record_id': task.get('record_id'),
                    'fields': fields
                }
                processed_tasks.append(processed_task)
                
            except Exception as e:
                logger.error(f"处理任务失败: {e}")
                continue
        
        return processed_tasks
    
    def update_task_fields(self, tasks: List[Dict]) -> int:
        """更新任务字段到 Bitable"""
        updated_count = 0
        
        for task in tasks:
            try:
                record_id = task['record_id']
                fields = task['fields']
                
                # 只更新计算字段
                update_fields = {}
                for key in ['DaysToDue', 'Overdue', 'TodayFlag', 'RICE_Score']:
                    if key in fields:
                        update_fields[key] = fields[key]
                
                if update_fields:
                    success = self.bitable_client.update_record(
                        self.tasks_table_id, record_id, update_fields
                    )
                    if success:
                        updated_count += 1
                        logger.info(f"更新任务字段成功: {record_id}")
                    else:
                        logger.warning(f"更新任务字段失败: {record_id}")
                
            except Exception as e:
                logger.error(f"更新任务字段异常: {e}")
                continue
        
        return updated_count
    
    def sync_to_noteplan(self, tasks: List[Dict]) -> bool:
        """同步任务到 NotePlan"""
        try:
            # 转换为 NotePlan 格式
            noteplan_tasks = []
            for task in tasks:
                fields = task['fields']
                noteplan_task = {
                    'Priority': fields.get('Priority', ''),
                    'Title': fields.get('Title', ''),
                    'Project': fields.get('Project', []),
                    'Due': fields.get('Due', ''),
                    'Effort': fields.get('Effort', ''),
                    'RICE_Score': fields.get('RICE_Score', '')
                }
                noteplan_tasks.append(noteplan_task)
            
            # 注入到 NotePlan
            success = self.noteplan_bridge.inject_today_tasks(noteplan_tasks)
            
            if success:
                logger.info(f"成功同步 {len(noteplan_tasks)} 个任务到 NotePlan")
            else:
                logger.error("同步到 NotePlan 失败")
            
            return success
            
        except Exception as e:
            logger.error(f"同步到 NotePlan 异常: {e}")
            return False
    
    def send_feishu_notification(self, tasks: List[Dict]) -> bool:
        """发送飞书通知"""
        try:
            # 构建通知内容
            today = date.today().strftime("%Y-%m-%d")
            notification_text = f"[Today] {today} 今日任务同步完成\n\n"
            
            for i, task in enumerate(tasks[:5], 1):  # 只显示前5个任务
                fields = task['fields']
                priority = fields.get('Priority', '')
                title = fields.get('Title', '')
                project = fields.get('Project', [{}])[0].get('text', '') if fields.get('Project') else ''
                due = fields.get('Due', '')
                
                task_line = f"{i}. {title}"
                if priority:
                    task_line = f"{i}. ({priority}) {title}"
                if project:
                    task_line = f"{task_line} · {project}"
                if due:
                    task_line = f"{task_line} (due: {due})"
                
                notification_text += f"{task_line}\n"
            
            if len(tasks) > 5:
                notification_text += f"\n... 还有 {len(tasks) - 5} 个任务"
            
            # 发送到飞书群（这里需要实现具体的发送逻辑）
            logger.info("飞书通知内容:")
            logger.info(notification_text)
            
            return True
            
        except Exception as e:
            logger.error(f"发送飞书通知失败: {e}")
            return False
    
    def log_sync_operation(self, status: str, records: int = 0, error: str = ""):
        """记录同步操作日志"""
        if self.logs_table_id:
            try:
                self.bitable_client.log_operation(
                    self.logs_table_id,
                    "Today Sync",
                    status,
                    records,
                    error
                )
            except Exception as e:
                logger.error(f"记录操作日志失败: {e}")
    
    def run(self) -> bool:
        """运行今日同步"""
        start_time = datetime.now()
        logger.info("开始今日同步...")
        
        try:
            # 1. 获取今日任务
            tasks = self.get_today_tasks()
            if not tasks:
                logger.warning("没有获取到今日任务")
                self.log_sync_operation("WARNING", 0, "没有获取到今日任务")
                return True
            
            # 2. 处理任务数据
            processed_tasks = self.process_tasks(tasks)
            logger.info(f"处理了 {len(processed_tasks)} 个任务")
            
            # 3. 更新任务字段
            updated_count = self.update_task_fields(processed_tasks)
            logger.info(f"更新了 {updated_count} 个任务字段")
            
            # 4. 同步到 NotePlan
            sync_success = self.sync_to_noteplan(processed_tasks)
            
            # 5. 发送飞书通知
            notification_success = self.send_feishu_notification(processed_tasks)
            
            # 6. 记录操作日志
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            if sync_success:
                self.log_sync_operation("SUCCESS", len(processed_tasks))
                logger.info(f"今日同步完成，耗时 {duration:.2f} 秒")
                return True
            else:
                self.log_sync_operation("FAILED", len(processed_tasks), "同步到 NotePlan 失败")
                logger.error("今日同步失败")
                return False
                
        except Exception as e:
            logger.error(f"今日同步异常: {e}")
            self.log_sync_operation("ERROR", 0, str(e))
            return False

def main():
    """主函数"""
    try:
        # 确保日志目录存在
        os.makedirs('logs', exist_ok=True)
        
        # 运行同步
        sync = TodaySync()
        success = sync.run()
        
        if success:
            print("✅ 今日同步成功")
            sys.exit(0)
        else:
            print("❌ 今日同步失败")
            sys.exit(1)
            
    except Exception as e:
        logger.error(f"主函数异常: {e}")
        print(f"❌ 程序异常: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
