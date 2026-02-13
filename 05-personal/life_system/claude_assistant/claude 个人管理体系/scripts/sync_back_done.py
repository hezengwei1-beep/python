#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
回写脚本
从 NotePlan 读取已完成任务并同步回 Bitable
"""

import os
import sys
import logging
import re
from datetime import datetime, date
from typing import List, Dict, Optional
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
        logging.FileHandler('logs/sync_back_done.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class SyncBackDone:
    """回写完成状态类"""
    
    def __init__(self):
        self.bitable_client = BitableClient()
        self.noteplan_bridge = NotePlanBridge()
        
        # 从环境变量获取配置
        self.tasks_table_id = os.getenv('TABLE_TASKS')
        self.logs_table_id = os.getenv('TABLE_LOGS')
        
        if not self.tasks_table_id:
            raise ValueError("请配置 TABLE_TASKS")
    
    def extract_completed_tasks(self, date_str: Optional[str] = None) -> List[Dict]:
        """从 NotePlan 提取已完成任务"""
        try:
            completed_tasks = self.noteplan_bridge.extract_completed_tasks(date_str)
            logger.info(f"从 NotePlan 提取到 {len(completed_tasks)} 个已完成任务")
            return completed_tasks
        except Exception as e:
            logger.error(f"提取已完成任务失败: {e}")
            return []
    
    def find_task_in_bitable(self, title: str, priority: str = "", project: str = "") -> Optional[str]:
        """在 Bitable 中查找对应任务"""
        try:
            # 获取所有任务记录
            result = self.bitable_client.list_records(self.tasks_table_id)
            if result.get("code") != 0:
                logger.error(f"获取任务记录失败: {result}")
                return None
            
            items = result.get("data", {}).get("items", [])
            
            # 匹配任务
            for item in items:
                fields = item.get("fields", {})
                task_title = fields.get("Title", "")
                task_priority = fields.get("Priority", "")
                task_project = ""
                if fields.get("Project"):
                    task_project = fields.get("Project", [{}])[0].get("text", "")
                
                # 精确匹配标题
                if task_title == title:
                    # 如果优先级和项目也匹配，更准确
                    if (not priority or task_priority == priority) and \
                       (not project or task_project == project):
                        return item.get("record_id")
            
            # 如果没有精确匹配，尝试模糊匹配
            for item in items:
                fields = item.get("fields", {})
                task_title = fields.get("Title", "")
                
                # 检查标题是否包含关键词
                if title.lower() in task_title.lower() or task_title.lower() in title.lower():
                    return item.get("record_id")
            
            logger.warning(f"未找到匹配的任务: {title}")
            return None
            
        except Exception as e:
            logger.error(f"查找任务失败: {e}")
            return None
    
    def update_task_status(self, record_id: str, completed_at: str) -> bool:
        """更新任务状态为已完成"""
        try:
            fields = {
                "Status": "Done",
                "DoneAt": completed_at
            }
            
            result = self.bitable_client.update_record(self.tasks_table_id, record_id, fields)
            if result.get("code") == 0:
                logger.info(f"成功更新任务状态: {record_id}")
                return True
            else:
                logger.error(f"更新任务状态失败: {result}")
                return False
                
        except Exception as e:
            logger.error(f"更新任务状态异常: {e}")
            return False
    
    def sync_completed_tasks(self, completed_tasks: List[Dict]) -> Dict:
        """同步已完成任务到 Bitable"""
        sync_result = {
            "total": len(completed_tasks),
            "success": 0,
            "failed": 0,
            "not_found": 0,
            "details": []
        }
        
        for task in completed_tasks:
            try:
                title = task.get("title", "")
                priority = task.get("priority", "")
                project = task.get("project", "")
                completed_at = task.get("completed_at", datetime.now().isoformat())
                
                # 查找对应任务
                record_id = self.find_task_in_bitable(title, priority, project)
                
                if record_id:
                    # 更新状态
                    success = self.update_task_status(record_id, completed_at)
                    
                    if success:
                        sync_result["success"] += 1
                        sync_result["details"].append({
                            "title": title,
                            "status": "success",
                            "record_id": record_id
                        })
                        logger.info(f"成功同步任务: {title}")
                    else:
                        sync_result["failed"] += 1
                        sync_result["details"].append({
                            "title": title,
                            "status": "failed",
                            "record_id": record_id
                        })
                        logger.error(f"同步任务失败: {title}")
                else:
                    sync_result["not_found"] += 1
                    sync_result["details"].append({
                        "title": title,
                        "status": "not_found",
                        "record_id": None
                    })
                    logger.warning(f"未找到对应任务: {title}")
                
            except Exception as e:
                sync_result["failed"] += 1
                sync_result["details"].append({
                    "title": task.get("title", ""),
                    "status": "error",
                    "error": str(e)
                })
                logger.error(f"处理任务异常: {e}")
                continue
        
        return sync_result
    
    def log_sync_operation(self, sync_result: Dict, status: str = "SUCCESS"):
        """记录同步操作日志"""
        if self.logs_table_id:
            try:
                error_msg = ""
                if sync_result["failed"] > 0 or sync_result["not_found"] > 0:
                    error_msg = f"失败: {sync_result['failed']}, 未找到: {sync_result['not_found']}"
                
                self.bitable_client.log_operation(
                    self.logs_table_id,
                    "Sync Back Done",
                    status,
                    sync_result["success"],
                    error_msg
                )
            except Exception as e:
                logger.error(f"记录操作日志失败: {e}")
    
    def generate_sync_report(self, sync_result: Dict) -> str:
        """生成同步报告"""
        report = f"""
# 回写同步报告 — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 统计信息
- 总任务数: {sync_result['total']}
- 成功同步: {sync_result['success']}
- 同步失败: {sync_result['failed']}
- 未找到: {sync_result['not_found']}

## 详细结果
"""
        
        for detail in sync_result["details"]:
            title = detail.get("title", "")
            status = detail.get("status", "")
            
            if status == "success":
                report += f"- ✅ {title}\n"
            elif status == "failed":
                report += f"- ❌ {title}\n"
            elif status == "not_found":
                report += f"- ⚠️ {title} (未找到)\n"
            else:
                report += f"- ❓ {title} (异常)\n"
        
        return report
    
    def run(self, date_str: Optional[str] = None) -> bool:
        """运行回写同步"""
        start_time = datetime.now()
        logger.info("开始回写同步...")
        
        try:
            # 1. 提取已完成任务
            completed_tasks = self.extract_completed_tasks(date_str)
            if not completed_tasks:
                logger.info("没有发现已完成任务")
                self.log_sync_operation({"total": 0, "success": 0, "failed": 0, "not_found": 0, "details": []}, "WARNING")
                return True
            
            # 2. 同步到 Bitable
            sync_result = self.sync_completed_tasks(completed_tasks)
            
            # 3. 生成报告
            report = self.generate_sync_report(sync_result)
            logger.info("同步报告:")
            logger.info(report)
            
            # 4. 记录操作日志
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            if sync_result["success"] > 0:
                self.log_sync_operation(sync_result, "SUCCESS")
                logger.info(f"回写同步完成，耗时 {duration:.2f} 秒")
                return True
            else:
                self.log_sync_operation(sync_result, "FAILED")
                logger.error("回写同步失败")
                return False
                
        except Exception as e:
            logger.error(f"回写同步异常: {e}")
            self.log_sync_operation({"total": 0, "success": 0, "failed": 0, "not_found": 0, "details": []}, "ERROR")
            return False

def main():
    """主函数"""
    try:
        # 确保日志目录存在
        os.makedirs('logs', exist_ok=True)
        
        # 获取日期参数
        import argparse
        parser = argparse.ArgumentParser(description='回写已完成任务到 Bitable')
        parser.add_argument('--date', type=str, help='指定日期 (YYYY-MM-DD)，默认为今天')
        args = parser.parse_args()
        
        # 运行回写
        sync = SyncBackDone()
        success = sync.run(args.date)
        
        if success:
            print("✅ 回写同步成功")
            sys.exit(0)
        else:
            print("❌ 回写同步失败")
            sys.exit(1)
            
    except Exception as e:
        logger.error(f"主函数异常: {e}")
        print(f"❌ 程序异常: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
