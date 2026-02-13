"""
投资建议生成模块
"""
from typing import Dict, List
from datetime import datetime
import pandas as pd
import os
from config import REPORTS_DIR


class InvestmentAdvisor:
    """投资建议生成器"""
    
    def __init__(self):
        pass
    
    def generate_advice(self, analysis_results: List[Dict]) -> List[Dict]:
        """
        根据分析结果生成投资建议
        
        Args:
            analysis_results: 分析结果列表
            
        Returns:
            包含建议的字典列表
        """
        advice_list = []
        
        for result in analysis_results:
            if 'error' in result:
                advice_list.append({
                    'fund_code': result.get('fund_code', '未知'),
                    'advice': '数据不足，无法给出建议',
                    'reason': result['error']
                })
                continue
            
            fund_code = result.get('fund_code', '未知')
            metrics = result.get('metrics', {})
            
            advice = self._generate_single_advice(fund_code, metrics)
            advice_list.append(advice)
        
        return advice_list
    
    def _generate_single_advice(self, fund_code: str, metrics: Dict) -> Dict:
        """为单个基金生成建议"""
        advice = {
            'fund_code': fund_code,
            'advice_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'action': '持有',
            'confidence': '中等',
            'reason': [],
            'suggested_position': '适中',
            'risk_warning': []
        }
        
        # 分析收益率
        return_rate = metrics.get('return_rate', {})
        total_return = return_rate.get('total_return', 0)
        return_7d = return_rate.get('return_7d', 0)
        return_30d = return_rate.get('return_30d', 0)
        
        # 分析波动率
        volatility = metrics.get('volatility', 0)
        
        # 分析最大回撤
        max_drawdown = metrics.get('max_drawdown', {})
        drawdown_value = abs(max_drawdown.get('max_drawdown', 0))
        
        # 分析夏普比率
        sharpe_ratio = metrics.get('sharpe_ratio', 0)
        
        # 分析趋势
        trend = metrics.get('trend', {})
        trend_direction = trend.get('trend', '震荡')
        
        # 风险等级
        risk_level = metrics.get('risk_level', '中等风险')
        
        # 生成建议逻辑
        reasons = []
        confidence_factors = []
        
        # 收益率分析
        if total_return > 10:
            reasons.append(f"总收益率较高（{total_return:.2f}%），表现良好")
            confidence_factors.append('positive')
        elif total_return < -5:
            reasons.append(f"总收益率为负（{total_return:.2f}%），需要关注")
            confidence_factors.append('negative')
        
        if return_7d > 2:
            reasons.append(f"近期7日收益率{return_7d:.2f}%，表现强劲")
            confidence_factors.append('positive')
        elif return_7d < -2:
            reasons.append(f"近期7日收益率{return_7d:.2f}%，出现下跌")
            confidence_factors.append('negative')
        
        # 波动率分析
        if volatility > 3:
            advice['risk_warning'].append(f"波动率较高（{volatility:.2f}%），风险较大")
        elif volatility < 1:
            reasons.append(f"波动率较低（{volatility:.2f}%），相对稳定")
            confidence_factors.append('positive')
        
        # 最大回撤分析
        if drawdown_value > 15:
            advice['risk_warning'].append(f"最大回撤较大（{drawdown_value:.2f}%），风险较高")
            confidence_factors.append('negative')
        elif drawdown_value < 5:
            reasons.append(f"最大回撤较小（{drawdown_value:.2f}%），风险控制较好")
            confidence_factors.append('positive')
        
        # 夏普比率分析
        if sharpe_ratio > 1.5:
            reasons.append(f"夏普比率较高（{sharpe_ratio:.2f}），风险调整后收益优秀")
            confidence_factors.append('positive')
            advice['confidence'] = '高'
        elif sharpe_ratio < 0.5:
            reasons.append(f"夏普比率较低（{sharpe_ratio:.2f}），风险调整后收益一般")
            confidence_factors.append('negative')
        
        # 趋势分析
        if trend_direction == '上升':
            reasons.append("近期趋势向上，走势良好")
            confidence_factors.append('positive')
        elif trend_direction == '下降':
            reasons.append("近期趋势向下，需要谨慎")
            confidence_factors.append('negative')
        
        # 综合判断生成建议
        positive_count = confidence_factors.count('positive')
        negative_count = confidence_factors.count('negative')
        
        if positive_count > negative_count and sharpe_ratio > 1.0:
            if return_7d > 3 and trend_direction == '上升':
                advice['action'] = '买入'
                advice['suggested_position'] = '适中'
            elif return_7d > 1:
                advice['action'] = '增持'
                advice['suggested_position'] = '适中'
            else:
                advice['action'] = '持有'
        elif negative_count > positive_count or drawdown_value > 20:
            if drawdown_value > 25:
                advice['action'] = '卖出'
                advice['suggested_position'] = '清仓'
                advice['risk_warning'].append("风险过高，建议考虑减仓或卖出")
            else:
                advice['action'] = '减持'
                advice['suggested_position'] = '轻仓'
        else:
            advice['action'] = '持有'
            advice['suggested_position'] = '适中'
        
        # 设置信心度
        if positive_count - negative_count >= 3:
            advice['confidence'] = '高'
        elif positive_count - negative_count <= -3:
            advice['confidence'] = '低'
        else:
            advice['confidence'] = '中等'
        
        advice['reason'] = reasons if reasons else ["暂无特殊分析"]
        
        return advice
    
    def generate_report(self, analysis_results: List[Dict], advice_list: List[Dict], 
                       format: str = 'excel') -> str:
        """
        生成投资建议报告
        
        Args:
            analysis_results: 分析结果列表
            advice_list: 建议列表
            format: 报告格式（excel 或 txt）
            
        Returns:
            报告文件路径
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        if format == 'excel':
            return self._generate_excel_report(analysis_results, advice_list, timestamp)
        else:
            return self._generate_txt_report(analysis_results, advice_list, timestamp)
    
    def _generate_excel_report(self, analysis_results: List[Dict], advice_list: List[Dict], 
                              timestamp: str) -> str:
        """生成Excel报告"""
        report_file = os.path.join(REPORTS_DIR, f"fund_analysis_report_{timestamp}.xlsx")
        
        with pd.ExcelWriter(report_file, engine='openpyxl') as writer:
            # 汇总表
            summary_data = []
            for analysis, advice in zip(analysis_results, advice_list):
                metrics = analysis.get('metrics', {})
                return_rate = metrics.get('return_rate', {})
                
                summary_data.append({
                    '基金代码': analysis.get('fund_code', ''),
                    '建议操作': advice.get('action', ''),
                    '信心度': advice.get('confidence', ''),
                    '总收益率(%)': return_rate.get('total_return', 0),
                    '7日收益率(%)': return_rate.get('return_7d', 0),
                    '30日收益率(%)': return_rate.get('return_30d', 0),
                    '波动率(%)': metrics.get('volatility', 0),
                    '最大回撤(%)': abs(metrics.get('max_drawdown', {}).get('max_drawdown', 0)),
                    '夏普比率': metrics.get('sharpe_ratio', 0),
                    '风险等级': metrics.get('risk_level', ''),
                    '建议仓位': advice.get('suggested_position', '')
                })
            
            df_summary = pd.DataFrame(summary_data)
            df_summary.to_excel(writer, sheet_name='投资建议汇总', index=False)
            
            # 详细分析表
            detail_data = []
            for analysis, advice in zip(analysis_results, advice_list):
                detail_data.append({
                    '基金代码': analysis.get('fund_code', ''),
                    '分析日期': analysis.get('analysis_date', ''),
                    '建议操作': advice.get('action', ''),
                    '建议原因': '; '.join(advice.get('reason', [])),
                    '风险提示': '; '.join(advice.get('risk_warning', [])) if advice.get('risk_warning') else '无'
                })
            
            df_detail = pd.DataFrame(detail_data)
            df_detail.to_excel(writer, sheet_name='详细分析', index=False)
        
        print(f"Excel报告已生成: {report_file}")
        return report_file
    
    def _generate_txt_report(self, analysis_results: List[Dict], advice_list: List[Dict], 
                           timestamp: str) -> str:
        """生成文本报告"""
        report_file = os.path.join(REPORTS_DIR, f"fund_analysis_report_{timestamp}.txt")
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("中国基金投资分析报告\n")
            f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 80 + "\n\n")
            
            for analysis, advice in zip(analysis_results, advice_list):
                fund_code = analysis.get('fund_code', '未知')
                metrics = analysis.get('metrics', {})
                
                f.write(f"\n【基金代码: {fund_code}】\n")
                f.write("-" * 80 + "\n")
                
                # 分析结果
                f.write("\n分析结果:\n")
                return_rate = metrics.get('return_rate', {})
                f.write(f"  总收益率: {return_rate.get('total_return', 0):.2f}%\n")
                f.write(f"  7日收益率: {return_rate.get('return_7d', 0):.2f}%\n")
                f.write(f"  30日收益率: {return_rate.get('return_30d', 0):.2f}%\n")
                f.write(f"  波动率: {metrics.get('volatility', 0):.2f}%\n")
                f.write(f"  最大回撤: {abs(metrics.get('max_drawdown', {}).get('max_drawdown', 0)):.2f}%\n")
                f.write(f"  夏普比率: {metrics.get('sharpe_ratio', 0):.2f}\n")
                f.write(f"  风险等级: {metrics.get('risk_level', '未知')}\n")
                
                # 投资建议
                f.write("\n投资建议:\n")
                f.write(f"  操作建议: {advice.get('action', '持有')}\n")
                f.write(f"  信心度: {advice.get('confidence', '中等')}\n")
                f.write(f"  建议仓位: {advice.get('suggested_position', '适中')}\n")
                
                reasons = advice.get('reason', [])
                if reasons:
                    f.write(f"  建议原因:\n")
                    for reason in reasons:
                        f.write(f"    - {reason}\n")
                
                warnings = advice.get('risk_warning', [])
                if warnings:
                    f.write(f"  风险提示:\n")
                    for warning in warnings:
                        f.write(f"    ⚠ {warning}\n")
                
                f.write("\n")
        
        print(f"文本报告已生成: {report_file}")
        return report_file

