# Python 学习和练习环境

这是一个完整的Python学习和练习环境，包含了从基础到进阶的学习内容和练习项目。

## 环境设置

### 1. 创建虚拟环境
```bash
# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
# macOS/Linux:
source venv/bin/activate
# Windows:
# venv\Scripts\activate
```

### 2. 安装依赖
```bash
pip install -r requirements.txt
```

### 3. 验证安装
```bash
python --version
pip list
```

## 项目结构

```
python-learning/
├── README.md                 # 项目说明
├── requirements.txt          # 依赖包列表
├── setup.py                 # 项目配置
├── .gitignore              # Git忽略文件
├── exercises/              # 练习目录
│   ├── basics/            # 基础练习
│   ├── intermediate/      # 中级练习
│   └── advanced/          # 高级练习
├── examples/              # 示例代码
├── projects/              # 项目实战
├── tests/                 # 测试文件
└── notebooks/             # Jupyter笔记本
```

## 学习路径

### 1. 基础阶段 (exercises/basics/)
- 变量和数据类型
- 控制流程
- 函数和模块
- 文件操作
- 异常处理

### 2. 中级阶段 (exercises/intermediate/)
- 面向对象编程
- 列表推导式
- 装饰器
- 生成器
- 正则表达式

### 3. 高级阶段 (exercises/advanced/)
- 异步编程
- 多线程/多进程
- 网络编程
- 数据库操作
- 设计模式

## 使用方法

1. 按照学习路径逐步完成练习
2. 运行示例代码理解概念
3. 完成项目实战巩固技能
4. 使用测试验证代码正确性

## 开发工具

- **代码格式化**: `black .`
- **代码检查**: `flake8 .`
- **运行测试**: `pytest`
- **启动Jupyter**: `jupyter notebook`

## 学习资源

- [Python官方文档](https://docs.python.org/)
- [Real Python](https://realpython.com/)
- [Python-100-Days](https://github.com/jackfrued/Python-100-Days)

祝您学习愉快！🚀

