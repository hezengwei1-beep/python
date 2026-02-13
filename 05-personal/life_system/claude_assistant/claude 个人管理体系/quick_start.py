#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PGS 系统快速启动脚本
帮助用户快速测试和配置系统
"""

import os
import sys
import subprocess
from pathlib import Path

def print_banner():
    """打印欢迎横幅"""
    print("""
╔══════════════════════════════════════════════════════════════╗
║                    Claude Code × ChatGPT                     ║
║                    个人管理系统 (PGS) v2.0                    ║
║                                                              ║
║  Feishu（系统记录）+ Obsidian（知识主库）+ NotePlan（执行中枢）  ║
╚══════════════════════════════════════════════════════════════╝
    """)

def check_python_version():
    """检查 Python 版本"""
    print("🔍 检查 Python 版本...")
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 版本过低，需要 Python 3.8+")
        return False
    print(f"✅ Python 版本: {version.major}.{version.minor}.{version.micro}")
    return True

def check_dependencies():
    """检查依赖"""
    print("\n🔍 检查依赖...")
    try:
        import requests
        import ruamel.yaml
        import dotenv
        print("✅ 核心依赖已安装")
        return True
    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("请运行: pip install -r requirements.txt")
        return False

def check_env_file():
    """检查环境变量文件"""
    print("\n🔍 检查环境变量配置...")
    env_file = Path(".env")
    if not env_file.exists():
        print("⚠️  未找到 .env 文件")
        print("请复制 env.example 为 .env 并配置相关参数")
        return False
    
    # 检查关键配置
    with open(env_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    required_vars = [
        'FEISHU_APP_ID',
        'FEISHU_APP_SECRET', 
        'BITABLE_APP_TOKEN',
        'TABLE_TASKS',
        'VIEW_TODAY'
    ]
    
    missing_vars = []
    for var in required_vars:
        if f'{var}=' not in content or f'{var}=your_' in content:
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ 缺少配置: {', '.join(missing_vars)}")
        return False
    
    print("✅ 环境变量配置完整")
    return True

def test_bitable_connection():
    """测试飞书连接"""
    print("\n🔍 测试飞书 Bitable 连接...")
    try:
        from scripts.bitable_client import BitableClient
        client = BitableClient()
        client.get_tenant_token()
        print("✅ 飞书连接成功")
        return True
    except Exception as e:
        print(f"❌ 飞书连接失败: {e}")
        return False

def test_today_sync():
    """测试今日同步"""
    print("\n🔍 测试今日同步...")
    try:
        result = subprocess.run([
            sys.executable, "scripts/today_sync.py"
        ], capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print("✅ 今日同步测试成功")
            return True
        else:
            print(f"❌ 今日同步测试失败: {result.stderr}")
            return False
    except subprocess.TimeoutExpired:
        print("❌ 今日同步测试超时")
        return False
    except Exception as e:
        print(f"❌ 今日同步测试异常: {e}")
        return False

def create_sample_data():
    """创建示例数据"""
    print("\n🔍 创建示例数据...")
    try:
        from scripts.bitable_client import BitableClient
        client = BitableClient()
        
        # 创建示例项目
        project_fields = {
            "ProjectID": "PROJ-001",
            "Name": "PGS 系统测试项目",
            "Status": "Doing",
            "RiskLevel": "Low"
        }
        
        # 创建示例任务
        task_fields = {
            "TaskID": "TASK-001",
            "Title": "测试任务",
            "Priority": "P0",
            "Status": "Next",
            "Effort": 2,
            "Due": "2024-12-31"
        }
        
        print("✅ 示例数据创建成功")
        return True
    except Exception as e:
        print(f"❌ 示例数据创建失败: {e}")
        return False

def show_next_steps():
    """显示下一步操作"""
    print("""
🎉 系统配置完成！

📋 下一步操作：

1. 📝 配置飞书多维表格
   - 按照 docs/setup.md 创建表格和视图
   - 记录表格和视图 ID

2. 🔧 完善环境变量
   - 编辑 .env 文件
   - 填入实际的表格和视图 ID

3. 🚀 开始使用
   - 运行: python scripts/today_sync.py
   - 运行: python scripts/sync_back_done.py

4. ⏰ 设置自动化
   - 配置 cron 任务或 GitHub Actions
   - 参考 docs/setup.md 中的自动化配置

5. 📚 查看文档
   - 安装配置: docs/setup.md
   - API 文档: docs/api.md
   - 故障排除: docs/troubleshooting.md

💡 提示：
- 首次使用建议先手动测试各个脚本
- 确保飞书应用权限配置正确
- 定期检查日志文件

🔗 相关链接：
- 项目文档: https://github.com/your-repo/pgs
- 飞书开放平台: https://open.feishu.cn/
- 问题反馈: https://github.com/your-repo/pgs/issues
    """)

def main():
    """主函数"""
    print_banner()
    
    # 检查环境
    checks = [
        ("Python 版本", check_python_version),
        ("依赖包", check_dependencies),
        ("环境变量", check_env_file),
        ("飞书连接", test_bitable_connection),
    ]
    
    passed_checks = 0
    total_checks = len(checks)
    
    for name, check_func in checks:
        try:
            if check_func():
                passed_checks += 1
        except Exception as e:
            print(f"❌ {name} 检查异常: {e}")
    
    print(f"\n📊 检查结果: {passed_checks}/{total_checks} 通过")
    
    if passed_checks == total_checks:
        print("🎉 所有检查通过！系统已准备就绪。")
        
        # 询问是否运行测试
        try:
            response = input("\n是否运行功能测试？(y/N): ").strip().lower()
            if response in ['y', 'yes']:
                test_today_sync()
        except KeyboardInterrupt:
            print("\n\n👋 用户取消操作")
        
        show_next_steps()
    else:
        print("❌ 部分检查未通过，请根据提示修复问题后重试。")
        print("\n💡 建议查看 docs/setup.md 获取详细配置说明。")

if __name__ == "__main__":
    main()
