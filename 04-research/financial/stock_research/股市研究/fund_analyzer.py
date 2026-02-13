"""
基金数据分析模块
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List
import os
from config import DATA_DIR, ANALYSIS_METRICS


class FundAnalyzer:
    """基金数据分析器"""
    
    def __init__(self):
        self.metrics = ANALYSIS_METRICS
    
    def analyze_fund(self, fund_code: str) -> Dict:
        """
        分析单个基金的各项指标
        
        Args:
            fund_code: 基金代码
            
        Returns:
            分析结果字典
        """
        result = {
            'fund_code': fund_code,
            'analysis_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'metrics': {}
        }
        
        # 读取历史数据
        history_file = os.path.join(DATA_DIR, f"{fund_code}_history.csv")
        
        if not os.path.exists(history_file):
            result['error'] = f"未找到基金 {fund_code} 的历史数据"
            return result
        
        df = pd.read_csv(history_file)
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date')
        
        if df.empty or len(df) < 2:
            result['error'] = "历史数据不足，无法进行分析"
            return result
        
        # 计算各项指标
        if self.metrics.get('return_rate'):
            result['metrics']['return_rate'] = self._calculate_return_rate(df)
        
        if self.metrics.get('volatility'):
            result['metrics']['volatility'] = self._calculate_volatility(df)
        
        if self.metrics.get('max_drawdown'):
            result['metrics']['max_drawdown'] = self._calculate_max_drawdown(df)
        
        if self.metrics.get('sharpe_ratio'):
            result['metrics']['sharpe_ratio'] = self._calculate_sharpe_ratio(df)
        
        if self.metrics.get('trend'):
            result['metrics']['trend'] = self._analyze_trend(df)
        
        # 添加其他分析
        result['metrics']['recent_performance'] = self._analyze_recent_performance(df)
        result['metrics']['risk_level'] = self._assess_risk_level(result['metrics'])
        
        return result
    
    def _calculate_return_rate(self, df: pd.DataFrame) -> Dict:
        """计算收益率"""
        if len(df) < 2:
            return {}
        
        net_values = df['net_value'].values
        
        # 总收益率
        total_return = ((net_values[-1] - net_values[0]) / net_values[0]) * 100
        
        # 近期收益率（最近7天、30天）
        returns_7d = 0
        returns_30d = 0
        
        if len(df) >= 7:
            returns_7d = ((net_values[-1] - net_values[-7]) / net_values[-7]) * 100
        if len(df) >= 30:
            returns_30d = ((net_values[-1] - net_values[-30]) / net_values[-30]) * 100
        
        # 日均收益率
        daily_returns = np.diff(net_values) / net_values[:-1] * 100
        avg_daily_return = np.mean(daily_returns)
        
        return {
            'total_return': round(total_return, 2),
            'return_7d': round(returns_7d, 2),
            'return_30d': round(returns_30d, 2),
            'avg_daily_return': round(avg_daily_return, 2)
        }
    
    def _calculate_volatility(self, df: pd.DataFrame) -> float:
        """计算波动率（标准差）"""
        if len(df) < 2:
            return 0.0
        
        net_values = df['net_value'].values
        daily_returns = np.diff(net_values) / net_values[:-1] * 100
        volatility = np.std(daily_returns)
        
        return round(volatility, 2)
    
    def _calculate_max_drawdown(self, df: pd.DataFrame) -> Dict:
        """计算最大回撤"""
        if len(df) < 2:
            return {}
        
        net_values = df['net_value'].values
        cumulative_max = np.maximum.accumulate(net_values)
        drawdown = (net_values - cumulative_max) / cumulative_max * 100
        
        max_drawdown = np.min(drawdown)
        max_drawdown_idx = np.argmin(drawdown)
        max_drawdown_date = df.iloc[max_drawdown_idx]['date']
        
        return {
            'max_drawdown': round(max_drawdown, 2),
            'max_drawdown_date': str(max_drawdown_date),
            'recovery_status': '已恢复' if net_values[-1] >= cumulative_max[max_drawdown_idx] else '未恢复'
        }
    
    def _calculate_sharpe_ratio(self, df: pd.DataFrame, risk_free_rate: float = 0.03) -> float:
        """
        计算夏普比率
        
        Args:
            df: 基金数据
            risk_free_rate: 无风险利率（年化，默认3%）
        """
        if len(df) < 2:
            return 0.0
        
        net_values = df['net_value'].values
        daily_returns = np.diff(net_values) / net_values[:-1]
        
        # 年化收益率
        annual_return = np.mean(daily_returns) * 252
        
        # 年化波动率
        annual_volatility = np.std(daily_returns) * np.sqrt(252)
        
        if annual_volatility == 0:
            return 0.0
        
        # 夏普比率 = (收益率 - 无风险利率) / 波动率
        sharpe_ratio = (annual_return - risk_free_rate) / annual_volatility
        
        return round(sharpe_ratio, 2)
    
    def _analyze_trend(self, df: pd.DataFrame) -> Dict:
        """分析趋势"""
        if len(df) < 5:
            return {'trend': '数据不足'}
        
        net_values = df['net_value'].values
        recent_values = net_values[-10:] if len(net_values) >= 10 else net_values
        
        # 简单线性回归判断趋势
        x = np.arange(len(recent_values))
        coeffs = np.polyfit(x, recent_values, 1)
        slope = coeffs[0]
        
        if slope > 0.001:
            trend = '上升'
            strength = '强' if slope > 0.01 else '弱'
        elif slope < -0.001:
            trend = '下降'
            strength = '强' if slope < -0.01 else '弱'
        else:
            trend = '震荡'
            strength = '中性'
        
        # 计算移动平均线
        ma5 = np.mean(recent_values[-5:]) if len(recent_values) >= 5 else np.mean(recent_values)
        ma10 = np.mean(recent_values) if len(recent_values) >= 10 else np.mean(recent_values)
        
        return {
            'trend': trend,
            'strength': strength,
            'ma5': round(ma5, 4),
            'ma10': round(ma10, 4),
            'slope': round(slope, 6)
        }
    
    def _analyze_recent_performance(self, df: pd.DataFrame) -> Dict:
        """分析近期表现"""
        if len(df) < 7:
            return {}
        
        net_values = df['net_value'].values
        recent_7d = net_values[-7:]
        
        # 涨跌天数
        daily_changes = np.diff(recent_7d)
        up_days = np.sum(daily_changes > 0)
        down_days = np.sum(daily_changes < 0)
        flat_days = np.sum(daily_changes == 0)
        
        # 最大单日涨幅和跌幅
        daily_returns = daily_changes / recent_7d[:-1] * 100
        max_daily_gain = np.max(daily_returns) if len(daily_returns) > 0 else 0
        max_daily_loss = np.min(daily_returns) if len(daily_returns) > 0 else 0
        
        return {
            'up_days': int(up_days),
            'down_days': int(down_days),
            'flat_days': int(flat_days),
            'max_daily_gain': round(max_daily_gain, 2),
            'max_daily_loss': round(max_daily_loss, 2)
        }
    
    def _assess_risk_level(self, metrics: Dict) -> str:
        """评估风险等级"""
        volatility = metrics.get('volatility', 0)
        max_drawdown = abs(metrics.get('max_drawdown', {}).get('max_drawdown', 0))
        
        if volatility < 1.0 and max_drawdown < 5:
            return '低风险'
        elif volatility < 2.0 and max_drawdown < 10:
            return '中低风险'
        elif volatility < 3.5 and max_drawdown < 20:
            return '中等风险'
        elif volatility < 5.0 and max_drawdown < 30:
            return '中高风险'
        else:
            return '高风险'
    
    def analyze_all_funds(self, fund_codes: List[str]) -> List[Dict]:
        """
        批量分析多个基金
        
        Args:
            fund_codes: 基金代码列表
            
        Returns:
            分析结果列表
        """
        results = []
        
        for fund_code in fund_codes:
            print(f"正在分析基金 {fund_code}...")
            result = self.analyze_fund(fund_code)
            results.append(result)
        
        return results




