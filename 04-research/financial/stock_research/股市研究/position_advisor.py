"""
持仓分析和加仓建议模块
"""
import pandas as pd
import os
from datetime import datetime
from config import REPORTS_DIR
from fund_analyzer import FundAnalyzer
from investment_advisor import InvestmentAdvisor


class PositionAdvisor:
    """持仓分析顾问"""
    
    def __init__(self):
        self.analyzer = FundAnalyzer()
        self.advisor = InvestmentAdvisor()
    
    def analyze_positions(self, positions: dict) -> dict:
        """
        分析持仓并给出加仓建议
        
        Args:
            positions: 持仓字典，格式为 {基金代码: 持仓金额}
            
        Returns:
            分析结果字典
        """
        results = {
            'positions': positions,
            'analysis_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'funds_analysis': [],
            'recommendations': {}
        }
        
        fund_codes = list(positions.keys())
        
        # 分析每个持仓基金
        for fund_code, amount in positions.items():
            print(f"正在分析持仓基金 {fund_code}...")
            
            # 获取基金分析结果
            analysis = self.analyzer.analyze_fund(fund_code)
            if 'error' in analysis:
                print(f"  警告: {analysis['error']}")
                continue
            
            # 生成投资建议
            advice = self.advisor.generate_advice([analysis])[0]
            
            # 计算持仓占比和建议加仓金额
            total_amount = sum(positions.values())
            position_ratio = (amount / total_amount * 100) if total_amount > 0 else 0
            
            fund_result = {
                'fund_code': fund_code,
                'fund_name': self._get_fund_name(fund_code),
                'current_amount': amount,
                'position_ratio': round(position_ratio, 2),
                'analysis': analysis,
                'advice': advice,
                'add_position_recommendation': self._calculate_add_position(analysis, advice, amount, position_ratio)
            }
            
            results['funds_analysis'].append(fund_result)
            results['recommendations'][fund_code] = fund_result['add_position_recommendation']
        
        return results
    
    def _get_fund_name(self, fund_code: str) -> str:
        """获取基金名称"""
        try:
            from fund_crawler import FundCrawler
            crawler = FundCrawler()
            fund_info = crawler.get_fund_info(fund_code)
            if fund_info:
                return fund_info.get('name', f'基金{fund_code}')
            return f'基金{fund_code}'
        except Exception:
            return f'基金{fund_code}'
    
    def _calculate_add_position(self, analysis: dict, advice: dict, current_amount: float, position_ratio: float) -> dict:
        """
        计算加仓建议
        
        Args:
            analysis: 分析结果
            advice: 投资建议
            current_amount: 当前持仓金额
            position_ratio: 当前持仓占比
            
        Returns:
            加仓建议字典
        """
        metrics = analysis.get('metrics', {})
        action = advice.get('action', '持有')
        confidence = advice.get('confidence', '中等')
        
        # 获取收益率指标
        return_rate = metrics.get('return_rate', {})
        total_return = return_rate.get('total_return', 0)
        return_7d = return_rate.get('return_7d', 0)
        sharpe_ratio = metrics.get('sharpe_ratio', 0)
        max_drawdown = abs(metrics.get('max_drawdown', {}).get('max_drawdown', 0))
        risk_level = metrics.get('risk_level', '中等风险')
        
        # 根据投资建议和收益率计算加仓建议
        # 加仓策略：基于投资价值和市场表现，而不是单纯看持仓占比
        
        suggested_add_amount = 0
        action_recommendation = '维持'
        reason_parts = []
        
        # 策略1：如果投资建议是"买入"或"增持"，且收益率合理，建议加仓
        if action in ['买入', '增持']:
            if confidence == '高':
                # 高信心度，建议加仓15-20%
                suggested_add_amount = current_amount * 0.15
                action_recommendation = '加仓'
                reason_parts.append(f"投资建议为{action}，信心度高，建议加仓")
            elif confidence == '中等':
                # 中等信心度，建议加仓10-15%
                suggested_add_amount = current_amount * 0.10
                action_recommendation = '小幅加仓'
                reason_parts.append(f"投资建议为{action}，建议小幅加仓")
            else:
                # 低信心度，谨慎加仓
                suggested_add_amount = current_amount * 0.05
                action_recommendation = '谨慎加仓'
                reason_parts.append(f"投资建议为{action}，但信心度较低，建议谨慎加仓")
        
        # 策略2：如果投资建议是"持有"，但收益率较低（可能是低位），可以考虑加仓
        elif action == '持有':
            if total_return < -5 and return_7d < -3:
                # 收益率较低且近期下跌，可能是加仓机会
                if sharpe_ratio > -1 and max_drawdown < 10:
                    # 风险可控，建议加仓
                    suggested_add_amount = current_amount * 0.08
                    action_recommendation = '低位加仓'
                    reason_parts.append("当前收益率较低，风险可控，适合低位加仓")
                else:
                    suggested_add_amount = current_amount * 0.05
                    action_recommendation = '谨慎加仓'
                    reason_parts.append("收益率较低，但风险较高，建议谨慎加仓")
            elif total_return > 0 and return_7d > 0:
                # 收益率良好，可以小幅加仓
                suggested_add_amount = current_amount * 0.05
                action_recommendation = '小幅加仓'
                reason_parts.append("收益率良好，可以小幅加仓")
            elif total_return > -2 and return_7d > -3 and max_drawdown < 5:
                # 收益率略负但跌幅不大，风险可控，可以考虑小幅加仓
                suggested_add_amount = current_amount * 0.06
                action_recommendation = '小幅加仓'
                reason_parts.append("收益率略负但风险可控，适合小幅加仓")
            else:
                # 其他情况，维持仓位
                action_recommendation = '维持'
                reason_parts.append("建议维持当前仓位")
        
        # 策略3：如果投资建议是"减持"或"卖出"，不建议加仓
        elif action in ['减持', '卖出']:
            action_recommendation = '不建议加仓'
            if action == '卖出':
                reason_parts.append("投资建议为卖出，不建议加仓，建议考虑减仓")
            else:
                reason_parts.append("投资建议为减持，不建议加仓")
        
        # 根据持仓占比调整：如果单个基金占比过高（>30%），建议减少加仓
        if position_ratio > 30:
            suggested_add_amount *= 0.5
            reason_parts.append(f"当前持仓占比{position_ratio:.2f}%较高，已适当降低加仓建议")
        elif position_ratio > 20:
            suggested_add_amount *= 0.7
            reason_parts.append(f"当前持仓占比{position_ratio:.2f}%较高，已适当降低加仓建议")
        
        # 根据风险等级调整
        if risk_level in ['低风险', '中低风险']:
            suggested_add_amount *= 1.1
        elif risk_level == '高风险':
            suggested_add_amount *= 0.8
        
        # 根据夏普比率调整
        if sharpe_ratio > 1:
            suggested_add_amount *= 1.15
        elif sharpe_ratio < -2:
            suggested_add_amount *= 0.8
        
        # 确保加仓金额不为负
        suggested_add_amount = max(0, suggested_add_amount)
        
        # 如果建议加仓金额很小（<5000元），改为维持或小幅加仓
        if suggested_add_amount < 5000 and suggested_add_amount > 0:
            # 如果金额太小但原本建议加仓，改为小幅加仓并明确说明
            if action_recommendation in ['加仓', '低位加仓']:
                action_recommendation = '小幅加仓'
                reason_parts.append("考虑到持仓占比，建议小幅加仓")
            elif suggested_add_amount < 2000:
                action_recommendation = '维持'
                suggested_add_amount = 0
                if not reason_parts:
                    reason_parts.append("建议维持当前仓位")
        
        # 计算建议加仓比例
        suggested_add_ratio = (suggested_add_amount / current_amount * 100) if current_amount > 0 else 0
        
        return {
            'action': action_recommendation,
            'suggested_add_amount': round(suggested_add_amount, 2),
            'suggested_add_ratio': round(suggested_add_ratio, 2),
            'target_ratio': round(position_ratio, 2),  # 使用当前占比作为参考
            'current_ratio': round(position_ratio, 2),
            'reason': '; '.join(reason_parts) if reason_parts else "建议维持当前仓位",
            'confidence': confidence,
            'risk_level': risk_level,
            'investment_advice': action
        }
    
    def generate_add_position_report(self, positions: dict) -> str:
        """
        生成加仓建议报告
        
        Args:
            positions: 持仓字典
            
        Returns:
            报告文件路径
        """
        print("\n" + "=" * 80)
        print("开始分析持仓并生成加仓建议...")
        print("=" * 80)
        
        results = self.analyze_positions(positions)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_file = os.path.join(REPORTS_DIR, f"position_advice_{timestamp}.txt")
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("持仓分析和加仓建议报告\n")
            f.write(f"生成时间: {results['analysis_date']}\n")
            f.write("=" * 80 + "\n\n")
            
            # 计算总资产
            total_amount = sum(positions.values())
            f.write(f"总持仓金额: {total_amount:,.2f} 元\n")
            f.write(f"持仓基金数量: {len(positions)} 只\n\n")
            
            # 按建议加仓金额排序
            sorted_funds = sorted(
                results['funds_analysis'],
                key=lambda x: x['add_position_recommendation']['suggested_add_amount'],
                reverse=True
            )
            
            f.write("【加仓建议汇总】\n")
            f.write("-" * 80 + "\n")
            f.write(f"{'基金代码':<10} {'基金名称':<30} {'当前持仓':<15} {'建议操作':<10} {'建议加仓':<15} {'原因':<30}\n")
            f.write("-" * 80 + "\n")
            
            for fund in sorted_funds:
                code = fund['fund_code']
                name = fund['fund_name'][:28] if len(fund['fund_name']) > 28 else fund['fund_name']
                amount = fund['current_amount']
                rec = fund['add_position_recommendation']
                action = rec['action']
                add_amount = rec['suggested_add_amount']
                reason = rec['reason'][:28] if len(rec['reason']) > 28 else rec['reason']
                
                f.write(f"{code:<10} {name:<30} {amount:>12,.2f} {action:<10} {add_amount:>12,.2f} {reason:<30}\n")
            
            f.write("\n\n")
            
            # 详细分析
            f.write("【详细分析】\n")
            f.write("=" * 80 + "\n\n")
            
            for fund in sorted_funds:
                f.write(f"\n【基金代码: {fund['fund_code']}】{fund['fund_name']}\n")
                f.write("-" * 80 + "\n")
                
                f.write(f"当前持仓: {fund['current_amount']:,.2f} 元 ({fund['position_ratio']:.2f}%)\n\n")
                
                # 分析结果
                metrics = fund['analysis'].get('metrics', {})
                return_rate = metrics.get('return_rate', {})
                f.write("分析指标:\n")
                f.write(f"  总收益率: {return_rate.get('total_return', 0):.2f}%\n")
                f.write(f"  7日收益率: {return_rate.get('return_7d', 0):.2f}%\n")
                f.write(f"  波动率: {metrics.get('volatility', 0):.2f}%\n")
                f.write(f"  最大回撤: {abs(metrics.get('max_drawdown', {}).get('max_drawdown', 0)):.2f}%\n")
                f.write(f"  夏普比率: {metrics.get('sharpe_ratio', 0):.2f}\n")
                f.write(f"  风险等级: {metrics.get('risk_level', '未知')}\n\n")
                
                # 投资建议
                advice = fund['advice']
                f.write("投资建议:\n")
                f.write(f"  操作建议: {advice.get('action', '持有')}\n")
                f.write(f"  信心度: {advice.get('confidence', '中等')}\n")
                if advice.get('reason'):
                    f.write(f"  建议原因: {'; '.join(advice.get('reason', []))}\n")
                if advice.get('risk_warning'):
                    f.write(f"  风险提示: {'; '.join(advice.get('risk_warning', []))}\n")
                
                # 加仓建议
                rec = fund['add_position_recommendation']
                f.write(f"\n加仓建议:\n")
                f.write(f"  建议操作: {rec['action']}\n")
                f.write(f"  建议加仓金额: {rec['suggested_add_amount']:,.2f} 元\n")
                f.write(f"  建议加仓比例: {rec['suggested_add_ratio']:.2f}%\n")
                f.write(f"  目标持仓占比: {rec['target_ratio']:.2f}%\n")
                f.write(f"  当前持仓占比: {rec['current_ratio']:.2f}%\n")
                f.write(f"  建议原因: {rec['reason']}\n")
                f.write("\n")
        
        print(f"\n加仓建议报告已生成: {report_file}\n")
        
        # 打印简要建议
        print("\n【加仓建议摘要】")
        print("-" * 80)
        for fund in sorted_funds[:5]:  # 显示前5个
            rec = fund['add_position_recommendation']
            if rec['suggested_add_amount'] > 0:
                print(f"{fund['fund_name']} ({fund['fund_code']}): {rec['action']} {rec['suggested_add_amount']:,.2f}元")
        
        return report_file


if __name__ == "__main__":
    # 示例持仓数据（根据截图中的实际持仓）
    # 用户需要根据实际持仓更新这些数据
    positions = {
        "110020": 318089.07,  # 易方达沪深300ETF联接A
        "160119": 309820.61,  # 南方中证500ETF联接(LOF)A
        "011608": 288014.18,  # 易方达科创50联接A
        "110026": 107782.11,  # 易方达创业板ETF联接A
        "000071": 106731.47,  # 华夏恒生ETF联接(QDII)A
        "006327": 105465.26,  # 易方达中概互联ETF联接(QDII)A
    }
    
    advisor = PositionAdvisor()
    report_file = advisor.generate_add_position_report(positions)
    print(f"\n详细报告已保存至: {report_file}")

