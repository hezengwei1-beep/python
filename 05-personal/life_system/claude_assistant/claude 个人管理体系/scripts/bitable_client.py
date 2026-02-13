#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
飞书 Bitable API 客户端
提供获取 Token、CRUD 操作等核心功能
"""

import os
import json
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, date
import requests
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BitableClient:
    """飞书 Bitable API 客户端"""
    
    def __init__(self):
        self.app_id = os.getenv('FEISHU_APP_ID')
        self.app_secret = os.getenv('FEISHU_APP_SECRET')
        self.app_token = os.getenv('BITABLE_APP_TOKEN')
        self.base_url = "https://open.feishu.cn/open-apis"
        self.tenant_token = None
        self.token_expires_at = None
        
        if not all([self.app_id, self.app_secret, self.app_token]):
            raise ValueError("请配置 FEISHU_APP_ID, FEISHU_APP_SECRET, BITABLE_APP_TOKEN")
    
    def get_tenant_token(self) -> str:
        """获取租户访问令牌"""
        if self.tenant_token and self.token_expires_at and datetime.now() < self.token_expires_at:
            return self.tenant_token
        
        url = f"{self.base_url}/auth/v3/tenant_access_token/internal/"
        payload = {
            "app_id": self.app_id,
            "app_secret": self.app_secret
        }
        
        try:
            response = requests.post(url, json=payload)
            response.raise_for_status()
            data = response.json()
            
            if data.get("code") == 0:
                self.tenant_token = data["tenant_access_token"]
                # 令牌有效期通常为2小时，提前5分钟刷新
                self.token_expires_at = datetime.now().timestamp() + data.get("expire", 7200) - 300
                logger.info("成功获取租户访问令牌")
                return self.tenant_token
            else:
                raise Exception(f"获取令牌失败: {data}")
        except Exception as e:
            logger.error(f"获取租户访问令牌失败: {e}")
            raise
    
    def _get_headers(self) -> Dict[str, str]:
        """获取请求头"""
        return {
            "Authorization": f"Bearer {self.get_tenant_token()}",
            "Content-Type": "application/json"
        }
    
    def list_records(self, table_id: str, view_id: Optional[str] = None, 
                    page_size: int = 100, page_token: Optional[str] = None) -> Dict:
        """获取记录列表"""
        url = f"{self.base_url}/bitable/v1/apps/{self.app_token}/tables/{table_id}/records"
        params = {"page_size": page_size}
        
        if view_id:
            params["view_id"] = view_id
        if page_token:
            params["page_token"] = page_token
        
        try:
            response = requests.get(url, headers=self._get_headers(), params=params)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"获取记录列表失败: {e}")
            raise
    
    def get_record(self, table_id: str, record_id: str) -> Dict:
        """获取单条记录"""
        url = f"{self.base_url}/bitable/v1/apps/{self.app_token}/tables/{table_id}/records/{record_id}"
        
        try:
            response = requests.get(url, headers=self._get_headers())
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"获取记录失败: {e}")
            raise
    
    def create_record(self, table_id: str, fields: Dict[str, Any]) -> Dict:
        """创建记录"""
        url = f"{self.base_url}/bitable/v1/apps/{self.app_token}/tables/{table_id}/records"
        payload = {"fields": fields}
        
        try:
            response = requests.post(url, headers=self._get_headers(), json=payload)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"创建记录失败: {e}")
            raise
    
    def update_record(self, table_id: str, record_id: str, fields: Dict[str, Any]) -> Dict:
        """更新记录"""
        url = f"{self.base_url}/bitable/v1/apps/{self.app_token}/tables/{table_id}/records/{record_id}"
        payload = {"fields": fields}
        
        try:
            response = requests.put(url, headers=self._get_headers(), json=payload)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"更新记录失败: {e}")
            raise
    
    def delete_record(self, table_id: str, record_id: str) -> Dict:
        """删除记录"""
        url = f"{self.base_url}/bitable/v1/apps/{self.app_token}/tables/{table_id}/records/{record_id}"
        
        try:
            response = requests.delete(url, headers=self._get_headers())
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"删除记录失败: {e}")
            raise
    
    def batch_create_records(self, table_id: str, records: List[Dict[str, Any]]) -> Dict:
        """批量创建记录"""
        url = f"{self.base_url}/bitable/v1/apps/{self.app_token}/tables/{table_id}/records/batch_create"
        payload = {"records": [{"fields": record} for record in records]}
        
        try:
            response = requests.post(url, headers=self._get_headers(), json=payload)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"批量创建记录失败: {e}")
            raise
    
    def batch_update_records(self, table_id: str, records: List[Dict[str, Any]]) -> Dict:
        """批量更新记录"""
        url = f"{self.base_url}/bitable/v1/apps/{self.app_token}/tables/{table_id}/records/batch_update"
        payload = {"records": records}
        
        try:
            response = requests.put(url, headers=self._get_headers(), json=payload)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"批量更新记录失败: {e}")
            raise
    
    def get_today_tasks(self, table_id: str, view_id: str) -> List[Dict]:
        """获取今日任务"""
        try:
            result = self.list_records(table_id, view_id)
            if result.get("code") == 0:
                return result.get("data", {}).get("items", [])
            else:
                logger.error(f"获取今日任务失败: {result}")
                return []
        except Exception as e:
            logger.error(f"获取今日任务异常: {e}")
            return []
    
    def update_task_status(self, table_id: str, record_id: str, status: str, done_at: Optional[str] = None) -> bool:
        """更新任务状态"""
        fields = {"Status": status}
        if done_at:
            fields["DoneAt"] = done_at
        
        try:
            result = self.update_record(table_id, record_id, fields)
            return result.get("code") == 0
        except Exception as e:
            logger.error(f"更新任务状态失败: {e}")
            return False
    
    def log_operation(self, table_id: str, job: str, status: str, records: int = 0, error: str = "") -> bool:
        """记录操作日志"""
        fields = {
            "Job": job,
            "Start": datetime.now().isoformat(),
            "End": datetime.now().isoformat(),
            "Status": status,
            "Records": records,
            "Error": error
        }
        
        try:
            result = self.create_record(table_id, fields)
            return result.get("code") == 0
        except Exception as e:
            logger.error(f"记录操作日志失败: {e}")
            return False

# 工具函数
def calculate_rice_score(reach: float, impact: float, confidence: float, effort: float) -> float:
    """计算 RICE 评分"""
    if effort <= 0:
        return 0
    return (reach * impact * confidence) / effort

def calculate_days_to_due(due_date: str) -> int:
    """计算距离到期天数"""
    try:
        due = datetime.strptime(due_date, "%Y-%m-%d").date()
        today = date.today()
        return (due - today).days
    except Exception:
        return 999

def is_overdue(days_to_due: int) -> bool:
    """判断是否逾期"""
    return days_to_due < 0

def is_today_flag(days_to_due: int, priority: str) -> bool:
    """判断是否为今日标志"""
    return days_to_due == 0 or priority in ["P0", "P1"]

if __name__ == "__main__":
    # 测试代码
    client = BitableClient()
    print("Bitable 客户端初始化成功")
