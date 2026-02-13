# -*- coding: utf-8 -*-
"""
工具函数模块

提供配置加载、日志设置、环境变量处理等通用功能
"""

import os
import re
import logging
from pathlib import Path
from datetime import datetime
from typing import Any, Dict, Optional

import yaml
from dotenv import load_dotenv
from dateutil import tz


def load_env() -> None:
    """
    加载环境变量

    从项目根目录的 .env 文件加载环境变量
    """
    # 查找项目根目录
    current_dir = Path(__file__).parent.parent
    env_file = current_dir / ".env"

    if env_file.exists():
        load_dotenv(env_file)
        logging.debug(f"已加载环境变量文件: {env_file}")
    else:
        logging.warning(f"未找到环境变量文件: {env_file}")


def expand_env_vars(config: Dict[str, Any]) -> Dict[str, Any]:
    """
    递归展开配置中的环境变量

    将 ${VAR_NAME} 格式的字符串替换为对应的环境变量值

    Args:
        config: 配置字典

    Returns:
        展开环境变量后的配置字典
    """
    def expand_value(value: Any) -> Any:
        if isinstance(value, str):
            # 匹配 ${VAR_NAME} 格式
            pattern = r'\$\{([^}]+)\}'
            matches = re.findall(pattern, value)
            for var_name in matches:
                env_value = os.environ.get(var_name, "")
                value = value.replace(f"${{{var_name}}}", env_value)
            return value
        elif isinstance(value, dict):
            return {k: expand_value(v) for k, v in value.items()}
        elif isinstance(value, list):
            return [expand_value(item) for item in value]
        else:
            return value

    return expand_value(config)


def load_config(config_path: Optional[str] = None) -> Dict[str, Any]:
    """
    加载配置文件

    Args:
        config_path: 配置文件路径，默认为 config/config.yaml

    Returns:
        配置字典

    Raises:
        FileNotFoundError: 配置文件不存在
        yaml.YAMLError: YAML 解析错误
    """
    # 加载环境变量
    load_env()

    # 确定配置文件路径
    if config_path is None:
        project_root = Path(__file__).parent.parent
        config_path = project_root / "config" / "config.yaml"
    else:
        config_path = Path(config_path)

    if not config_path.exists():
        raise FileNotFoundError(f"配置文件不存在: {config_path}")

    # 读取配置文件
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    # 展开环境变量
    config = expand_env_vars(config)

    logging.info(f"已加载配置文件: {config_path}")
    return config


def load_categories(categories_path: Optional[str] = None) -> Dict[str, Any]:
    """
    加载分类规则配置

    Args:
        categories_path: 分类配置文件路径，默认为 config/categories.yaml

    Returns:
        分类规则字典
    """
    if categories_path is None:
        project_root = Path(__file__).parent.parent
        categories_path = project_root / "config" / "categories.yaml"
    else:
        categories_path = Path(categories_path)

    if not categories_path.exists():
        raise FileNotFoundError(f"分类配置文件不存在: {categories_path}")

    with open(categories_path, 'r', encoding='utf-8') as f:
        categories = yaml.safe_load(f)

    logging.info(f"已加载分类配置: {categories_path}")
    return categories


def setup_logging(config: Optional[Dict[str, Any]] = None) -> logging.Logger:
    """
    设置日志配置

    Args:
        config: 配置字典，包含 logging 部分

    Returns:
        配置好的 logger 实例
    """
    # 默认配置
    log_level = logging.INFO
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    log_file = None

    # 从配置中读取
    if config and "logging" in config:
        log_config = config["logging"]
        level_str = log_config.get("level", "INFO").upper()
        log_level = getattr(logging, level_str, logging.INFO)
        log_format = log_config.get("format", log_format)
        log_file = log_config.get("file")

    # 创建 logger
    logger = logging.getLogger("email_processor")
    logger.setLevel(log_level)

    # 清除现有处理器
    logger.handlers.clear()

    # 创建格式器
    formatter = logging.Formatter(log_format)

    # 控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # 文件处理器
    if log_file:
        project_root = Path(__file__).parent.parent
        log_path = project_root / log_file
        log_path.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.FileHandler(log_path, encoding='utf-8')
        file_handler.setLevel(log_level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

        logger.info(f"日志文件: {log_path}")

    return logger


def get_project_root() -> Path:
    """
    获取项目根目录路径

    Returns:
        项目根目录的 Path 对象
    """
    return Path(__file__).parent.parent


def format_datetime(
    dt: datetime,
    timezone_str: str = "Asia/Shanghai",
    format_str: str = "%Y-%m-%d %H:%M"
) -> str:
    """
    格式化日期时间

    Args:
        dt: datetime 对象
        timezone_str: 时区字符串
        format_str: 输出格式

    Returns:
        格式化后的字符串
    """
    target_tz = tz.gettz(timezone_str)
    if dt.tzinfo is None:
        # 假设是 UTC 时间
        dt = dt.replace(tzinfo=tz.UTC)

    local_dt = dt.astimezone(target_tz)
    return local_dt.strftime(format_str)


def truncate_text(text: str, max_length: int = 5000) -> str:
    """
    截断文本到指定长度

    Args:
        text: 原始文本
        max_length: 最大长度

    Returns:
        截断后的文本，如果截断则添加省略号
    """
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."


def clean_email_body(body: str) -> str:
    """
    清理邮件正文

    移除多余的空白、HTML 残留等

    Args:
        body: 原始正文

    Returns:
        清理后的正文
    """
    # 移除 HTML 标签残留
    body = re.sub(r'<[^>]+>', '', body)

    # 移除多余的空行
    body = re.sub(r'\n\s*\n', '\n\n', body)

    # 移除行首尾空白
    lines = [line.strip() for line in body.split('\n')]
    body = '\n'.join(lines)

    # 移除首尾空白
    body = body.strip()

    return body


def extract_email_address(from_header: str) -> str:
    """
    从邮件头提取邮箱地址

    Args:
        from_header: 发件人头信息，如 "张三 <zhangsan@example.com>"

    Returns:
        邮箱地址
    """
    # 尝试匹配 <email> 格式
    match = re.search(r'<([^>]+)>', from_header)
    if match:
        return match.group(1)

    # 尝试匹配纯邮箱格式
    match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', from_header)
    if match:
        return match.group(0)

    return from_header


def get_sender_name(from_header: str) -> str:
    """
    从邮件头提取发件人名称

    Args:
        from_header: 发件人头信息

    Returns:
        发件人名称
    """
    # 尝试提取 <email> 之前的部分
    match = re.match(r'^([^<]+)<', from_header)
    if match:
        name = match.group(1).strip()
        # 移除引号
        name = name.strip('"\'')
        return name if name else extract_email_address(from_header)

    return extract_email_address(from_header)


def ensure_dir(path: str | Path) -> Path:
    """
    确保目录存在，不存在则创建

    Args:
        path: 目录路径

    Returns:
        目录的 Path 对象
    """
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_date_string(format_str: str = "%Y-%m-%d") -> str:
    """
    获取当前日期字符串

    Args:
        format_str: 日期格式

    Returns:
        格式化的日期字符串
    """
    return datetime.now().strftime(format_str)
