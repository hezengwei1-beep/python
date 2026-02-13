# QIUZHI2046 AI助理团队架构设计

## 项目概述

基于简洁文件结构的个人AI助理团队系统，通过profile档案驱动的方式实现智能化个人服务。

## 文件结构设计

```
QIUZHI2046/
├── profile/                    # 个人档案核心目录
│   ├── 风格概况.md              # 时尚穿搭偏好档案 → FashionAgent数据源
│   ├── 个人概况.md              # 基础个人信息档案 → 全局Agent上下文
│   ├── 健康概况.md              # 健康生活档案 → CoachAgent数据源  
│   ├── 目标概况.md              # 个人目标与成长档案 → ReflectionAgent/ReporterAgent数据源
│   └── 构想.md                 # AI助理团队构想与配置
├── agents/                     # AI Agent实现目录 (动态生成)
│   ├── NewsAgent/              # 新闻资讯助理
│   ├── FashionAgent/           # 时尚穿搭顾问
│   ├── CoachAgent/             # 健康生活教练
│   ├── ReporterAgent/          # 工作记录助理
│   ├── ReflectionAgent/        # 个人成长导师
│   └── core/                   # 核心系统组件
│       ├── MasterController.py # 主控制器
│       ├── ProfileLoader.py    # 档案加载器
│       └── AgentFactory.py     # Agent工厂
├── outputs/                    # 输出内容目录 (动态生成)
│   ├── daily/                  # 每日输出
│   │   ├── news/               # 新闻简报
│   │   ├── outfits/            # 穿搭建议
│   │   ├── health/             # 健康指导
│   │   ├── reports/            # 工作日报
│   │   └── reflections/        # 反思总结
│   ├── weekly/                 # 周度汇总
│   ├── monthly/                # 月度回顾
│   └── archives/               # 历史归档
├── config/                     # 系统配置目录 (动态生成)
│   ├── agent_config.yaml       # Agent配置
│   ├── schedule_config.yaml    # 调度配置
│   └── preferences.yaml        # 用户偏好设置
└── README.md                   # 项目说明文档
```

## 核心设计理念

### 1. 档案驱动 (Profile-Driven)
所有AI Agent的行为和决策都基于profile目录中的个人档案文件，实现真正的个性化服务。

### 2. 简洁优先 (Simplicity First)  
保持文件结构简洁，复杂的技术实现隐藏在动态生成的目录中，用户只需关注核心的个人档案。

### 3. 智能扩展 (Smart Expansion)
系统根据需要自动创建agents、outputs、config等目录，用户无需手动管理复杂结构。

## Profile档案设计

### 个人概况.md (个人基础信息)
```markdown
# 个人概况

## 基本信息
- 姓名: [何增伟]
- 年龄: [42]
- 职业: [消费电子领域服务管理]
- 居住地: [北京]
- 时区: Asia/beijing

## 生活作息
- 起床时间: 07:00
- 睡觉时间: 00:00
- 工作时间: 09:00-18:00
- 休息日: 周六、周日

## 兴趣偏好
- 关注领域: [科技、健康、投资等]
- 阅读偏好: [技术书籍、科幻小说等]
- 娱乐方式: [电影、音乐、游戏、旅游等]

## 沟通风格
- 语言偏好: 中文
- 交流方式: 直接、简洁
- 信息密度: 中等
```

### 风格概况.md (时尚穿搭档案)
```markdown
# 风格概况

## 基本信息
- 身高: [180cm]
- 体重: [91kg]  
- 体型: [健壮]
- 肤色: [黄种偏黑]

## 风格偏好
- 整体风格: [简约/职业/休闲/潮流等]
- 喜爱颜色: [深色系]
- 避免颜色: [不适合的颜色]
- 场合需求: [工作/日常/社交/运动等]

## 衣橱现状
- 主要品牌: [始祖鸟/迪桑特/海丽罕森]
- 预算范围: [5000]
- 缺少单品: [正装]
- 购物偏好: [线上/线下/品牌店等]


### 健康概况.md (健康生活档案)
```markdown
# 健康概况

## 基本健康信息
- 身高: [180cm]
- 体重: [91kg]
- BMI: [自动计算]
- 血型: [血型]
- 已知过敏: [无]

## 运动状况
- 运动经验: [有经验等]
- 喜欢运动: [力量/有氧等]
- 运动时间: [早晨/下午/晚上]
- 运动频率: [每周6次]
- 当前目标: [减重等]

## 饮食习惯
- 饮食偏好: [杂食]
- 忌口食物: [不能吃的食物]
- 用餐时间: [09:00/12:00/20:30]
- 烹饪能力: [基础]

## 健康目标
- 短期目标: [1-3个月减重10kg]
- 长期目标: [体脂率15%左右]
- 健康关注点: [体重/体能/睡眠质量等]
```

### 目标概况.md (个人目标档案)
```markdown
# 目标概况

## 人生目标
- 长期愿景: 
- 健康：身体年龄小于实际10岁，维持85kg以下，拥有稳定作息。
- 财富：具备高现金流的系统资产，自主可控，无依赖性收入。
- 家庭：家庭成员之间深度连接、有爱、共成长。
- 工作：主业可控，副业创造自由度，有助人影响力。
- 自我：持续深度阅读，拥有独立思考与表达系统。
- 年度目标: [财务赚钱100万/体脂率15%/工作创造核心价值]
- 季度目标: [减重/赚钱]

## 工作发展
- 职业规划: [职业发展方向]
- 技能提升: [需要学习的技能]
- 工作效率: [提升效率的具体方向]
- 绩效目标: [工作相关的量化目标]

## 个人成长
- 学习计划: [正在学习或计划学习的内容]
- 习惯养成: [想要培养的好习惯]
- 自我反思: [反思的频率和方式]
- 成长指标: [衡量个人成长的具体指标]

## 生活品质
- 健康目标: [与健康概况.md关联]
- 财务目标: [储蓄、投资等财务规划]
- 人际关系: [社交和家庭关系目标]
- 兴趣爱好: [要培养或深入的兴趣]

## 追踪方式
- 记录频率: [每日/每周的记录习惯]
- 评估周期: [月度/季度的目标评估]
- 调整机制: [目标调整的触发条件]
```

## AI Agent设计

### Agent与Profile的关联关系

| Agent | 主要数据源 | 辅助数据源 | 核心功能 |
|-------|------------|------------|----------|
| NewsAgent | 个人概况.md | 目标概况.md | 基于兴趣偏好提供个性化新闻 |
| FashionAgent | 风格概况.md | 个人概况.md | 基于风格档案提供穿搭建议 |
| CoachAgent | 健康概况.md | 目标概况.md | 基于健康档案制定运动饮食计划 |
| ReporterAgent | 目标概况.md | 个人概况.md | 基于目标档案进行工作效率追踪 |
| ReflectionAgent | 目标概况.md | 所有档案 | 基于全部档案引导深度反思 |

### 核心系统组件

#### ProfileLoader (档案加载器)
```python
class ProfileLoader:
    def __init__(self, profile_dir: str = "profile/"):
        self.profile_dir = profile_dir
        self.profiles = {}
        
    def load_all_profiles(self) -> Dict[str, Any]:
        """加载所有个人档案"""
        self.profiles = {
            'personal': self.load_personal_profile(),
            'style': self.load_style_profile(),
            'health': self.load_health_profile(),
            'goals': self.load_goals_profile(),
            'vision': self.load_vision_from_concept()
        }
        return self.profiles
    
    def get_agent_context(self, agent_type: str) -> Dict[str, Any]:
        """为特定Agent获取相关的档案上下文"""
        context_mapping = {
            'NewsAgent': ['personal', 'goals'],
            'FashionAgent': ['style', 'personal'],
            'CoachAgent': ['health', 'goals'],
            'ReporterAgent': ['goals', 'personal'],
            'ReflectionAgent': ['goals', 'personal', 'health', 'style']
        }
        
        relevant_profiles = context_mapping.get(agent_type, ['personal'])
        return {key: self.profiles[key] for key in relevant_profiles}
```

#### AgentFactory (Agent工厂)
```python
class AgentFactory:
    def __init__(self, profile_loader: ProfileLoader):
        self.profile_loader = profile_loader
        
    def create_agent(self, agent_type: str) -> BaseAgent:
        """根据档案信息动态创建Agent"""
        # 获取相关档案上下文
        context = self.profile_loader.get_agent_context(agent_type)
        
        # 根据档案信息定制Agent配置
        config = self.generate_agent_config(agent_type, context)
        
        # 创建Agent实例
        agent_class = self.get_agent_class(agent_type)
        return agent_class(config, context)
    
    def generate_agent_config(self, agent_type: str, context: Dict) -> AgentConfig:
        """基于个人档案生成Agent配置"""
        # 根据个人偏好自动调整Agent行为
        pass
```

## 工作流程设计

### 系统启动流程
```
1. ProfileLoader 加载所有个人档案
2. AgentFactory 根据档案创建定制化Agent
3. MasterController 根据档案中的作息时间设置调度
4. 各Agent开始按照个人化配置工作
```

### 每日工作流程
```
07:00 系统唤醒
├── ProfileLoader 检查档案更新
├── NewsAgent 基于 [个人概况.兴趣偏好] 生成新闻简报
├── FashionAgent 基于 [风格概况] 和天气推荐穿搭
├── CoachAgent 基于 [健康概况] 制定今日运动饮食计划
└── ReporterAgent 基于 [目标概况] 制定今日工作重点

18:00 工作结束
├── ReporterAgent 基于今日工作生成效率分析
└── ReflectionAgent 基于 [目标概况] 引导深度反思

23:00 就寝前
└── 所有Agent将今日输出归档到 outputs/daily/
```

### 档案更新触发机制
```
当用户更新任何profile/*.md文件时:
1. ProfileLoader 自动重新加载相关档案
2. 受影响的Agent自动更新配置和行为模式
3. 系统记录变更日志到 outputs/archives/profile_changes.log
```

## 实施步骤

### 第一阶段: 核心Profile系统 (Week 1)
1. **创建基础Profile模板**
   - 设计4个核心档案文件模板
   - 实现ProfileLoader基础功能

2. **基础Agent框架**
   - 实现BaseAgent抽象类
   - 创建AgentFactory基础功能

### 第二阶段: 主要Agent实现 (Week 2-3)
1. **优先级Agent开发**
   - ReporterAgent (工作效率核心)
   - ReflectionAgent (个人成长核心)

2. **生活服务Agent**
   - NewsAgent (信息获取)
   - CoachAgent (健康管理)
   - FashionAgent (生活美学)

### 第三阶段: 系统集成 (Week 4)
1. **MasterController实现**
   - 智能调度系统
   - Agent协作机制

2. **输出系统完善**
   - 自动化输出归档
   - 历史数据分析

## 技术优势

### 1. 极简用户体验
用户只需维护4个简洁的档案文件，所有复杂技术实现自动处理。

### 2. 真正个性化
所有AI服务都基于详细的个人档案，实现真正的"千人千面"。

### 3. 档案驱动更新
修改档案文件即可实时调整AI行为，无需重启或复杂配置。

### 4. 渐进式扩展
可以根据需要轻松添加新的档案类型和对应的Agent。

这个架构既保持了文件结构的简洁性，又实现了功能的完整性，真正做到了"简洁而不简单"。