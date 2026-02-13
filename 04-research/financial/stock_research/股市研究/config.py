"""
配置文件
"""
import os

# 数据存储路径
DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
REPORTS_DIR = os.path.join(os.path.dirname(__file__), 'reports')

# 创建必要的目录
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(REPORTS_DIR, exist_ok=True)

# 基金数据源配置
# 使用天天基金网API（示例，实际使用时需要根据实际情况调整）
FUND_API_BASE_URL = "http://fund.eastmoney.com"

# 需要分析的基金代码列表（场外代码）
FUND_CODES = [
    # 宽基
    "022448",  # 国泰基金 (中证A500)
    "022444",  # 景顺长城基金 (中证A500)
    "022455",  # 招商基金 (中证A500)
    "110020",  # 易方达沪深300
    "110026",  # 易方达创业板
    "011608",  # 易方达上证科创板50
    "160119",  # 南方中证500
    "011861",  # 南方中证1000
    "019870",  # 华泰柏瑞中证2000
    "000071",  # 华夏恒生
    "013402",  # 华夏恒生科技
    "040046",  # 华安纳斯达克100ETF
    
    # 行业主题策略
    "217019",  # 招商TMT50 (深证电子信息传媒产业50指数)
    "008975",  # 富国中证消费50
    "006327",  # 易方达中证海外互联
    "008887",  # 华夏国证半导体芯片
    "013013",  # 华夏中证新能源汽车
    "01594",   # 天弘中证银行 (中证银行指数) - 注意：此代码为5位
    "167301",  # 方正富邦中证保险
    "009051",  # 易方达中证红利
    "007466",  # 华泰柏瑞红利低波
    "012708",  # 东方红中证红利低波动
    
    # 债券
    "161119",  # 易方达中债新综合 (LOF)
    "003376",  # 广发7-10年国开债
]

# 分析指标配置
ANALYSIS_METRICS = {
    'return_rate': True,      # 收益率
    'volatility': True,        # 波动率
    'max_drawdown': True,     # 最大回撤
    'sharpe_ratio': True,     # 夏普比率
    'trend': True,            # 趋势分析
}

# 报告生成配置
REPORT_FORMAT = 'excel'  # excel 或 txt

# 定时任务配置
SCHEDULE_TIME = "09:00"  # 每日执行时间

