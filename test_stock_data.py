#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试股票数据获取功能
"""

import sys
import os
import json

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from market_monitor.stock_monitor import StockMonitor
from core.futu_connection import FutuConnection
from utils.notification import NotificationManager
import logging

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_stock_data():
    """测试股票数据获取"""
    try:
        # 加载配置
        with open('config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        # 初始化组件
        notification = NotificationManager(config.get('notification', {}))
        connection = FutuConnection(config.get('api', {}))
        
        # 连接Futu API
        if not connection.connect():
            logger.error("无法连接到Futu API")
            return False
        
        # 创建股票监控器
        monitor = StockMonitor(connection, config.get('monitor', {}), notification)
        
        # 获取股票列表
        stocks = monitor.get_stocks()
        print(f"监控的股票列表: {len(stocks)} 只股票")
        
        # 获取每只股票的数据
        for stock in stocks:
            code = stock['code']
            name = stock.get('name', code)
            
            print(f"\n正在获取 {code} ({name}) 的数据...")
            
            # 获取股票行情
            quote = monitor.get_stock_quote(code)
            if quote:
                print(f"  当前价格: {quote.get('price')}")
                print(f"  涨跌幅: {quote.get('change_rate')}%")
                print(f"  成交量: {quote.get('volume')}")
            else:
                print("  无法获取股票行情")
        
        # 关闭连接
        connection.disconnect()
        return True
        
    except Exception as e:
        logger.error(f"测试股票数据时出错: {e}")
        return False

if __name__ == "__main__":
    print("开始测试股票数据获取功能...")
    test_stock_data()