"""
主程序入口
"""
import schedule
import time
from datetime import datetime
from fund_crawler import FundCrawler
from fund_analyzer import FundAnalyzer
from investment_advisor import InvestmentAdvisor
from config import FUND_CODES, SCHEDULE_TIME, REPORT_FORMAT


def daily_analysis():
    """每日分析任务"""
    print(f"\n{'='*80}")
    print(f"开始执行每日基金分析任务 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*80}\n")
    
    try:
        # 1. 抓取基金数据
        print("步骤1: 抓取基金数据...")
        crawler = FundCrawler()
        funds_df = crawler.crawl_funds(FUND_CODES)
        
        if funds_df.empty:
            print("警告: 未获取到基金数据，分析终止")
            return
        
        print(f"成功抓取 {len(funds_df)} 只基金的数据\n")
        
        # 2. 分析基金数据
        print("步骤2: 分析基金数据...")
        analyzer = FundAnalyzer()
        analysis_results = analyzer.analyze_all_funds(FUND_CODES)
        
        print(f"成功分析 {len(analysis_results)} 只基金\n")
        
        # 3. 生成投资建议
        print("步骤3: 生成投资建议...")
        advisor = InvestmentAdvisor()
        advice_list = advisor.generate_advice(analysis_results)
        
        print(f"成功生成 {len(advice_list)} 条投资建议\n")
        
        # 4. 生成报告
        print("步骤4: 生成分析报告...")
        report_file = advisor.generate_report(analysis_results, advice_list, format=REPORT_FORMAT)
        
        print(f"\n{'='*80}")
        print("每日分析任务完成！")
        print(f"报告已保存至: {report_file}")
        print(f"{'='*80}\n")
        
        # 打印简要建议
        print("\n【投资建议摘要】")
        print("-" * 80)
        for advice in advice_list:
            fund_code = advice.get('fund_code', '未知')
            action = advice.get('action', '持有')
            confidence = advice.get('confidence', '中等')
            print(f"基金 {fund_code}: {action} (信心度: {confidence})")
        
    except Exception as e:
        print(f"\n执行过程中出现错误: {str(e)}")
        import traceback
        traceback.print_exc()


def run_once():
    """立即执行一次分析"""
    daily_analysis()


def run_scheduled():
    """按计划执行"""
    print(f"定时任务已启动，将在每日 {SCHEDULE_TIME} 执行分析任务")
    print("按 Ctrl+C 退出程序\n")
    
    # 设置定时任务
    schedule.every().day.at(SCHEDULE_TIME).do(daily_analysis)
    
    # 立即执行一次
    daily_analysis()
    
    # 循环执行
    while True:
        schedule.run_pending()
        time.sleep(60)  # 每分钟检查一次


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == '--once':
        # 立即执行一次
        run_once()
    else:
        # 按计划执行
        run_scheduled()




