"""
ReporterAgent - 工作记录助理
负责工作效率追踪、日程管理、工作总结和效率分析
"""

from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import json
import re
from pathlib import Path

from core.base_agent import BaseAgent, AgentConfig, Task, AgentResult, create_default_config


class ReporterAgent(BaseAgent):
    """工作记录助理Agent"""
    
    def __init__(self, config: AgentConfig, profile_context: Dict[str, Any]):
        """初始化ReporterAgent"""
        super().__init__(config, profile_context)
        
        # 工作数据存储
        self.work_logs = []
        self.efficiency_metrics = {}
        self.daily_reports = {}
        self.goals_tracking = {}
        
        # 输出目录
        self.output_dir = Path("outputs/daily/reports")
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def define_capabilities(self) -> List[str]:
        """定义ReporterAgent能力"""
        return [
            "work_logging",
            "efficiency_analysis", 
            "daily_reporting",
            "goal_tracking",
            "time_management",
            "productivity_insights",
            "task_prioritization",
            "progress_monitoring"
        ]
    
    def can_handle(self, task: Task) -> bool:
        """判断是否能处理特定任务"""
        task_keywords = [
            'work', 'efficiency', 'productivity', 'report', 'goal',
            '工作', '效率', '生产力', '报告', '目标', '日报', '分析'
        ]
        
        task_desc_lower = task.description.lower()
        return any(keyword in task_desc_lower for keyword in task_keywords)
    
    def execute(self, task: Task) -> AgentResult:
        """执行任务的主要逻辑"""
        task_type = task.task_type.lower()
        
        try:
            if 'daily_report' in task_type or '日报' in task_type:
                result_content = self._generate_daily_report()
                
            elif 'efficiency_analysis' in task_type or '效率分析' in task_type:
                result_content = self._analyze_efficiency()
                
            elif 'goal_tracking' in task_type or '目标追踪' in task_type:
                result_content = self._track_goals()
                
            elif 'work_plan' in task_type or '工作计划' in task_type:
                result_content = self._create_work_plan()
                
            else:
                result_content = self._generate_comprehensive_report()
            
            # 保存报告到文件
            report_file = self._save_report(result_content, task_type)
            
            return AgentResult(
                agent_id=self.agent_id,
                task_id=task.task_id,
                status="success",
                content=result_content,
                data={
                    "report_file": str(report_file),
                    "report_type": task_type,
                    "metrics": self.efficiency_metrics
                },
                confidence=0.9,
                timestamp=datetime.now()
            )
            
        except Exception as e:
            return AgentResult(
                agent_id=self.agent_id,
                task_id=task.task_id,
                status="failed",
                content=f"生成报告失败: {str(e)}",
                data={},
                confidence=0.0,
                timestamp=datetime.now()
            )
    
    def _customize_behavior(self):
        """根据个人档案定制行为"""
        goals_profile = self.profile_context.get('goals', {})
        personal_profile = self.profile_context.get('personal', {})
        
        # 提取工作目标
        annual_goals = goals_profile.get('年度目标', {})
        monthly_goals = goals_profile.get('月度目标', {})
        
        # 更新目标追踪
        self.goals_tracking = {
            'annual': self._extract_work_goals(annual_goals),
            'monthly': self._extract_work_goals(monthly_goals),
            'focus_areas': self._get_focus_areas(goals_profile)
        }
        
        # 提取工作习惯
        work_habits = personal_profile.get('工作习惯', {})
        self.work_preferences = {
            'work_mode': work_habits.get('工作模式', '混合'),
            'efficiency_peak': work_habits.get('效率时段', '上午'),
            'focus_duration': work_habits.get('专注时长', '1小时'),
            'break_frequency': work_habits.get('休息频率', '每小时')
        }
    
    def _extract_work_goals(self, goals_section: Dict[str, Any]) -> List[str]:
        """从目标章节提取工作相关目标"""
        work_goals = []
        
        # 查找工作发展相关内容
        work_development = goals_section.get('工作发展', {})
        if isinstance(work_development, dict):
            for key, value in work_development.items():
                if isinstance(value, str) and value.strip():
                    work_goals.append(f"{key}: {value}")
        
        return work_goals
    
    def _get_focus_areas(self, goals_profile: Dict[str, Any]) -> List[str]:
        """提取重点关注领域"""
        focus_areas = []
        
        # 从各个目标中提取关键词
        for section_name, section_data in goals_profile.items():
            if isinstance(section_data, dict):
                for key, value in section_data.items():
                    if '学习' in key or '技能' in key or '提升' in key:
                        if isinstance(value, str):
                            focus_areas.append(value)
        
        return focus_areas[:5]  # 最多5个重点领域
    
    def _generate_daily_report(self) -> str:
        """生成每日工作报告"""
        today = datetime.now().strftime('%Y-%m-%d')
        
        report = f"""# 📊 每日工作报告 - {today}

## 🎯 今日工作重点
"""
        
        # 基于目标生成今日重点
        if self.goals_tracking.get('monthly'):
            report += "### 本月目标关联任务\n"
            for goal in self.goals_tracking['monthly'][:3]:
                report += f"- [ ] {goal}相关任务\n"
        
        report += f"""
### 优先级任务
- [ ] 高优先级任务1
- [ ] 高优先级任务2
- [ ] 高优先级任务3

## ⏰ 时间安排
"""
        
        # 基于个人工作习惯生成时间安排
        efficiency_peak = self.work_preferences.get('efficiency_peak', '上午')
        focus_duration = self.work_preferences.get('focus_duration', '1小时')
        
        if efficiency_peak == '上午':
            report += """- 09:00-12:00: 核心工作时间（重要任务）
- 12:00-13:00: 午休
- 13:00-15:00: 会议和沟通
- 15:00-17:00: 常规任务处理
- 17:00-18:00: 总结和计划"""
        else:
            report += """- 09:00-11:00: 会议和沟通
- 11:00-12:00: 常规任务
- 12:00-13:00: 午休  
- 13:00-16:00: 核心工作时间（重要任务）
- 16:00-18:00: 总结和规划"""
        
        report += f"""

## 📈 效率提升要点
- 📍 专注时长: {focus_duration}为一个工作块
- 🎯 关注领域: {', '.join(self.goals_tracking.get('focus_areas', ['工作效率'])[:3])}
- 💡 今日改进: 选择一个小的流程优化点

## 📝 工作记录
### 完成任务
- [ ] 任务1 (预计时间: __分钟, 实际时间: __分钟)
- [ ] 任务2 (预计时间: __分钟, 实际时间: __分钟)
- [ ] 任务3 (预计时间: __分钟, 实际时间: __分钟)

### 学习和成长
- 📚 今日学习: ________________
- 💭 新的想法: ________________
- 🔧 技能提升: ________________

### 遇到的问题
- ❌ 问题1: ________________
- 🔍 解决方案: ________________

## 🎉 今日亮点
- 🏆 最满意的完成: ________________
- 💪 克服的困难: ________________
- 🌟 意外收获: ________________

## 📊 效率评估
- 专注度: ⭐⭐⭐⭐⭐ (1-5星)
- 执行力: ⭐⭐⭐⭐⭐ (1-5星)  
- 目标达成: ⭐⭐⭐⭐⭐ (1-5星)
- 整体满意度: ⭐⭐⭐⭐⭐ (1-5星)

## 🔮 明日计划
### 三个最重要的任务
1. ________________
2. ________________  
3. ________________

### 需要准备的资源
- ________________
- ________________

---
*报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
*由ReporterAgent自动生成，基于个人目标和工作习惯*
"""
        
        return report
    
    def _analyze_efficiency(self) -> str:
        """分析工作效率"""
        today = datetime.now().strftime('%Y-%m-%d')
        
        analysis = f"""# 📈 工作效率分析报告 - {today}

## 🎯 效率概览
基于您的个人档案和工作习惯进行的效率分析。

### 个人效率特征
- **最佳工作时段**: {self.work_preferences.get('efficiency_peak', '上午')}
- **专注时长偏好**: {self.work_preferences.get('focus_duration', '1小时')}
- **工作模式**: {self.work_preferences.get('work_mode', '混合')}

## 📊 效率提升建议

### 🕐 时间管理优化
"""
        
        efficiency_peak = self.work_preferences.get('efficiency_peak', '上午')
        if efficiency_peak == '上午':
            analysis += """- ✅ **充分利用上午时光**: 将最重要、最需要创造力的任务安排在上午
- 📅 **下午安排例行工作**: 邮件回复、会议、行政事务等
- 💡 **避免上午安排会议**: 保护黄金工作时间"""
        else:
            analysis += """- ✅ **下午是您的黄金时间**: 将核心任务安排在下午
- 📅 **上午处理轻松任务**: 预热、规划、沟通等
- 💡 **午后需要更多专注**: 创造安静的工作环境"""
        
        focus_duration = self.work_preferences.get('focus_duration', '1小时')
        analysis += f"""

### 🎯 专注力管理  
- ⏱️ **专注周期**: 按{focus_duration}进行工作块划分
- 🔔 **番茄工作法**: 推荐25分钟专注 + 5分钟休息
- 🚫 **减少干扰**: 关闭不必要的通知和应用

### 📋 任务优先级策略
"""
        
        # 基于目标生成优先级建议
        if self.goals_tracking.get('focus_areas'):
            analysis += f"- 🎯 **重点关注领域**: {', '.join(self.goals_tracking['focus_areas'][:3])}\n"
        
        analysis += """- 🔴 **重要紧急**: 立即处理，时间上限
- 🟡 **重要不紧急**: 安排专门时间，这是成长区
- 🔵 **紧急不重要**: 快速处理或委托
- ⚪ **不重要不紧急**: 减少或消除

## 💪 个人效率提升计划

### 本周改进重点
1. **优化{efficiency_peak}时间利用**: 确保核心任务安排在效率高峰期
2. **建立{focus_duration}工作节奏**: 培养固定的专注周期习惯
3. **减少碎片时间**: 合并类似任务，批量处理

### 效率追踪指标
- ⏰ **时间利用率**: 有效工作时间/总工作时间
- 🎯 **目标达成率**: 完成任务数/计划任务数  
- 💯 **质量评分**: 任务完成质量自评(1-5分)
- 😊 **满意度**: 工作过程和结果的满意程度

## 🔧 推荐工具和方法

### 时间管理工具
- 📱 **番茄工作法**: Forest、Focus等应用
- 📊 **时间追踪**: RescueTime、Toggl等
- 📝 **任务管理**: Things、Todoist等

### 效率提升技巧
- 🧠 **认知负荷管理**: 外化思考，使用思维导图
- 🔄 **批量处理**: 同类任务集中处理
- 📞 **沟通效率**: 设定沟通时间窗口

---
*分析基于个人档案生成，建议根据实际情况调整*
*ReporterAgent • {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
        
        return analysis
    
    def _track_goals(self) -> str:
        """追踪目标进展"""
        today = datetime.now().strftime('%Y-%m-%d')
        
        tracking = f"""# 🎯 目标追踪报告 - {today}

## 📊 目标进展概览

### 年度目标跟踪
"""
        
        if self.goals_tracking.get('annual'):
            for i, goal in enumerate(self.goals_tracking['annual'][:5], 1):
                tracking += f"""
#### 目标 {i}: {goal}
- 🎯 **当前进展**: __% (请填写)
- 📅 **本月计划**: ________________
- 🚧 **主要挑战**: ________________
- 💡 **下一步行动**: ________________
"""
        else:
            tracking += """
*请在目标概况.md中完善您的年度工作目标*
"""
        
        tracking += """
### 月度目标检查
"""
        
        if self.goals_tracking.get('monthly'):
            for i, goal in enumerate(self.goals_tracking['monthly'][:3], 1):
                tracking += f"""
#### 月度目标 {i}: {goal}
- ✅ **完成状态**: □ 未开始 □ 进行中 □ 已完成
- 📈 **进展评估**: ________________
- ⏰ **剩余时间**: ________________天
- 🔧 **需要调整**: ________________
"""
        
        tracking += f"""
## 🏃‍♂️ 重点关注领域

### 技能发展追踪
"""
        
        if self.goals_tracking.get('focus_areas'):
            for area in self.goals_tracking['focus_areas']:
                tracking += f"""
#### {area}
- 📚 **学习进展**: ________________
- 🎯 **实践应用**: ________________  
- 📊 **掌握程度**: ⭐⭐⭐⭐⭐ (1-5星)
"""
        
        tracking += """
## 📈 目标达成策略

### SMART目标检查
确保您的目标符合SMART原则：
- ✅ **Specific (具体)**: 目标表述是否清晰具体？
- ✅ **Measurable (可衡量)**: 是否有明确的衡量标准？
- ✅ **Achievable (可实现)**: 目标是否现实可行？
- ✅ **Relevant (相关性)**: 是否与整体规划相关？
- ✅ **Time-bound (有时限)**: 是否有明确的时间期限？

### 目标分解建议
大目标 → 季度里程碑 → 月度任务 → 周计划 → 日行动

### 障碍识别与应对
- 🚫 **常见障碍**: ________________
- 💪 **应对策略**: ________________
- 🆘 **求助资源**: ________________

## 🔄 目标调整机制

### 触发调整的情况
- 📊 连续两周进展<30%
- 🔄 外部环境重大变化  
- 💡 发现更重要的机会
- ⚠️ 资源约束或冲突

### 调整原则
1. **保持核心不变**: 长期愿景和价值观
2. **灵活调整路径**: 达成目标的方法和时间
3. **记录调整原因**: 便于后续反思学习

## 📝 本周目标行动计划

### 优先行动清单
1. ________________
2. ________________
3. ________________

### 本周里程碑
- [ ] ________________
- [ ] ________________  
- [ ] ________________

---
*目标追踪帮助您保持方向感和动力*
*ReporterAgent • {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
        
        return tracking
    
    def _create_work_plan(self) -> str:
        """创建工作计划"""
        today = datetime.now().strftime('%Y-%m-%d')
        
        plan = f"""# 📋 工作计划 - {today}

## 🎯 计划基础

### 个人工作节奏
- **效率高峰期**: {self.work_preferences.get('efficiency_peak', '上午')}
- **专注时长**: {self.work_preferences.get('focus_duration', '1小时')}
- **工作模式**: {self.work_preferences.get('work_mode', '混合')}

## 📅 本周工作安排

### 周一 - 计划启动日
- 🌅 晨间: 回顾周计划，确定优先级
- 💼 核心时段: 最重要的任务
- 🔄 下午: 会议和沟通
- 📝 晚间: 总结和调整

### 周二-周四 - 执行冲刺期
- 🎯 重点: 推进核心项目
- ⚡ 高效: 减少会议，专注深度工作
- 📊 跟踪: 每日进展记录

### 周五 - 总结优化日  
- 📈 回顾: 本周成果和问题
- 🔄 优化: 调整方法和流程
- 📋 规划: 下周重点和准备

## 🎯 任务优先级矩阵

### 🔴 重要且紧急 (立即执行)
- [ ] ________________
- [ ] ________________

### 🟡 重要不紧急 (计划执行)  
- [ ] ________________
- [ ] ________________

### 🔵 紧急不重要 (快速处理)
- [ ] ________________
- [ ] ________________

### ⚪ 不重要不紧急 (可以忽略)
- [ ] ________________

## ⏰ 时间分配策略

### 时间块安排
"""
        
        efficiency_peak = self.work_preferences.get('efficiency_peak', '上午')
        if efficiency_peak == '上午':
            plan += """- 🌅 **09:00-12:00**: 深度工作时间（重要任务）
- 🍽️ **12:00-13:00**: 午休充电
- 💬 **13:00-15:00**: 会议沟通时间  
- 📋 **15:00-17:00**: 常规任务处理
- 📊 **17:00-18:00**: 总结规划时间"""
        else:
            plan += """- 💬 **09:00-11:00**: 会议沟通时间
- 📋 **11:00-12:00**: 轻松任务热身
- 🍽️ **12:00-13:00**: 午休充电
- 🌅 **13:00-16:00**: 深度工作时间（重要任务）
- 📊 **16:00-18:00**: 总结规划时间"""
        
        focus_duration = self.work_preferences.get('focus_duration', '1小时')
        plan += f"""

### 专注力管理
- ⏱️ **工作周期**: {focus_duration}专注 + 15分钟休息
- 🔕 **干扰控制**: 关闭通知，设置勿扰模式
- 🎵 **环境优化**: 选择合适的背景音乐或保持安静

## 📊 效率追踪指标

### 日常监测
- ⏰ **时间利用率**: 实际工作时间/计划时间
- 🎯 **任务完成率**: 完成数量/计划数量
- 💯 **质量评分**: 每项任务完成质量(1-5分)
- 😊 **满意度**: 整体工作满意度(1-5分)

### 周度评估
- 📈 **目标推进**: 长期目标的推进程度
- 🔧 **流程优化**: 工作方法的改进点
- 💪 **能力提升**: 新技能的学习和应用
- 🤝 **协作效果**: 团队合作的效果

## 🛠️ 效率工具箱

### 任务管理
- 📱 **数字工具**: [推荐根据个人偏好选择]
- 📝 **纸质工具**: 便签、日历、清单
- 🔔 **提醒系统**: 设置关键节点提醒

### 专注辅助
- 🍅 **番茄工作法**: 25分钟专注块
- 🎵 **专注音乐**: 纯音乐或白噪音
- 🚫 **干扰屏蔽**: 应用限制、通知关闭

## 🎯 本周重点目标
"""
        
        if self.goals_tracking.get('focus_areas'):
            for i, area in enumerate(self.goals_tracking['focus_areas'][:3], 1):
                plan += f"{i}. {area}相关任务推进\n"
        else:
            plan += """1. ________________
2. ________________  
3. ________________"""
        
        plan += f"""

## 📝 计划执行检查清单

### 每日检查
- [ ] 晨间回顾今日计划
- [ ] 核心任务优先执行
- [ ] 记录实际时间消耗
- [ ] 晚间总结和调整

### 每周检查  
- [ ] 周一制定详细计划
- [ ] 周三中期进展检查
- [ ] 周五全面回顾总结
- [ ] 识别优化改进点

---
*好的计划是成功的一半，执行和调整同样重要*
*ReporterAgent • {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
        
        return plan
    
    def _generate_comprehensive_report(self) -> str:
        """生成综合报告"""
        today = datetime.now().strftime('%Y-%m-%d')
        
        report = f"""# 📊 综合工作报告 - {today}

## 🎯 工作概览
基于您的个人目标和工作习惯生成的综合分析报告。

{self._generate_daily_report()}

---

{self._analyze_efficiency()}

---

{self._track_goals()}

---
*这是一份基于您个人档案生成的综合报告*
*ReporterAgent • {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
        
        return report
    
    def _save_report(self, content: str, report_type: str) -> Path:
        """保存报告到文件"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{report_type}_{timestamp}.md"
        file_path = self.output_dir / filename
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"📄 报告已保存: {file_path}")
            return file_path
        except Exception as e:
            print(f"❌ 保存报告失败: {str(e)}")
            return file_path


def create_reporter_agent(profile_context: Dict[str, Any]) -> ReporterAgent:
    """
    创建ReporterAgent实例
    
    Args:
        profile_context: 个人档案上下文
        
    Returns:
        配置好的ReporterAgent实例
    """
    config = create_default_config("ReporterAgent")
    config.capabilities = [
        "work_logging", "efficiency_analysis", "daily_reporting",
        "goal_tracking", "time_management", "productivity_insights"
    ]
    config.tools = [
        "time_tracker", "goal_tracker", "efficiency_analyzer", "report_generator"
    ]
    config.personality = {
        'style': 'analytical',
        'tone': 'professional_friendly',
        'verbosity': 'detailed'
    }
    
    return ReporterAgent(config, profile_context)


def main():
    """测试ReporterAgent"""
    # 模拟个人档案上下文
    mock_context = {
        'personal': {
            '工作习惯': {
                '工作模式': '混合',
                '效率时段': '上午',
                '专注时长': '1小时'
            }
        },
        'goals': {
            '年度目标': {
                '工作发展': {
                    '职业目标': '提升技术领导力',
                    '技能学习': '学习AI和数据分析'
                }
            },
            '月度目标': {
                '工作任务': '完成季度项目规划',
                '学习任务': '完成Python进阶课程'
            }
        }
    }
    
    # 创建Agent
    agent = create_reporter_agent(mock_context)
    
    # 测试任务
    test_task = Task(
        task_id="test_001",
        task_type="daily_report",
        description="生成今日工作报告",
        priority="medium",
        context={},
        expected_output="markdown_report"
    )
    
    # 执行任务
    result = agent.process_task(test_task)
    print(f"执行结果: {result.status}")
    print(f"报告预览: {result.content[:500]}...")


if __name__ == "__main__":
    main()