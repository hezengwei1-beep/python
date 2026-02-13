#!/usr/bin/env python3
"""
新闻秋启动脚本
快速启动新闻秋的完整工作流程
"""

import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(__file__))

from agents.news_agent.news_agent import NewsAgent

def main():
    """启动新闻秋"""
    print("🚀 启动新闻秋...")
    
    try:
        # 初始化新闻秋
        news_agent = NewsAgent()
        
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

if __name__ == "__main__":
    main()

