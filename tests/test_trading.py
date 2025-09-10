#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
交易功能测试脚本

用于测试富途自动化交易系统的交易功能，包括订单管理、交易策略和交易执行器。
"""

import os
import sys
import json
import unittest
from unittest.mock import MagicMock, patch

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# 导入需要测试的模块
from trading.order import OrderManager
from trading.strategy import StrategyManager, PriceBreakoutStrategy
from trading.executor import TradeExecutor


class TestOrderManager(unittest.TestCase):
    """测试订单管理功能"""
    
    def setUp(self):
        # 创建模拟对象
        self.mock_connection = MagicMock()
        self.mock_connection.trade_ctx = MagicMock()
        self.mock_connection.connected = True
        
        # 模拟账户配置
        self.account_config = {
            "trade_env": "SIMULATE",
            "trade_market": "HK",
            "acc_id": 0
        }
        
        # 模拟风险控制配置
        self.risk_config = {
            "max_position_value": 100000,
            "max_single_order_value": 10000,
            "daily_loss_limit_percent": 2.0
        }
        
        # 创建订单管理器
        self.order_manager = OrderManager(
            connection=self.mock_connection,
            account_config=self.account_config,
            risk_config=self.risk_config
        )
    
    def test_place_order(self):
        # 模拟下单成功
        self.mock_connection.trade_ctx.place_order.return_value = (0, {'order_id': '12345'})
        
        # 测试买入订单
        result, order_id = self.order_manager.place_order(
            code="HK.00700",
            price=400.0,
            quantity=100,
            order_type="NORMAL",
            direction="BUY"
        )
        
        self.assertTrue(result)
        self.assertEqual(order_id, '12345')
        self.mock_connection.trade_ctx.place_order.assert_called_once()
    
    def test_cancel_order(self):
        # 模拟取消订单成功
        self.mock_connection.trade_ctx.modify_order.return_value = (0, {'success': True})
        
        # 测试取消订单
        result = self.order_manager.cancel_order(order_id='12345')
        
        self.assertTrue(result)
        self.mock_connection.trade_ctx.modify_order.assert_called_once()
    
    def test_risk_control(self):
        # 模拟获取持仓信息
        self.mock_connection.trade_ctx.position_list_query.return_value = (
            0, {'position_list': [{'code': 'HK.00700', 'qty': 100, 'market_val': 40000}]}
        )
        
        # 测试风险控制 - 超过单笔订单限额
        result, _ = self.order_manager.place_order(
            code="HK.00700",
            price=400.0,
            quantity=1000,  # 价值400,000，超过单笔限额10,000
            order_type="NORMAL",
            direction="BUY"
        )
        
        self.assertFalse(result)  # 应该被风险控制拦截


class TestStrategy(unittest.TestCase):
    """测试交易策略功能"""
    
    def setUp(self):
        # 创建模拟对象
        self.mock_connection = MagicMock()
        self.mock_connection.quote_ctx = MagicMock()
        self.mock_connection.connected = True
        
        # 创建价格突破策略
        self.strategy = PriceBreakoutStrategy(
            stock_code="HK.00700",
            buy_price=400.0,
            sell_price=380.0,
            quantity=100
        )
    
    def test_price_breakout_strategy(self):
        # 测试买入信号
        stock_data = {"code": "HK.00700", "price": 405.0}
        signal = self.strategy.analyze(stock_data)
        
        self.assertEqual(signal["action"], "BUY")
        self.assertEqual(signal["code"], "HK.00700")
        self.assertEqual(signal["quantity"], 100)
        
        # 测试卖出信号
        stock_data = {"code": "HK.00700", "price": 375.0}
        signal = self.strategy.analyze(stock_data)
        
        self.assertEqual(signal["action"], "SELL")
        self.assertEqual(signal["code"], "HK.00700")
        self.assertEqual(signal["quantity"], 100)
        
        # 测试无信号
        stock_data = {"code": "HK.00700", "price": 390.0}
        signal = self.strategy.analyze(stock_data)
        
        self.assertEqual(signal["action"], "NONE")


class TestTradeExecutor(unittest.TestCase):
    """测试交易执行器功能"""
    
    def setUp(self):
        # 创建模拟对象
        self.mock_connection = MagicMock()
        self.mock_connection.connected = True
        
        self.mock_order_manager = MagicMock()
        self.mock_order_manager.place_order.return_value = (True, '12345')
        
        self.mock_strategy_manager = MagicMock()
        
        # 创建交易执行器
        self.executor = TradeExecutor(
            connection=self.mock_connection,
            order_manager=self.mock_order_manager,
            strategy_manager=self.mock_strategy_manager
        )
    
    @patch('trading.executor.TradeExecutor._is_trading_time')
    def test_execute_order(self, mock_trading_time):
        # 模拟交易时间
        mock_trading_time.return_value = True
        
        # 测试执行订单
        order = {
            "code": "HK.00700",
            "price": 400.0,
            "quantity": 100,
            "direction": "BUY",
            "order_type": "NORMAL"
        }
        
        result, order_id = self.executor.execute_order(order)
        
        self.assertTrue(result)
        self.assertEqual(order_id, '12345')
        self.mock_order_manager.place_order.assert_called_once()
    
    @patch('trading.executor.TradeExecutor._is_trading_time')
    def test_execute_strategy_signals(self, mock_trading_time):
        # 模拟交易时间
        mock_trading_time.return_value = True
        
        # 模拟策略信号
        signals = [
            {
                "action": "BUY",
                "code": "HK.00700",
                "price": 400.0,
                "quantity": 100,
                "order_type": "NORMAL"
            }
        ]
        self.mock_strategy_manager.get_signals.return_value = signals
        
        # 测试执行策略信号
        self.executor.execute_strategy_signals()
        
        self.mock_order_manager.place_order.assert_called_once()


if __name__ == "__main__":
    unittest.main()