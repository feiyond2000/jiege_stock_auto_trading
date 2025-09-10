#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
基本功能测试脚本

用于测试富途自动化交易系统的基本功能，包括API连接、行情获取、提醒功能等。
"""

import os
import sys
import json
import unittest
import time
from unittest.mock import MagicMock, patch

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# 导入需要测试的模块
from futu_api.connection import FutuConnection
from market_monitor.stock_monitor import StockMonitor
from market_monitor.alert import AlertManager
from utils.notification import NotificationManager


class TestFutuConnection(unittest.TestCase):
    """测试富途API连接"""
    
    @patch('futu.OpenQuoteContext')
    def test_connection(self, mock_quote_ctx):
        # 模拟API连接成功
        mock_instance = mock_quote_ctx.return_value
        mock_instance.get_global_state.return_value = (0, {'quote_ctx_connected': [1], 'trade_ctx_connected': [1]})
        
        # 创建连接对象
        conn = FutuConnection(host="127.0.0.1", port=11111)
        
        # 测试连接
        result = conn.connect()
        self.assertTrue(result)
        self.assertTrue(conn.connected)
        
        # 测试断开连接
        conn.disconnect()
        self.assertFalse(conn.connected)


class TestStockMonitor(unittest.TestCase):
    """测试股票监控功能"""
    
    def setUp(self):
        # 创建模拟对象
        self.mock_connection = MagicMock()
        self.mock_connection.quote_ctx = MagicMock()
        self.mock_connection.connected = True
        
        self.mock_notification = MagicMock()
        
        # 测试配置
        self.config = {
            "stocks": [
                {
                    "code": "HK.00700",
                    "name": "腾讯控股",
                    "alerts": [
                        {
                            "type": "price_above",
                            "value": 400.0,
                            "message": "腾讯控股价格超过400港元"
                        }
                    ]
                }
            ],
            "refresh_interval": 1,
            "notification_methods": ["console"]
        }
        
        # 创建监控对象
        self.monitor = StockMonitor(
            connection=self.mock_connection,
            config=self.config,
            notification=self.mock_notification
        )
    
    def test_add_stock(self):
        # 测试添加股票
        result = self.monitor.add_stock("US.AAPL", "苹果公司")
        self.assertTrue(result)
        self.assertIn("US.AAPL", self.monitor.stocks)
    
    def test_remove_stock(self):
        # 测试移除股票
        self.monitor.add_stock("US.AAPL", "苹果公司")
        result = self.monitor.remove_stock("US.AAPL")
        self.assertTrue(result)
        self.assertNotIn("US.AAPL", self.monitor.stocks)
    
    @patch('market_monitor.stock_monitor.StockMonitor._update_stock_data')
    def test_start_stop(self, mock_update):
        # 测试启动监控
        self.monitor.start()
        self.assertTrue(self.monitor.running)
        
        # 等待更新执行
        time.sleep(2)
        
        # 测试停止监控
        self.monitor.stop()
        self.assertFalse(self.monitor.running)
        
        # 验证更新函数被调用
        mock_update.assert_called()


class TestAlertManager(unittest.TestCase):
    """测试提醒功能"""
    
    def setUp(self):
        self.mock_notification = MagicMock()
        self.alert_manager = AlertManager(self.mock_notification)
    
    def test_price_alert(self):
        # 测试价格提醒
        stock_data = {"code": "HK.00700", "name": "腾讯控股", "price": 450.0}
        alert_config = {"type": "price_above", "value": 400.0, "message": "价格超过阈值"}
        
        result = self.alert_manager.check_alert(stock_data, alert_config)
        self.assertTrue(result)
        self.mock_notification.send_notification.assert_called_once()
    
    def test_change_percent_alert(self):
        # 测试涨跌幅提醒
        stock_data = {"code": "HK.00700", "name": "腾讯控股", "price": 450.0, "change_rate": 6.5}
        alert_config = {"type": "change_percent", "value": 5.0, "message": "涨跌幅超过阈值"}
        
        result = self.alert_manager.check_alert(stock_data, alert_config)
        self.assertTrue(result)
        self.mock_notification.send_notification.assert_called_once()


if __name__ == "__main__":
    unittest.main()