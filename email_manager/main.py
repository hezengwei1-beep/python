#!/usr/bin/env python3
"""网易邮箱大师邮件管理工具 - 主程序入口"""

import sys
import os
from pathlib import Path


def main():
    """主函数

    配置依赖注入容器并启动应用。
    容器配置是可选的，不调用也能正常运行（向后兼容）。
    """
    try:
        from src import ConsoleUI, Config
        from src.infrastructure.container import Container

        # 配置依赖注入容器（可选，提供更好的可测试性）
        Container.configure_default()

        # 创建配置并确保目录存在
        config = Config()
        config.ensure_directories()

        # 创建 UI（依赖会自动解析或使用默认实例）
        ui = ConsoleUI(config=config)
        ui.start()

    except KeyboardInterrupt:
        print("\n程序被用户中断")
        sys.exit(0)
    except Exception as e:
        print(f"程序发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
