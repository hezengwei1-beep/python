"""
BaseAgent - AI助理基础抽象类
定义所有AI Agent的通用接口和基础功能
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from datetime import datetime
from dataclasses import dataclass
import json


@dataclass
class AgentConfig:
    """Agent配置类"""
    agent_id: str
    agent_type: str
    capabilities: List[str]
    personality: Dict[str, str]
    tools: List[str]
    schedule: Dict[str, Any]
    output_format: List[str]


@dataclass 
class Task:
    """任务类"""
    task_id: str
    task_type: str
    description: str
    priority: str  # low, medium, high, urgent
    context: Dict[str, Any]
    expected_output: str
    deadline: Optional[datetime] = None
    metadata: Dict[str, Any] = None


@dataclass
class AgentResult:
    """Agent执行结果类"""
    agent_id: str
    task_id: str
    status: str  # success, failed, partial
    content: str
    data: Dict[str, Any]
    confidence: float  # 0.0-1.0
    timestamp: datetime
    metadata: Dict[str, Any] = None


class BaseAgent(ABC):
    """AI助理基础抽象类"""
    
    def __init__(self, config: AgentConfig, profile_context: Dict[str, Any]):
        """
        初始化Agent
        
        Args:
            config: Agent配置
            profile_context: 个人档案上下文
        """
        self.config = config
        self.profile_context = profile_context
        self.agent_id = config.agent_id
        self.agent_type = config.agent_type
        
        # Agent状态
        self.is_active = False
        self.last_execution = None
        self.execution_count = 0
        
        # 学习和记忆
        self.memory = {}
        self.preferences = {}
        self.performance_history = []
        
        # 初始化Agent
        self._initialize()
    
    def _initialize(self):
        """Agent初始化，从配置和档案中提取个性化设置"""
        # 从个人档案中提取相关偏好设置
        self._extract_preferences()
        
        # 初始化工具
        self._load_tools()
        
        # 设置个性化参数
        self._customize_behavior()
        
        print(f"✅ {self.agent_type} 初始化完成")
    
    def _extract_preferences(self):
        """从个人档案中提取偏好设置"""
        personal = self.profile_context.get('personal', {})
        
        # 提取沟通风格
        communication = personal.get('沟通风格', {})
        self.preferences.update({
            'language': communication.get('语言偏好', '中文'),
            'communication_style': communication.get('交流方式', '直接'),
            'info_density': communication.get('信息密度', '中等'),
            'feedback_preference': communication.get('反馈偏好', '定期总结')
        })
        
        # 提取作息时间
        schedule = personal.get('生活作息', {})
        self.preferences.update({
            'wake_time': schedule.get('起床时间', '07:00'),
            'sleep_time': schedule.get('睡觉时间', '23:00'),
            'work_hours': schedule.get('工作时间', '09:00-18:00')
        })
    
    def _load_tools(self):
        """加载Agent工具"""
        self.tools = {}
        for tool_name in self.config.tools:
            # 这里可以实际加载工具实现
            self.tools[tool_name] = f"{tool_name}_instance"
    
    def _customize_behavior(self):
        """根据档案定制Agent行为"""
        # 子类可以重写此方法来实现特定的行为定制
        pass
    
    @abstractmethod
    def define_capabilities(self) -> List[str]:
        """
        定义Agent能力范围
        
        Returns:
            能力列表
        """
        pass
    
    @abstractmethod
    def can_handle(self, task: Task) -> bool:
        """
        判断是否能处理特定任务
        
        Args:
            task: 任务对象
            
        Returns:
            是否能处理该任务
        """
        pass
    
    @abstractmethod  
    def execute(self, task: Task) -> AgentResult:
        """
        执行任务的主要逻辑
        
        Args:
            task: 要执行的任务
            
        Returns:
            执行结果
        """
        pass
    
    def process_task(self, task: Task) -> AgentResult:
        """
        任务处理主流程
        
        Args:
            task: 要处理的任务
            
        Returns:
            处理结果
        """
        try:
            print(f"🚀 {self.agent_type} 开始处理任务: {task.description}")
            
            # 检查是否能处理该任务
            if not self.can_handle(task):
                return AgentResult(
                    agent_id=self.agent_id,
                    task_id=task.task_id,
                    status="failed",
                    content=f"{self.agent_type} 无法处理此类任务",
                    data={},
                    confidence=0.0,
                    timestamp=datetime.now()
                )
            
            # 理解任务
            task_understanding = self.understand_task(task)
            
            # 制定执行计划
            execution_plan = self.create_plan(task_understanding)
            
            # 执行任务
            result = self.execute(task)
            
            # 验证结果
            validated_result = self.validate_result(result)
            
            # 学习和记忆
            self.learn_from_result(task, validated_result)
            
            # 更新状态
            self.last_execution = datetime.now()
            self.execution_count += 1
            
            print(f"✅ {self.agent_type} 任务完成: {validated_result.status}")
            
            return validated_result
            
        except Exception as e:
            print(f"❌ {self.agent_type} 任务执行失败: {str(e)}")
            return AgentResult(
                agent_id=self.agent_id,
                task_id=task.task_id,
                status="failed",
                content=f"执行错误: {str(e)}",
                data={},
                confidence=0.0,
                timestamp=datetime.now()
            )
    
    def understand_task(self, task: Task) -> Dict[str, Any]:
        """
        理解任务需求
        
        Args:
            task: 任务对象
            
        Returns:
            任务理解结果
        """
        understanding = {
            'task_type': task.task_type,
            'key_requirements': [],
            'context_needs': [],
            'output_format': task.expected_output,
            'complexity': 'medium'
        }
        
        # 分析任务描述
        description_lower = task.description.lower()
        
        # 识别关键需求
        if 'urgent' in description_lower or '紧急' in description_lower:
            understanding['complexity'] = 'high'
            understanding['key_requirements'].append('urgent_priority')
        
        if 'personal' in description_lower or '个人' in description_lower:
            understanding['context_needs'].append('personal_profile')
        
        return understanding
    
    def create_plan(self, task_understanding: Dict[str, Any]) -> Dict[str, Any]:
        """
        基于任务理解创建执行计划
        
        Args:
            task_understanding: 任务理解结果
            
        Returns:
            执行计划
        """
        plan = {
            'steps': [],
            'estimated_time': 300,  # 5分钟默认
            'required_tools': [],
            'success_criteria': []
        }
        
        # 根据复杂度调整计划
        complexity = task_understanding.get('complexity', 'medium')
        if complexity == 'high':
            plan['estimated_time'] = 600  # 10分钟
        elif complexity == 'low':
            plan['estimated_time'] = 180  # 3分钟
        
        return plan
    
    def validate_result(self, result: AgentResult) -> AgentResult:
        """
        验证执行结果
        
        Args:
            result: 原始执行结果
            
        Returns:
            验证后的结果
        """
        # 基础验证
        if not result.content:
            result.status = "failed"
            result.confidence = 0.0
            result.content = "生成内容为空"
        
        # 检查内容质量
        if len(result.content) < 10:
            result.confidence = max(0.0, result.confidence - 0.3)
        
        return result
    
    def learn_from_result(self, task: Task, result: AgentResult):
        """
        从执行结果中学习
        
        Args:
            task: 原始任务
            result: 执行结果
        """
        # 记录性能历史
        performance_record = {
            'timestamp': datetime.now().isoformat(),
            'task_type': task.task_type,
            'status': result.status,
            'confidence': result.confidence,
            'execution_time': (result.timestamp - datetime.now()).total_seconds()
        }
        
        self.performance_history.append(performance_record)
        
        # 只保留最近100条记录
        if len(self.performance_history) > 100:
            self.performance_history.pop(0)
        
        # 更新记忆
        task_type = task.task_type
        if task_type not in self.memory:
            self.memory[task_type] = {
                'success_count': 0,
                'total_count': 0,
                'average_confidence': 0.0,
                'best_practices': []
            }
        
        self.memory[task_type]['total_count'] += 1
        if result.status == 'success':
            self.memory[task_type]['success_count'] += 1
        
        # 更新平均置信度
        current_avg = self.memory[task_type]['average_confidence']
        current_count = self.memory[task_type]['total_count']
        new_avg = (current_avg * (current_count - 1) + result.confidence) / current_count
        self.memory[task_type]['average_confidence'] = new_avg
    
    def collaborate(self, other_agents: List['BaseAgent'], shared_task: Task) -> Dict[str, Any]:
        """
        与其他Agent协作处理任务
        
        Args:
            other_agents: 其他Agent列表
            shared_task: 共享任务
            
        Returns:
            协作结果
        """
        collaboration_result = {
            'participants': [self.agent_id] + [agent.agent_id for agent in other_agents],
            'coordination_strategy': 'parallel',
            'individual_results': {},
            'final_result': None
        }
        
        # 这里可以实现具体的协作逻辑
        # 例如：任务分解、结果整合等
        
        return collaboration_result
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """
        获取Agent性能摘要
        
        Returns:
            性能摘要数据
        """
        summary = {
            'agent_id': self.agent_id,
            'agent_type': self.agent_type,
            'total_executions': self.execution_count,
            'is_active': self.is_active,
            'last_execution': self.last_execution.isoformat() if self.last_execution else None,
            'memory_stats': {},
            'recent_performance': []
        }
        
        # 统计记忆数据
        for task_type, memory_data in self.memory.items():
            success_rate = memory_data['success_count'] / memory_data['total_count'] if memory_data['total_count'] > 0 else 0
            summary['memory_stats'][task_type] = {
                'success_rate': round(success_rate, 2),
                'average_confidence': round(memory_data['average_confidence'], 2),
                'total_attempts': memory_data['total_count']
            }
        
        # 最近10次执行的性能
        summary['recent_performance'] = self.performance_history[-10:]
        
        return summary
    
    def update_profile_context(self, new_context: Dict[str, Any]):
        """
        更新个人档案上下文
        
        Args:
            new_context: 新的档案上下文
        """
        self.profile_context.update(new_context)
        self._extract_preferences()
        self._customize_behavior()
        print(f"🔄 {self.agent_type} 档案上下文已更新")
    
    def activate(self):
        """激活Agent"""
        self.is_active = True
        print(f"🟢 {self.agent_type} 已激活")
    
    def deactivate(self):
        """停用Agent"""
        self.is_active = False
        print(f"🔴 {self.agent_type} 已停用")
    
    def __str__(self):
        return f"{self.agent_type}(id={self.agent_id}, active={self.is_active})"
    
    def __repr__(self):
        return self.__str__()


def create_default_config(agent_type: str) -> AgentConfig:
    """
    创建默认Agent配置
    
    Args:
        agent_type: Agent类型
        
    Returns:
        默认配置
    """
    return AgentConfig(
        agent_id=f"{agent_type.lower()}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        agent_type=agent_type,
        capabilities=[],
        personality={
            'style': 'professional',
            'tone': 'friendly',
            'verbosity': 'medium'
        },
        tools=[],
        schedule={
            'active_hours': '07:00-23:00',
            'timezone': 'Asia/Shanghai'
        },
        output_format=['text', 'summary']
    )