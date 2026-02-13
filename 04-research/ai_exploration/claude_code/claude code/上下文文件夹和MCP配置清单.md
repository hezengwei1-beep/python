# 上下文文件夹和 MCP 配置清单

## 目录结构

```
claude-code-subagents/
├── context/                     # 上下文知识库
│   ├── agents/                  # Agent 专业知识
│   │   ├── frontend/
│   │   │   ├── react/
│   │   │   │   ├── hooks-patterns.md
│   │   │   │   ├── component-patterns.md
│   │   │   │   ├── state-management.md
│   │   │   │   └── performance-optimization.md
│   │   │   ├── vue/
│   │   │   │   ├── composition-api.md
│   │   │   │   ├── vuex-patterns.md
│   │   │   │   └── component-lifecycle.md
│   │   │   ├── css/
│   │   │   │   ├── responsive-design.md
│   │   │   │   ├── css-frameworks.md
│   │   │   │   └── styling-best-practices.md
│   │   │   └── accessibility/
│   │   │       ├── aria-guidelines.md
│   │   │       ├── keyboard-navigation.md
│   │   │       └── screen-reader-support.md
│   │   ├── backend/
│   │   │   ├── api-design/
│   │   │   │   ├── rest-api-patterns.md
│   │   │   │   ├── graphql-patterns.md
│   │   │   │   └── api-versioning.md
│   │   │   ├── database/
│   │   │   │   ├── sql-optimization.md
│   │   │   │   ├── nosql-patterns.md
│   │   │   │   └── database-migrations.md
│   │   │   ├── microservices/
│   │   │   │   ├── service-patterns.md
│   │   │   │   ├── communication-patterns.md
│   │   │   │   └── distributed-systems.md
│   │   │   └── authentication/
│   │   │       ├── jwt-patterns.md
│   │   │       ├── oauth-implementation.md
│   │   │       └── security-patterns.md
│   │   ├── devops/
│   │   │   ├── ci-cd/
│   │   │   │   ├── github-actions.md
│   │   │   │   ├── jenkins-pipelines.md
│   │   │   │   └── deployment-strategies.md
│   │   │   ├── containerization/
│   │   │   │   ├── docker-best-practices.md
│   │   │   │   ├── kubernetes-patterns.md
│   │   │   │   └── container-security.md
│   │   │   └── monitoring/
│   │   │       ├── prometheus-grafana.md
│   │   │       ├── logging-strategies.md
│   │   │       └── alerting-rules.md
│   │   ├── testing/
│   │   │   ├── unit-testing/
│   │   │   │   ├── jest-patterns.md
│   │   │   │   ├── pytest-patterns.md
│   │   │   │   └── mocking-strategies.md
│   │   │   ├── integration-testing/
│   │   │   │   ├── api-testing.md
│   │   │   │   ├── database-testing.md
│   │   │   │   └── contract-testing.md
│   │   │   └── e2e-testing/
│   │   │       ├── playwright-patterns.md
│   │   │       ├── cypress-patterns.md
│   │   │       └── test-automation.md
│   │   └── security/
│   │       ├── vulnerability-scanning/
│   │       │   ├── static-analysis-tools.md
│   │       │   ├── dependency-scanning.md
│   │       │   └── security-linting.md
│   │       ├── secure-coding/
│   │       │   ├── input-validation.md
│   │       │   ├── output-encoding.md
│   │       │   └── error-handling.md
│   │       └── defensive-tools/
│   │           ├── waf-configuration.md
│   │           ├── intrusion-detection.md
│   │           └── security-headers.md
│   ├── languages/              # 编程语言特定知识
│   │   ├── python/
│   │   │   ├── frameworks/
│   │   │   │   ├── django-patterns.md
│   │   │   │   ├── flask-patterns.md
│   │   │   │   ├── fastapi-patterns.md
│   │   │   │   └── async-patterns.md
│   │   │   ├── data-science/
│   │   │   │   ├── pandas-optimization.md
│   │   │   │   ├── numpy-patterns.md
│   │   │   │   └── scikit-learn-pipelines.md
│   │   │   └── best-practices/
│   │   │       ├── pep8-guidelines.md
│   │   │       ├── type-hints.md
│   │   │       └── performance-tips.md
│   │   ├── javascript/
│   │   │   ├── node-js/
│   │   │   │   ├── express-patterns.md
│   │   │   │   ├── middleware-patterns.md
│   │   │   │   └── async-await-patterns.md
│   │   │   ├── frontend/
│   │   │   │   ├── es6-features.md
│   │   │   │   ├── module-patterns.md
│   │   │   │   └── bundler-config.md
│   │   │   └── typescript/
│   │   │       ├── type-definitions.md
│   │   │       ├── generic-patterns.md
│   │   │       └── decorator-patterns.md
│   │   ├── go/
│   │   │   ├── concurrency/
│   │   │   │   ├── goroutine-patterns.md
│   │   │   │   ├── channel-patterns.md
│   │   │   │   └── sync-primitives.md
│   │   │   ├── web-development/
│   │   │   │   ├── gin-patterns.md
│   │   │   │   ├── grpc-patterns.md
│   │   │   │   └── middleware-patterns.md
│   │   │   └── performance/
│   │   │       ├── memory-optimization.md
│   │   │       ├── cpu-optimization.md
│   │   │       └── profiling-techniques.md
│   │   └── rust/
│   │       ├── memory-safety/
│   │       │   ├── ownership-patterns.md
│   │       │   ├── borrowing-guidelines.md
│   │       │   └── lifetime-management.md
│   │       ├── performance/
│   │       │   ├── zero-cost-abstractions.md
│   │       │   ├── simd-optimization.md
│   │       │   └── async-rust.md
│   │       └── ecosystem/
│   │           ├── cargo-patterns.md
│   │           ├── crate-selection.md
│   │           └── testing-patterns.md
│   ├── project-templates/       # 项目模板和脚手架
│   │   ├── web-applications/
│   │   │   ├── react-nextjs-template.md
│   │   │   ├── vue-nuxt-template.md
│   │   │   └── angular-template.md
│   │   ├── backend-services/
│   │   │   ├── express-api-template.md
│   │   │   ├── django-api-template.md
│   │   │   └── go-microservice-template.md
│   │   ├── mobile-apps/
│   │   │   ├── react-native-template.md
│   │   │   ├── flutter-template.md
│   │   │   └── ionic-template.md
│   │   └── desktop-apps/
│   │       ├── electron-template.md
│   │       ├── tauri-template.md
│   │       └── qt-template.md
│   └── knowledge-base/          # 通用技术知识
│       ├── architecture/
│       │   ├── design-patterns.md
│       │   ├── architectural-patterns.md
│       │   ├── system-design.md
│       │   └── scalability-patterns.md
│       ├── algorithms/
│       │   ├── sorting-algorithms.md
│       │   ├── search-algorithms.md
│       │   ├── graph-algorithms.md
│       │   └── dynamic-programming.md
│       ├── data-structures/
│       │   ├── array-patterns.md
│       │   ├── tree-patterns.md
│       │   ├── hash-table-patterns.md
│       │   └── queue-stack-patterns.md
│       └── troubleshooting/
│           ├── debugging-strategies.md
│           ├── performance-debugging.md
│           ├── memory-leaks.md
│           └── common-errors.md
├── mcp/                        # MCP 配置和实现
│   ├── config/
│   │   ├── agent-registry.json
│   │   ├── capability-matrix.json
│   │   ├── routing-rules.json
│   │   ├── authentication.json
│   │   └── rate-limiting.json
│   ├── schemas/
│   │   ├── message-schema.json
│   │   ├── task-schema.json
│   │   ├── result-schema.json
│   │   └── agent-config-schema.json
│   ├── agents/                 # Agent 实现
│   │   ├── base/
│   │   │   ├── base_agent.py
│   │   │   ├── agent_context.py
│   │   │   └── agent_result.py
│   │   ├── frontend/
│   │   │   ├── react_agent.py
│   │   │   ├── vue_agent.py
│   │   │   └── css_agent.py
│   │   ├── backend/
│   │   │   ├── api_agent.py
│   │   │   ├── database_agent.py
│   │   │   └── microservice_agent.py
│   │   ├── security/
│   │   │   ├── vulnerability_scanner.py
│   │   │   ├── security_auditor.py
│   │   │   └── defensive_advisor.py
│   │   └── testing/
│   │       ├── unit_test_agent.py
│   │       ├── integration_test_agent.py
│   │       └── e2e_test_agent.py
│   ├── core/                   # 核心 MCP 组件
│   │   ├── agent_manager.py
│   │   ├── message_router.py
│   │   ├── context_provider.py
│   │   ├── quality_controller.py
│   │   ├── task_scheduler.py
│   │   └── load_balancer.py
│   ├── tools/                  # Agent 工具集
│   │   ├── code_analyzers/
│   │   │   ├── ast_analyzer.py
│   │   │   ├── complexity_analyzer.py
│   │   │   └── dependency_analyzer.py
│   │   ├── generators/
│   │   │   ├── code_generator.py
│   │   │   ├── test_generator.py
│   │   │   └── doc_generator.py
│   │   ├── validators/
│   │   │   ├── syntax_validator.py
│   │   │   ├── security_validator.py
│   │   │   └── performance_validator.py
│   │   └── formatters/
│   │       ├── code_formatter.py
│   │       ├── doc_formatter.py
│   │       └── output_formatter.py
│   └── monitoring/             # 监控和度量
│       ├── metrics_collector.py
│       ├── performance_monitor.py
│       ├── error_tracker.py
│       └── dashboard/
│           ├── web_interface.py
│           ├── api_endpoints.py
│           └── visualization.py
├── custom-agents/              # 用户自定义 Agent
│   ├── templates/
│   │   ├── custom_agent_template.py
│   │   ├── agent_config_template.yaml
│   │   └── deployment_template.yaml
│   ├── examples/
│   │   ├── data_processing_agent/
│   │   ├── code_migration_agent/
│   │   └── documentation_agent/
│   └── registry/
│       ├── agent_metadata.json
│       ├── capability_index.json
│       └── deployment_history.json
└── deployment/                 # 部署配置
    ├── docker/
    │   ├── Dockerfile.agent-manager
    │   ├── Dockerfile.frontend-agent
    │   ├── Dockerfile.backend-agent
    │   └── docker-compose.yml
    ├── kubernetes/
    │   ├── namespace.yaml
    │   ├── agent-manager-deployment.yaml
    │   ├── agent-services.yaml
    │   └── configmaps.yaml
    └── scripts/
        ├── setup.sh
        ├── deploy.sh
        ├── update-agents.sh
        └── backup-context.sh
```

## 关键配置文件详情

### 1. Agent 注册配置 (mcp/config/agent-registry.json)
```json
{
  "agents": {
    "frontend-react": {
      "class": "ReactAgent",
      "module": "mcp.agents.frontend.react_agent",
      "capabilities": ["react_development", "jsx_analysis", "component_optimization"],
      "dependencies": ["@types/react", "react-testing-library"],
      "resource_limits": {
        "memory": "512MB",
        "cpu": "0.5",
        "timeout": 300
      }
    },
    "security-scanner": {
      "class": "SecurityAgent",
      "module": "mcp.agents.security.vulnerability_scanner",
      "capabilities": ["vulnerability_scanning", "dependency_audit", "security_review"],
      "tools": ["semgrep", "bandit", "safety"],
      "security_level": "defensive_only"
    }
  }
}
```

### 2. 任务路由规则 (mcp/config/routing-rules.json)
```json
{
  "routing_rules": [
    {
      "pattern": "*.tsx|*.jsx",
      "agent_types": ["frontend-react", "frontend-typescript"],
      "priority": "high"
    },
    {
      "task_type": "security_audit",
      "agent_types": ["security-scanner"],
      "required": true,
      "run_mode": "isolated"
    },
    {
      "task_complexity": "high",
      "coordination_mode": "expert_panel",
      "min_agents": 2,
      "max_agents": 5
    }
  ]
}
```

### 3. 能力矩阵 (mcp/config/capability-matrix.json)
```json
{
  "capabilities": {
    "react_development": {
      "agents": ["frontend-react", "frontend-general"],
      "expertise_levels": {
        "frontend-react": 10,
        "frontend-general": 7
      },
      "required_context": ["react-patterns", "component-lifecycle"],
      "tools": ["react-devtools", "storybook"]
    },
    "vulnerability_scanning": {
      "agents": ["security-scanner"],
      "expertise_levels": {
        "security-scanner": 10
      },
      "required_context": ["security-patterns", "cve-database"],
      "security_clearance": "defensive_only"
    }
  }
}
```

## 实现步骤

### 阶段 1: 基础架构 (Week 1-2)
1. **核心 MCP 组件开发**
   - BaseAgent 抽象类
   - AgentManager 和 MessageRouter
   - 基础通信协议

2. **上下文管理系统**
   - 上下文文件夹结构创建
   - ContextProvider 实现
   - 知识库索引系统

### 阶段 2: 核心 Agents (Week 3-4)
1. **前端开发 Agent**
   - React/Vue 组件分析
   - CSS 优化建议
   - 可访问性检查

2. **后端开发 Agent**
   - API 设计分析
   - 数据库优化
   - 性能建议

3. **安全 Agent**
   - 漏洞扫描（防御性）
   - 代码安全审查
   - 安全最佳实践

### 阶段 3: 高级特性 (Week 5-6)
1. **协作机制**
   - Pipeline 模式实现
   - 并行验证系统
   - 专家会诊机制

2. **性能优化**
   - 负载均衡算法
   - 缓存策略
   - 监控仪表板

### 阶段 4: 用户体验 (Week 7-8)
1. **自定义 Agent 框架**
   - Agent 配置语言
   - 部署自动化
   - 版本管理

2. **监控和维护**
   - 性能监控
   - 错误追踪
   - 自动恢复机制

## 部署检查清单

### 环境准备
- [ ] Docker 环境配置
- [ ] Kubernetes 集群（可选）
- [ ] 上下文文件夹完整性检查
- [ ] Agent 配置文件验证

### 核心组件部署
- [ ] Agent Manager 服务启动
- [ ] Message Router 配置
- [ ] Context Provider 初始化
- [ ] 各专业 Agent 注册

### 测试验证
- [ ] 单个 Agent 功能测试
- [ ] Agent 间通信测试
- [ ] 负载测试
- [ ] 安全扫描

### 监控设置
- [ ] 性能指标收集
- [ ] 日志聚合配置
- [ ] 告警规则设置
- [ ] 仪表板部署

这个架构提供了一个完整的、可扩展的 subagents 系统，支持多种编程语言和开发场景，同时保持了强大的安全性和性能。