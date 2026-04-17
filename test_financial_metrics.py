#!/usr/bin/env python
"""
快速测试财务指标工具
验证新增功能是否正常工作
"""

import os
from dotenv import load_dotenv

load_dotenv()

from main import calculate_financial_metrics, get_stock_price
from utils import print_header, print_separator

def test_stock_price():
    """测试股价查询"""
    print_header("测试 1: 股价查询工具")
    print("查询: NVDA 的股价\n")
    
    result = get_stock_price("NVDA")
    print(result)
    print_separator()

def test_financial_metrics():
    """测试财务指标"""
    print_header("测试 2: 财务指标计算工具")
    print("计算: NVDA 的财务指标\n")
    
    result = calculate_financial_metrics("NVDA")
    print(result)
    print_separator()

def test_multiple_stocks():
    """测试多只股票"""
    print_header("测试 3: 多只股票比较")
    
    tickers = ["NVDA", "AMD", "TSLA"]
    
    for ticker in tickers:
        print(f"\n📊 {ticker} 股价:")
        print(get_stock_price(ticker))

if __name__ == "__main__":
    try:
        print("\n" + "="*50)
        print("新功能测试 - 财务指标工具")
        print("="*50 + "\n")
        
        test_stock_price()
        test_financial_metrics()
        test_multiple_stocks()
        
        print("\n" + "="*50)
        print("✅ 所有测试完成！")
        print("="*50)
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
