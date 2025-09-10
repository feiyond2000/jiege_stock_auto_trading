#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
用户界面测试脚本

用于测试富途自动化交易系统的用户界面功能，包括命令行界面和Web界面。
"""

import os
import sys
import json
import unittest
from unittest.mock import MagicMock, patch

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# 导入需要测试的模块
from ui.cli import FutuTraderCLI


class TestCommandLineInterface(unittest.TestCase):
    """测试命令行界面功能"""
    
    def setUp(self):
        # 创建模拟对象
        self.mock_connection = MagicMock()
        self.mock_connection.connected = False
        
        self.mock_monitor = MagicMock()
        self.mock_monitor.running = False
        self.mock_monitor.stocks = {}
        
        self.mock_strategy_manager = MagicMock()
        self.mock_strategy_manager.running = False
        self.mock_strategy_manager.strategies = {}
        
        self.mock_executor = MagicMock()
        self.mock_executor.running = False
        
        self.mock_order_manager = MagicMock()
        
        # 创建CLI对象
        self.cli = FutuTraderCLI(
            connection=self.mock_connection,
            monitor=self.mock_monitor,
            strategy_manager=self.mock_strategy_manager,
            executor=self.mock_executor,
            order_manager=self.mock_order_manager
        )
    
    def test_connect_disconnect(self):
        # 测试连接API
        self.mock_connection.connect.return_value = True
        result = self.cli.do_connect("")
        self.assertTrue(self.mock_connection.connect.called)
        
        # 测试断开连接
        self.mock_connection.connected = True
        result = self.cli.do_disconnect("")
        self.assertTrue(self.mock_connection.disconnect.called)
    
    def test_monitor_commands(self):
        # 测试启动监控
        result = self.cli.do_start_monitor("")
        self.assertTrue(self.mock_monitor.start.called)
        
        # 测试停止监控
        self.mock_monitor.running = True
        result = self.cli.do_stop_monitor("")
        self.assertTrue(self.mock_monitor.stop.called)
        
        # 测试添加股票
        result = self.cli.do_add_stock("HK.00700 腾讯控股")
        self.assertTrue(self.mock_monitor.add_stock.called)
        self.mock_monitor.add_stock.assert_called_with("HK.00700", "腾讯控股")
        
        # 测试移除股票
        result = self.cli.do_remove_stock("HK.00700")
        self.assertTrue(self.mock_monitor.remove_stock.called)
        self.mock_monitor.remove_stock.assert_called_with("HK.00700")
    
    def test_trading_commands(self):
        # 测试启动自动交易
        result = self.cli.do_start_trading("")
        self.assertTrue(self.mock_executor.start.called)
        
        # 测试停止自动交易
        self.mock_executor.running = True
        result = self.cli.do_stop_trading("")
        self.assertTrue(self.mock_executor.stop.called)
        
        # 测试手动下单
        result = self.cli.do_place_order("HK.00700 400 100 BUY NORMAL")
        self.assertTrue(self.mock_order_manager.place_order.called)
        
        # 测试取消订单
        result = self.cli.do_cancel_order("12345")
        self.assertTrue(self.mock_order_manager.cancel_order.called)
        self.mock_order_manager.cancel_order.assert_called_with("12345")


@patch('flask.Flask')
class TestWebInterface(unittest.TestCase):
    """测试Web界面功能"""
    
    def setUp(self):
        # 导入Web界面模块
        from ui.web import create_app, init_system
        
        # 创建模拟对象
        self.mock_connection = MagicMock()
        self.mock_monitor = MagicMock()
        self.mock_strategy_manager = MagicMock()
        self.mock_executor = MagicMock()
        self.mock_order_manager = MagicMock()
        
        # 保存原始函数
        self.original_init_system = init_system
        
        # 替换初始化函数
        def mock_init_system():
            return (
                self.mock_connection,
                self.mock_monitor,
                self.mock_strategy_manager,
                self.mock_executor,
                self.mock_order_manager
            )
        
        # 应用补丁
        self.patcher = patch('ui.web.init_system', mock_init_system)
        self.patcher.start()
        
        # 创建Flask应用
        self.app = create_app()
        self.client = self.app.test_client()
    
    def tearDown(self):
        # 移除补丁
        self.patcher.stop()
    
    def test_index_page(self, mock_flask):
        # 测试首页
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
    
    def test_api_status(self, mock_flask):
        # 模拟连接状态
        self.mock_connection.connected = True
        self.mock_monitor.running = True
        self.mock_executor.running = False
        
        # 测试状态API
        response = self.client.get('/api/status')
        self.assertEqual(response.status_code, 200)
        
        # 解析JSON响应
        data = json.loads(response.data)
        self.assertTrue(data['api_connected'])
        self.assertTrue(data['monitor_running'])
        self.assertFalse(data['trading_running'])
    
    def test_api_connect(self, mock_flask):
        # 模拟连接成功
        self.mock_connection.connect.return_value = True
        
        # 测试连接API
        response = self.client.post('/api/connect')
        self.assertEqual(response.status_code, 200)
        
        # 解析JSON响应
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        self.assertTrue(self.mock_connection.connect.called)
    
    def test_api_add_stock(self, mock_flask):
        # 模拟添加股票成功
        self.mock_monitor.add_stock.return_value = True
        
        # 测试添加股票API
        response = self.client.post('/api/stocks/add', json={
            'code': 'HK.00700',
            'name': '腾讯控股'
        })
        self.assertEqual(response.status_code, 200)
        
        # 解析JSON响应
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        self.mock_monitor.add_stock.assert_called_with('HK.00700', '腾讯控股')


if __name__ == "__main__":
    unittest.main()