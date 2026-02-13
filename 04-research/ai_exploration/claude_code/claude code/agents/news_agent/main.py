#!/usr/bin/env python3
"""
新闻秋 (NewsAgent) 主程序
启动新闻秋的完整工作流程
"""

import sys
import os
import argparse
from datetime import datetime

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from agents.news_agent.news_agent import NewsAgent

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="新闻秋 - 信息获取专家")
    parser.add_argument(
        "--config", 
        default="config/news_config.json",
        help="配置文件路径"
    )
    parser.add_argument(
        "--test", 
        action="store_true",
        help="测试模式"
    )
    parser.add_argument(
        "--verbose", 
        action="store_true",
        help="详细输出"
    )
    
    args = parser.parse_args()
    
    print("=" * 50)
    print("📰 新闻秋 (NewsAgent) 启动中...")
    print("=" * 50)
    
    try:
        # 初始化新闻秋
        news_agent = NewsAgent(config_path=args.config)
        
        if args.test:
            print("🧪 测试模式启动")
            # 运行测试
            result = news_agent.run()
            print(f"✅ 测试完成: {result}")
        else:
            print("🚀 开始执行新闻秋工作流程...")
            # 运行完整工作流程
            result = news_agent.run()
            
            if result["success"]:
                print("✅ 新闻秋工作完成!")
                print(f"📊 处理新闻数量: {result['news_count']}")
                print(f"📁 简报文件: {result['filepath']}")
                print(f"📤 飞书发送: {'成功' if result['lark_sent'] else '跳过'}")
            else:
                print("❌ 新闻秋工作失败!")
                print(f"错误信息: {result['error']}")
        
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

