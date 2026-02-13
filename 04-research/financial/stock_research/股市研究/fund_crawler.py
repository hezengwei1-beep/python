"""
基金数据抓取模块
"""
import requests
import pandas as pd
import json
import re
from datetime import datetime, timedelta
import time
from typing import List, Dict
import os
from config import DATA_DIR, FUND_API_BASE_URL


class FundCrawler:
    """基金数据爬虫"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def get_fund_info(self, fund_code: str) -> Dict:
        """
        获取单个基金的基本信息
        
        Args:
            fund_code: 基金代码
            
        Returns:
            基金信息字典
        """
        try:
            # 天天基金API获取基金基本信息
            # 使用基金详情页API获取最新净值
            url = f"http://fund.eastmoney.com/{fund_code}.html"
            response = self.session.get(url, timeout=10)
            # 设置正确的编码
            response.encoding = 'utf-8'
            
            fund_info = {
                'code': fund_code,
                'name': '未知基金',
                'net_value': 0.0,
                'update_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            if response.status_code == 200:
                # 从HTML中提取基金名称和净值
                html_text = response.text
                
                # 提取基金名称（从title标签）
                name_match = re.search(r'<title>([^<]+)</title>', html_text)
                if name_match:
                    title = name_match.group(1)
                    # 处理编码问题
                    try:
                        fund_info['name'] = title.split('(')[0].strip()
                    except Exception:
                        fund_info['name'] = title.strip()
                
                # 尝试从基金详情页的HTML中提取最新净值
                # 查找净值相关的数据
                net_value_patterns = [
                    r'class="dataItem02">[^<]*<span[^>]*>([0-9.]+)</span>',  # 常见净值显示格式
                    r'净值[^0-9]*([0-9]+\.[0-9]{4})',  # 净值: 数字格式
                    r'DWJZ["\']?\s*:\s*["\']?([0-9.]+)["\']?',  # DWJZ字段
                ]
                
                for pattern in net_value_patterns:
                    match = re.search(pattern, html_text)
                    if match:
                        try:
                            fund_info['net_value'] = float(match.group(1))
                            if fund_info['net_value'] > 0:
                                break
                        except Exception:
                            continue
                
                # 使用API接口获取实时净值
                api_url = f"http://fund.eastmoney.com/js/{fund_code}.js"
                api_response = self.session.get(api_url, timeout=10)
                
                if api_response.status_code == 200:
                    # 设置正确的编码
                    api_response.encoding = 'utf-8'
                    js_text = api_response.text
                    
                    # 提取基金名称（如果之前未获取到）
                    if fund_info['name'] == '未知基金':
                        name_match = re.search(r'fS_name\s*=\s*["\']([^"\']+)["\']', js_text)
                        if name_match:
                            fund_info['name'] = name_match.group(1)
                    
                    # 提取最新净值
                    if fund_info['net_value'] == 0.0:
                        net_value_patterns = [
                            r'fS_netvalue\s*=\s*["\']?([0-9.]+)["\']?',
                            r'DWJZ["\']?\s*:\s*["\']?([0-9.]+)["\']?',
                            r'GSZ\s*=\s*["\']?([0-9.]+)["\']?',  # 估算净值
                        ]
                        for pattern in net_value_patterns:
                            match = re.search(pattern, js_text)
                            if match:
                                try:
                                    fund_info['net_value'] = float(match.group(1))
                                    if fund_info['net_value'] > 0:
                                        break
                                except Exception:
                                    continue
                
                # 如果还是没有获取到净值，尝试从历史数据中获取最新一条
                if fund_info['net_value'] == 0.0:
                    history_df = self.get_fund_history(fund_code, days=1)
                    if not history_df.empty:
                        fund_info['net_value'] = history_df['net_value'].iloc[-1]
                
                return fund_info
            else:
                print(f"获取基金 {fund_code} 信息失败，状态码: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"获取基金 {fund_code} 信息时出错: {str(e)}")
            return None
    
    def get_fund_history(self, fund_code: str, days: int = 90) -> pd.DataFrame:
        """
        获取基金历史净值数据
        
        Args:
            fund_code: 基金代码
            days: 获取最近多少天的数据
            
        Returns:
            包含历史净值数据的DataFrame
        """
        try:
            # 使用天天基金API获取历史净值
            # API接口：http://api.fund.eastmoney.com/f10/lsjz
            import time as time_module
            timestamp = int(time_module.time() * 1000)
            
            url = "http://api.fund.eastmoney.com/f10/lsjz"
            params = {
                'callback': 'jQuery',
                'fundCode': fund_code,
                'pageIndex': 1,
                'pageSize': days,
                'startDate': '',
                'endDate': '',
                '_': timestamp
            }
            
            headers = {
                'Referer': f'http://fund.eastmoney.com/{fund_code}.html',
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = self.session.get(url, params=params, headers=headers, timeout=10)
            
            if response.status_code == 200:
                # 解析JSONP响应
                text = response.text
                # 移除JSONP包装
                if text.startswith('jQuery'):
                    # 提取JSON部分
                    json_match = re.search(r'jQuery[^(]*\(({.*})\)', text)
                    if json_match:
                        json_str = json_match.group(1)
                        try:
                            data = json.loads(json_str)
                            if data.get('Data') and data['Data'].get('LSJZList'):
                                records = data['Data']['LSJZList']
                                history_data = []
                                
                                for record in records:
                                    history_data.append({
                                        'date': record.get('FSRQ', ''),
                                        'net_value': record.get('DWJZ', '0'),
                                        'accumulated_value': record.get('LJJZ', '0'),
                                        'change_rate': record.get('JZZZL', '0')
                                    })
                                
                                df = pd.DataFrame(history_data)
                                
                                if not df.empty:
                                    df['date'] = pd.to_datetime(df['date'], errors='coerce')
                                    df['net_value'] = pd.to_numeric(df['net_value'], errors='coerce')
                                    df['accumulated_value'] = pd.to_numeric(df['accumulated_value'], errors='coerce')
                                    df['change_rate'] = pd.to_numeric(df['change_rate'], errors='coerce')
                                    df = df.dropna(subset=['date', 'net_value'])
                                    df = df.sort_values('date')
                                
                                return df
                        except json.JSONDecodeError as e:
                            print(f"解析JSON失败: {str(e)}")
                
                # 如果API失败，尝试备用方法
                return self._get_fund_history_alternative(fund_code, days)
            else:
                print(f"获取基金 {fund_code} 历史数据失败，状态码: {response.status_code}")
                return pd.DataFrame()
                
        except Exception as e:
            print(f"获取基金 {fund_code} 历史数据时出错: {str(e)}")
            return pd.DataFrame()
    
    def _get_fund_history_alternative(self, fund_code: str, days: int) -> pd.DataFrame:
        """备用方法：从F10DataApi获取历史数据"""
        try:
            url = f"{FUND_API_BASE_URL}/fund/f10/F10DataApi.aspx"
            params = {
                'type': 'lsjz',
                'code': fund_code,
                'page': 1,
                'per': days,
                'sdate': '',
                'endate': '',
                'rt': 0.1234567890123
            }
            
            response = self.session.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = self._parse_fund_history(response.text)
                if data:
                    df = pd.DataFrame(data)
                    if not df.empty:
                        df['date'] = pd.to_datetime(df['date'], errors='coerce')
                        df['net_value'] = pd.to_numeric(df['net_value'], errors='coerce')
                        df['accumulated_value'] = pd.to_numeric(df['accumulated_value'], errors='coerce')
                        df = df.dropna(subset=['date', 'net_value'])
                        df = df.sort_values('date')
                    return df
            return pd.DataFrame()
        except Exception:
            return pd.DataFrame()
    
    def crawl_funds(self, fund_codes: List[str]) -> pd.DataFrame:
        """
        批量抓取多个基金的数据
        
        Args:
            fund_codes: 基金代码列表
            
        Returns:
            包含所有基金数据的DataFrame
        """
        all_data = []
        
        for fund_code in fund_codes:
            print(f"正在抓取基金 {fund_code} 的数据...")
            
            # 获取基本信息
            fund_info = self.get_fund_info(fund_code)
            if fund_info:
                # 获取历史数据
                history_df = self.get_fund_history(fund_code, days=90)
                
                if not history_df.empty:
                    # 计算一些基础指标
                    latest_net_value = history_df['net_value'].iloc[-1]
                    previous_net_value = history_df['net_value'].iloc[0] if len(history_df) > 1 else latest_net_value
                    
                    fund_info['latest_net_value'] = latest_net_value
                    fund_info['previous_net_value'] = previous_net_value
                    fund_info['return_rate'] = ((latest_net_value - previous_net_value) / previous_net_value * 100) if previous_net_value > 0 else 0
                    
                    # 保存历史数据
                    history_file = os.path.join(DATA_DIR, f"{fund_code}_history.csv")
                    history_df.to_csv(history_file, index=False, encoding='utf-8-sig')
                    fund_info['history_file'] = history_file
                
                all_data.append(fund_info)
            
            # 避免请求过快
            time.sleep(0.5)
        
        # 保存今日数据
        if all_data:
            df = pd.DataFrame(all_data)
            today_file = os.path.join(DATA_DIR, f"funds_{datetime.now().strftime('%Y%m%d')}.csv")
            df.to_csv(today_file, index=False, encoding='utf-8-sig')
            print(f"数据已保存到: {today_file}")
        
        return pd.DataFrame(all_data)
    
    def _parse_fund_history(self, response_text: str) -> List[Dict]:
        """解析F10DataApi返回的历史净值数据"""
        data = []
        try:
            # F10DataApi返回的是HTML表格格式
            # 使用正则表达式或BeautifulSoup解析
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(response_text, 'html.parser')
            
            # 查找表格行
            rows = soup.find_all('tr')
            for row in rows[1:]:  # 跳过表头
                cells = row.find_all('td')
                if len(cells) >= 3:
                    date_str = cells[0].get_text().strip()
                    net_value_str = cells[1].get_text().strip()
                    accumulated_value_str = cells[2].get_text().strip()
                    
                    try:
                        data.append({
                            'date': date_str,
                            'net_value': float(net_value_str) if net_value_str else 0.0,
                            'accumulated_value': float(accumulated_value_str) if accumulated_value_str else 0.0
                        })
                    except ValueError:
                        continue
        except Exception as e:
            print(f"解析历史数据出错: {str(e)}")
        
        return data


