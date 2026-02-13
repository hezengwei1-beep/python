"""
持仓分析和加仓建议主程序
根据用户实际持仓生成加仓建议
"""
from position_advisor import PositionAdvisor
from fund_crawler import FundCrawler

def main():
    """主函数"""
    print("=" * 80)
    print("持仓分析和加仓建议系统")
    print("=" * 80)
    
    # 根据截图中的实际持仓数据
    # 基金代码和持仓金额
    positions = {
        "110020": 318089.07,  # 易方达沪深300ETF联接A
        "160119": 309820.61,  # 南方中证500ETF联接(LOF)A
        "011608": 288014.18,  # 易方达科创50联接A
        "110026": 107782.11,  # 易方达创业板ETF联接A
        "000071": 106731.47,  # 华夏恒生ETF联接(QDII)A
        "006327": 105465.26,  # 易方达中概互联ETF联接(QDII)A
    }
    
    print("\n【当前持仓情况】")
    print("-" * 80)
    total_amount = sum(positions.values())
    print(f"总持仓金额: {total_amount:,.2f} 元")
    print(f"持仓基金数量: {len(positions)} 只\n")
    
    for code, amount in positions.items():
        ratio = (amount / total_amount * 100) if total_amount > 0 else 0
        print(f"  {code}: {amount:,.2f} 元 ({ratio:.2f}%)")
    
    print("\n" + "=" * 80)
    print("开始分析持仓并生成加仓建议...")
    print("=" * 80 + "\n")
    
    # 首先确保这些基金的数据已抓取
    print("步骤1: 确保持仓基金数据已抓取...")
    crawler = FundCrawler()
    fund_codes = list(positions.keys())
    crawler.crawl_funds(fund_codes)
    print(f"数据抓取完成\n")
    
    # 生成加仓建议
    advisor = PositionAdvisor()
    report_file = advisor.generate_add_position_report(positions)
    
    print("\n" + "=" * 80)
    print(f"分析完成！详细报告已保存至: {report_file}")
    print("=" * 80)

if __name__ == "__main__":
    main()



