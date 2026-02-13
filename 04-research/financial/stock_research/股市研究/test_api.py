"""
测试天天基金API接入
"""
from fund_crawler import FundCrawler

def test_single_fund():
    """测试单个基金数据抓取"""
    print("=" * 80)
    print("测试天天基金API接入")
    print("=" * 80)
    
    crawler = FundCrawler()
    
    # 测试一个基金代码（易方达沪深300）
    test_code = "110020"
    print(f"\n正在测试基金代码: {test_code}")
    print("-" * 80)
    
    # 测试获取基本信息
    print("\n1. 测试获取基金基本信息...")
    fund_info = crawler.get_fund_info(test_code)
    
    if fund_info:
        print(f"✓ 成功获取基金信息:")
        print(f"  基金代码: {fund_info['code']}")
        print(f"  基金名称: {fund_info['name']}")
        print(f"  最新净值: {fund_info['net_value']}")
        print(f"  更新时间: {fund_info['update_time']}")
    else:
        print("✗ 获取基金信息失败")
        return
    
    # 测试获取历史数据
    print("\n2. 测试获取历史净值数据...")
    history_df = crawler.get_fund_history(test_code, days=30)
    
    if not history_df.empty:
        print(f"✓ 成功获取历史数据，共 {len(history_df)} 条记录")
        print(f"\n最近5条数据:")
        print(history_df.tail(5).to_string(index=False))
        print(f"\n数据统计:")
        print(f"  日期范围: {history_df['date'].min()} 至 {history_df['date'].max()}")
        print(f"  最新净值: {history_df['net_value'].iloc[-1]}")
        print(f"  最高净值: {history_df['net_value'].max()}")
        print(f"  最低净值: {history_df['net_value'].min()}")
    else:
        print("✗ 获取历史数据失败")
    
    print("\n" + "=" * 80)
    print("测试完成！")
    print("=" * 80)

if __name__ == "__main__":
    test_single_fund()



