#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
健康周报生成脚本
从 Bitable 健康数据生成周报
"""

import os
import sys
import logging
import pandas as pd
from datetime import datetime, date, timedelta
from typing import List, Dict, Optional
from dotenv import load_dotenv

# 添加项目根目录到 Python 路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.bitable_client import BitableClient

# 加载环境变量
load_dotenv()

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/health_weekly.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class HealthWeekly:
    """健康周报生成类"""
    
    def __init__(self):
        self.bitable_client = BitableClient()
        
        # 从环境变量获取配置
        self.health_table_id = os.getenv('TABLE_HEALTH')
        self.logs_table_id = os.getenv('TABLE_LOGS')
        
        if not self.health_table_id:
            raise ValueError("请配置 TABLE_HEALTH")
    
    def get_weekly_health_data(self, week_start: Optional[str] = None) -> List[Dict]:
        """获取一周的健康数据"""
        try:
            if not week_start:
                # 获取本周开始日期（周一）
                today = date.today()
                days_since_monday = today.weekday()
                week_start = (today - timedelta(days=days_since_monday)).isoformat()
            
            week_start_date = datetime.strptime(week_start, "%Y-%m-%d")
            week_end_date = week_start_date + timedelta(days=6)
            
            # 获取所有健康记录
            result = self.bitable_client.list_records(self.health_table_id)
            if result.get("code") != 0:
                logger.error(f"获取健康记录失败: {result}")
                return []
            
            items = result.get("data", {}).get("items", [])
            
            # 筛选本周数据
            weekly_data = []
            for item in items:
                fields = item.get("fields", {})
                record_date = fields.get("Date")
                
                if record_date:
                    try:
                        record_date_obj = datetime.strptime(record_date, "%Y-%m-%d").date()
                        if week_start_date.date() <= record_date_obj <= week_end_date.date():
                            weekly_data.append({
                                "record_id": item.get("record_id"),
                                "fields": fields
                            })
                    except Exception:
                        continue
            
            logger.info(f"获取到 {len(weekly_data)} 条本周健康数据")
            return weekly_data
            
        except Exception as e:
            logger.error(f"获取周健康数据失败: {e}")
            return []
    
    def calculate_weekly_stats(self, health_data: List[Dict]) -> Dict:
        """计算周统计数据"""
        if not health_data:
            return {}
        
        stats = {
            "days_count": len(health_data),
            "weight": {"avg": 0, "min": 0, "max": 0, "trend": ""},
            "body_fat": {"avg": 0, "min": 0, "max": 0, "trend": ""},
            "protein": {"avg": 0, "total": 0},
            "fat": {"avg": 0, "total": 0},
            "carb": {"avg": 0, "total": 0},
            "training": {"total_kcal": 0, "days": 0},
            "sleep": {"avg_hours": 0, "total_hours": 0},
            "hrv": {"avg": 0, "min": 0, "max": 0}
        }
        
        # 提取数值数据
        weights = []
        body_fats = []
        proteins = []
        fats = []
        carbs = []
        training_days = 0
        total_training_kcal = 0
        sleep_hours = []
        hrv_values = []
        
        for record in health_data:
            fields = record["fields"]
            
            # 体重
            if fields.get("Weight"):
                weights.append(float(fields["Weight"]))
            
            # 体脂
            if fields.get("BodyFat"):
                body_fats.append(float(fields["BodyFat"]))
            
            # 宏量营养素
            if fields.get("Protein"):
                proteins.append(float(fields["Protein"]))
            if fields.get("Fat"):
                fats.append(float(fields["Fat"]))
            if fields.get("Carb"):
                carbs.append(float(fields["Carb"]))
            
            # 训练
            if fields.get("Training") and float(fields["Training"]) > 0:
                training_days += 1
                total_training_kcal += float(fields["Training"])
            
            # 睡眠
            if fields.get("Sleep"):
                try:
                    sleep_time = datetime.strptime(fields["Sleep"], "%H:%M")
                    hours = sleep_time.hour + sleep_time.minute / 60
                    sleep_hours.append(hours)
                except Exception:
                    pass
            
            # HRV
            if fields.get("HRV"):
                hrv_values.append(float(fields["HRV"]))
        
        # 计算统计值
        if weights:
            stats["weight"]["avg"] = sum(weights) / len(weights)
            stats["weight"]["min"] = min(weights)
            stats["weight"]["max"] = max(weights)
            stats["weight"]["trend"] = "↗️" if weights[-1] > weights[0] else "↘️" if weights[-1] < weights[0] else "→"
        
        if body_fats:
            stats["body_fat"]["avg"] = sum(body_fats) / len(body_fats)
            stats["body_fat"]["min"] = min(body_fats)
            stats["body_fat"]["max"] = max(body_fats)
            stats["body_fat"]["trend"] = "↗️" if body_fats[-1] > body_fats[0] else "↘️" if body_fats[-1] < body_fats[0] else "→"
        
        if proteins:
            stats["protein"]["avg"] = sum(proteins) / len(proteins)
            stats["protein"]["total"] = sum(proteins)
        
        if fats:
            stats["fat"]["avg"] = sum(fats) / len(fats)
            stats["fat"]["total"] = sum(fats)
        
        if carbs:
            stats["carb"]["avg"] = sum(carbs) / len(carbs)
            stats["carb"]["total"] = sum(carbs)
        
        stats["training"]["total_kcal"] = total_training_kcal
        stats["training"]["days"] = training_days
        
        if sleep_hours:
            stats["sleep"]["avg_hours"] = sum(sleep_hours) / len(sleep_hours)
            stats["sleep"]["total_hours"] = sum(sleep_hours)
        
        if hrv_values:
            stats["hrv"]["avg"] = sum(hrv_values) / len(hrv_values)
            stats["hrv"]["min"] = min(hrv_values)
            stats["hrv"]["max"] = max(hrv_values)
        
        return stats
    
    def generate_weekly_report(self, health_data: List[Dict], stats: Dict, week_start: str) -> str:
        """生成周报内容"""
        week_start_date = datetime.strptime(week_start, "%Y-%m-%d")
        week_end_date = week_start_date + timedelta(days=6)
        
        report = f"""# 健康周报 — {week_start} 至 {week_end_date.strftime('%Y-%m-%d')}

## 📊 本周概览
- **记录天数**: {stats.get('days_count', 0)}/7 天
- **训练天数**: {stats.get('training', {}).get('days', 0)} 天
- **总训练消耗**: {stats.get('training', {}).get('total_kcal', 0):.0f} kcal

## ⚖️ 体重管理
- **平均体重**: {stats.get('weight', {}).get('avg', 0):.1f} kg
- **体重范围**: {stats.get('weight', {}).get('min', 0):.1f} - {stats.get('weight', {}).get('max', 0):.1f} kg
- **体重趋势**: {stats.get('weight', {}).get('trend', '→')}

- **平均体脂**: {stats.get('body_fat', {}).get('avg', 0):.1f}%
- **体脂范围**: {stats.get('body_fat', {}).get('min', 0):.1f} - {stats.get('body_fat', {}).get('max', 0):.1f}%
- **体脂趋势**: {stats.get('body_fat', {}).get('trend', '→')}

## 🍽️ 营养摄入
### 宏量营养素（日均）
- **蛋白质**: {stats.get('protein', {}).get('avg', 0):.1f} g
- **脂肪**: {stats.get('fat', {}).get('avg', 0):.1f} g
- **碳水**: {stats.get('carb', {}).get('avg', 0):.1f} g

### 本周总量
- **蛋白质**: {stats.get('protein', {}).get('total', 0):.0f} g
- **脂肪**: {stats.get('fat', {}).get('total', 0):.0f} g
- **碳水**: {stats.get('carb', {}).get('total', 0):.0f} g

## 💪 训练表现
- **训练天数**: {stats.get('training', {}).get('days', 0)} 天
- **总消耗**: {stats.get('training', {}).get('total_kcal', 0):.0f} kcal
- **日均消耗**: {stats.get('training', {}).get('total_kcal', 0) / max(stats.get('training', {}).get('days', 1), 1):.0f} kcal

## 😴 睡眠质量
- **平均睡眠**: {stats.get('sleep', {}).get('avg_hours', 0):.1f} 小时
- **总睡眠**: {stats.get('sleep', {}).get('total_hours', 0):.1f} 小时

## ❤️ 心率变异性 (HRV)
- **平均值**: {stats.get('hrv', {}).get('avg', 0):.1f} ms
- **范围**: {stats.get('hrv', {}).get('min', 0):.1f} - {stats.get('hrv', {}).get('max', 0):.1f} ms

## 📈 本周趋势分析
"""
        
        # 添加趋势分析
        if stats.get('weight', {}).get('trend') == '↗️':
            report += "- ⚠️ 体重呈上升趋势，建议关注饮食控制\n"
        elif stats.get('weight', {}).get('trend') == '↘️':
            report += "- ✅ 体重呈下降趋势，继续保持\n"
        
        if stats.get('training', {}).get('days', 0) >= 4:
            report += "- ✅ 训练频率良好，保持运动习惯\n"
        else:
            report += "- ⚠️ 训练频率偏低，建议增加运动量\n"
        
        if stats.get('sleep', {}).get('avg_hours', 0) >= 7:
            report += "- ✅ 睡眠时长充足，注意保持\n"
        else:
            report += "- ⚠️ 睡眠时长不足，建议早睡\n"
        
        report += """
## 🎯 下周目标
- [ ] 体重控制在目标范围内
- [ ] 完成 4+ 次训练
- [ ] 平均睡眠 7+ 小时
- [ ] 蛋白质摄入达标

---
*报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
        
        return report
    
    def save_report_to_file(self, report: str, week_start: str) -> str:
        """保存报告到文件"""
        try:
            # 确保报告目录存在
            os.makedirs('reports', exist_ok=True)
            
            # 生成文件名
            week_start_date = datetime.strptime(week_start, "%Y-%m-%d")
            filename = f"reports/health_weekly_{week_start_date.strftime('%Y%m%d')}.md"
            
            # 写入文件
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(report)
            
            logger.info(f"报告已保存到: {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"保存报告失败: {e}")
            return ""
    
    def log_operation(self, status: str, records: int = 0, error: str = ""):
        """记录操作日志"""
        if self.logs_table_id:
            try:
                self.bitable_client.log_operation(
                    self.logs_table_id,
                    "Health Weekly",
                    status,
                    records,
                    error
                )
            except Exception as e:
                logger.error(f"记录操作日志失败: {e}")
    
    def run(self, week_start: Optional[str] = None) -> bool:
        """运行健康周报生成"""
        start_time = datetime.now()
        logger.info("开始生成健康周报...")
        
        try:
            # 1. 获取周健康数据
            health_data = self.get_weekly_health_data(week_start)
            if not health_data:
                logger.warning("没有获取到健康数据")
                self.log_operation("WARNING", 0, "没有获取到健康数据")
                return True
            
            # 2. 计算统计数据
            stats = self.calculate_weekly_stats(health_data)
            logger.info("健康数据统计完成")
            
            # 3. 生成报告
            if not week_start:
                today = date.today()
                days_since_monday = today.weekday()
                week_start = (today - timedelta(days=days_since_monday)).isoformat()
            
            report = self.generate_weekly_report(health_data, stats, week_start)
            
            # 4. 保存报告
            filename = self.save_report_to_file(report, week_start)
            
            # 5. 记录操作日志
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            if filename:
                self.log_operation("SUCCESS", len(health_data))
                logger.info(f"健康周报生成完成，耗时 {duration:.2f} 秒")
                logger.info(f"报告文件: {filename}")
                return True
            else:
                self.log_operation("FAILED", len(health_data), "保存报告失败")
                logger.error("健康周报生成失败")
                return False
                
        except Exception as e:
            logger.error(f"健康周报生成异常: {e}")
            self.log_operation("ERROR", 0, str(e))
            return False

def main():
    """主函数"""
    try:
        # 确保日志目录存在
        os.makedirs('logs', exist_ok=True)
        
        # 获取参数
        import argparse
        parser = argparse.ArgumentParser(description='生成健康周报')
        parser.add_argument('--week-start', type=str, help='周开始日期 (YYYY-MM-DD)，默认为本周一')
        args = parser.parse_args()
        
        # 运行周报生成
        health_weekly = HealthWeekly()
        success = health_weekly.run(args.week_start)
        
        if success:
            print("✅ 健康周报生成成功")
            sys.exit(0)
        else:
            print("❌ 健康周报生成失败")
            sys.exit(1)
            
    except Exception as e:
        logger.error(f"主函数异常: {e}")
        print(f"❌ 程序异常: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
