#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
交易策略模块

提供各种交易策略的实现，包括基于价格、均线、成交量等的策略。
"""

import logging
import time
from abc import ABC, abstractmethod
import numpy as np
import pandas as pd
import futu as ft


class BaseStrategy(ABC):
    """交易策略基类"""
    
    def __init__(self, name, connection, order_manager, config, notification, logger=None):
        """初始化策略
        
        Args:
            name: 策略名称
            connection: FutuConnection实例
            order_manager: OrderManager实例
            config: 策略配置
            notification: NotificationManager实例
            logger: 日志记录器
        """
        self.name = name
        self.connection = connection
        self.order_manager = order_manager
        self.config = config
        self.notification = notification
        self.logger = logger or logging.getLogger("futu_trader")
        
        self.enabled = True
        self.stocks = []  # 策略关注的股票列表
        self.trade_env = ft.TrdEnv.SIMULATE  # 默认使用模拟环境
        
        # 从配置中加载交易环境设置
        if "trade_env" in self.config:
            if self.config["trade_env"].upper() == "REAL":
                self.trade_env = ft.TrdEnv.REAL
        
        # 初始化策略数据
        self._init_strategy_data()
    
    def _init_strategy_data(self):
        """初始化策略数据，子类可以重写此方法"""
        pass
    
    def add_stock(self, stock_code, market=ft.Market.HK):
        """添加股票到策略监控列表
        
        Args:
            stock_code: 股票代码
            market: 市场类型
        """
        stock_info = {
            "code": stock_code,
            "market": market,
            "data": {}
        }
        
        self.stocks.append(stock_info)
        self.logger.info(f"策略 {self.name} 添加股票 {stock_code}")
    
    def remove_stock(self, stock_code):
        """从策略监控列表中移除股票
        
        Args:
            stock_code: 股票代码
        """
        for i, stock in enumerate(self.stocks):
            if stock["code"] == stock_code:
                self.stocks.pop(i)
                self.logger.info(f"策略 {self.name} 移除股票 {stock_code}")
                return True
        
        return False
    
    def enable(self):
        """启用策略"""
        self.enabled = True
        self.logger.info(f"策略 {self.name} 已启用")
    
    def disable(self):
        """禁用策略"""
        self.enabled = False
        self.logger.info(f"策略 {self.name} 已禁用")
    
    def update_data(self, stock_code, data):
        """更新股票数据
        
        Args:
            stock_code: 股票代码
            data: 股票数据
        """
        for stock in self.stocks:
            if stock["code"] == stock_code:
                stock["data"] = data
                return True
        
        return False
    
    @abstractmethod
    def analyze(self, stock_code):
        """分析股票数据，生成交易信号
        
        Args:
            stock_code: 股票代码
            
        Returns:
            dict: 交易信号
        """
        pass
    
    def execute_signal(self, signal):
        """执行交易信号
        
        Args:
            signal: 交易信号
            
        Returns:
            dict: 订单信息
        """
        if not self.enabled:
            self.logger.info(f"策略 {self.name} 已禁用，不执行交易信号")
            return None
        
        if not signal or "action" not in signal:
            return None
        
        stock_code = signal.get("stock_code")
        action = signal.get("action")
        price = signal.get("price")
        quantity = signal.get("quantity")
        market = signal.get("market", ft.Market.HK)
        
        if not stock_code or not action or not quantity:
            self.logger.error(f"交易信号缺少必要参数: {signal}")
            return None
        
        # 执行交易
        if action == "BUY":
            return self.order_manager.place_order(
                stock_code=stock_code,
                direction="BUY",
                quantity=quantity,
                price=price,
                trade_env=self.trade_env,
                market=market,
                strategy_name=self.name
            )
        elif action == "SELL":
            return self.order_manager.place_order(
                stock_code=stock_code,
                direction="SELL",
                quantity=quantity,
                price=price,
                trade_env=self.trade_env,
                market=market,
                strategy_name=self.name
            )
        else:
            self.logger.warning(f"未知的交易动作: {action}")
            return None
    
    def run(self):
        """运行策略"""
        if not self.enabled:
            self.logger.info(f"策略 {self.name} 已禁用，不运行")
            return
        
        for stock in self.stocks:
            stock_code = stock["code"]
            
            try:
                # 分析股票数据
                signal = self.analyze(stock_code)
                
                if signal:
                    # 执行交易信号
                    order_info = self.execute_signal(signal)
                    
                    if order_info:
                        self.logger.info(f"策略 {self.name} 执行交易信号: {signal}, 订单ID: {order_info['id']}")
                        
                        # 发送通知
                        self.notification.send_notification(
                            title=f"策略 {self.name} 交易信号",
                            message=f"股票 {stock_code} {signal['action']} {signal['quantity']}股 @ {signal.get('price', '市价')}",
                            level="INFO"
                        )
            except Exception as e:
                self.logger.error(f"策略 {self.name} 运行出错: {e}")


class PriceBreakoutStrategy(BaseStrategy):
    """价格突破策略"""
    
    def _init_strategy_data(self):
        """初始化策略数据"""
        self.breakout_period = self.config.get("breakout_period", 20)  # 突破周期
        self.volume_ratio = self.config.get("volume_ratio", 1.5)  # 成交量放大比例
        self.position_size = self.config.get("position_size", 0.1)  # 仓位比例
    
    def analyze(self, stock_code):
        """分析股票数据，生成交易信号
        
        Args:
            stock_code: 股票代码
            
        Returns:
            dict: 交易信号
        """
        # 获取股票数据
        stock_data = None
        for stock in self.stocks:
            if stock["code"] == stock_code:
                stock_data = stock["data"]
                break
        
        if not stock_data or "kline" not in stock_data:
            # 获取K线数据
            quote_ctx = self.connection.get_quote_ctx()
            if not quote_ctx:
                self.logger.error("获取行情上下文失败")
                return None
            
            end_time = time.strftime("%Y-%m-%d", time.localtime())
            ret, data = quote_ctx.request_history_kline(
                code=stock_code,
                start=None,
                end=end_time,
                ktype=ft.KLType.K_DAY,
                autype=ft.AuType.QFQ,
                max_count=self.breakout_period + 10
            )
            
            if ret != ft.RET_OK:
                self.logger.error(f"获取K线数据失败: {data}")
                return None
            
            # 更新股票数据
            for stock in self.stocks:
                if stock["code"] == stock_code:
                    stock["data"]["kline"] = data
                    break
        else:
            data = stock_data["kline"]
        
        # 计算指标
        close_prices = data['close'].values
        volumes = data['volume'].values
        
        # 计算N日高点和低点
        high_n = np.max(close_prices[-(self.breakout_period+1):-1])
        low_n = np.min(close_prices[-(self.breakout_period+1):-1])
        
        # 当前价格和成交量
        current_price = close_prices[-1]
        current_volume = volumes[-1]
        
        # 计算平均成交量
        avg_volume = np.mean(volumes[-(self.breakout_period+1):-1])
        
        # 生成交易信号
        signal = None
        
        # 向上突破
        if current_price > high_n and current_volume > avg_volume * self.volume_ratio:
            # 获取账户信息
            account_info = self.order_manager.get_account_info(trade_env=self.trade_env)
            if not account_info:
                return None
            
            # 计算可用资金
            cash = account_info['cash'][0]
            
            # 计算买入数量
            buy_value = cash * self.position_size
            quantity = int(buy_value / current_price / 100) * 100  # 取整百
            
            if quantity > 0:
                signal = {
                    "stock_code": stock_code,
                    "action": "BUY",
                    "price": current_price,
                    "quantity": quantity,
                    "reason": f"价格突破{self.breakout_period}日高点 {high_n}，成交量放大{current_volume/avg_volume:.2f}倍"
                }
        
        # 向下突破
        elif current_price < low_n and current_volume > avg_volume * self.volume_ratio:
            # 获取持仓
            position_data = self.order_manager.get_position(stock_code=stock_code, trade_env=self.trade_env)
            if position_data is not None and len(position_data) > 0:
                # 获取持仓数量
                position_qty = position_data['qty'][0]
                
                if position_qty > 0:
                    signal = {
                        "stock_code": stock_code,
                        "action": "SELL",
                        "price": current_price,
                        "quantity": position_qty,
                        "reason": f"价格跌破{self.breakout_period}日低点 {low_n}，成交量放大{current_volume/avg_volume:.2f}倍"
                    }
        
        return signal


class MovingAverageCrossStrategy(BaseStrategy):
    """均线交叉策略"""
    
    def _init_strategy_data(self):
        """初始化策略数据"""
        self.short_period = self.config.get("short_period", 5)  # 短期均线周期
        self.long_period = self.config.get("long_period", 20)  # 长期均线周期
        self.position_size = self.config.get("position_size", 0.1)  # 仓位比例
    
    def analyze(self, stock_code):
        """分析股票数据，生成交易信号
        
        Args:
            stock_code: 股票代码
            
        Returns:
            dict: 交易信号
        """
        # 获取股票数据
        stock_data = None
        for stock in self.stocks:
            if stock["code"] == stock_code:
                stock_data = stock["data"]
                break
        
        if not stock_data or "kline" not in stock_data:
            # 获取K线数据
            quote_ctx = self.connection.get_quote_ctx()
            if not quote_ctx:
                self.logger.error("获取行情上下文失败")
                return None
            
            end_time = time.strftime("%Y-%m-%d", time.localtime())
            ret, data = quote_ctx.request_history_kline(
                code=stock_code,
                start=None,
                end=end_time,
                ktype=ft.KLType.K_DAY,
                autype=ft.AuType.QFQ,
                max_count=self.long_period + 10
            )
            
            if ret != ft.RET_OK:
                self.logger.error(f"获取K线数据失败: {data}")
                return None
            
            # 更新股票数据
            for stock in self.stocks:
                if stock["code"] == stock_code:
                    stock["data"]["kline"] = data
                    break
        else:
            data = stock_data["kline"]
        
        # 计算指标
        df = pd.DataFrame(data)
        df['short_ma'] = df['close'].rolling(window=self.short_period).mean()
        df['long_ma'] = df['close'].rolling(window=self.long_period).mean()
        
        # 检查是否有足够的数据
        if len(df) < self.long_period + 2:
            return None
        
        # 当前和前一个交易日的均线值
        current_short_ma = df['short_ma'].iloc[-1]
        current_long_ma = df['long_ma'].iloc[-1]
        prev_short_ma = df['short_ma'].iloc[-2]
        prev_long_ma = df['long_ma'].iloc[-2]
        
        # 当前价格
        current_price = df['close'].iloc[-1]
        
        # 生成交易信号
        signal = None
        
        # 金叉：短期均线从下方穿过长期均线
        if prev_short_ma < prev_long_ma and current_short_ma > current_long_ma:
            # 获取账户信息
            account_info = self.order_manager.get_account_info(trade_env=self.trade_env)
            if not account_info:
                return None
            
            # 计算可用资金
            cash = account_info['cash'][0]
            
            # 计算买入数量
            buy_value = cash * self.position_size
            quantity = int(buy_value / current_price / 100) * 100  # 取整百
            
            if quantity > 0:
                signal = {
                    "stock_code": stock_code,
                    "action": "BUY",
                    "price": current_price,
                    "quantity": quantity,
                    "reason": f"{self.short_period}日均线上穿{self.long_period}日均线"
                }
        
        # 死叉：短期均线从上方穿过长期均线
        elif prev_short_ma > prev_long_ma and current_short_ma < current_long_ma:
            # 获取持仓
            position_data = self.order_manager.get_position(stock_code=stock_code, trade_env=self.trade_env)
            if position_data is not None and len(position_data) > 0:
                # 获取持仓数量
                position_qty = position_data['qty'][0]
                
                if position_qty > 0:
                    signal = {
                        "stock_code": stock_code,
                        "action": "SELL",
                        "price": current_price,
                        "quantity": position_qty,
                        "reason": f"{self.short_period}日均线下穿{self.long_period}日均线"
                    }
        
        return signal


class RSIStrategy(BaseStrategy):
    """RSI超买超卖策略"""
    
    def _init_strategy_data(self):
        """初始化策略数据"""
        self.rsi_period = self.config.get("rsi_period", 14)  # RSI周期
        self.overbought_threshold = self.config.get("overbought_threshold", 70)  # 超买阈值
        self.oversold_threshold = self.config.get("oversold_threshold", 30)  # 超卖阈值
        self.position_size = self.config.get("position_size", 0.1)  # 仓位比例
    
    def _calculate_rsi(self, prices, period=14):
        """计算RSI指标
        
        Args:
            prices: 价格序列
            period: RSI周期
            
        Returns:
            numpy.array: RSI值
        """
        deltas = np.diff(prices)
        seed = deltas[:period+1]
        up = seed[seed >= 0].sum()/period
        down = -seed[seed < 0].sum()/period
        rs = up/down if down != 0 else 0
        rsi = np.zeros_like(prices)
        rsi[:period] = 100. - 100./(1. + rs)
        
        for i in range(period, len(prices)):
            delta = deltas[i-1]
            if delta > 0:
                upval = delta
                downval = 0.
            else:
                upval = 0.
                downval = -delta
            
            up = (up * (period - 1) + upval) / period
            down = (down * (period - 1) + downval) / period
            rs = up/down if down != 0 else 0
            rsi[i] = 100. - 100./(1. + rs)
        
        return rsi
    
    def analyze(self, stock_code):
        """分析股票数据，生成交易信号
        
        Args:
            stock_code: 股票代码
            
        Returns:
            dict: 交易信号
        """
        # 获取股票数据
        stock_data = None
        for stock in self.stocks:
            if stock["code"] == stock_code:
                stock_data = stock["data"]
                break
        
        if not stock_data or "kline" not in stock_data:
            # 获取K线数据
            quote_ctx = self.connection.get_quote_ctx()
            if not quote_ctx:
                self.logger.error("获取行情上下文失败")
                return None
            
            end_time = time.strftime("%Y-%m-%d", time.localtime())
            ret, data = quote_ctx.request_history_kline(
                code=stock_code,
                start=None,
                end=end_time,
                ktype=ft.KLType.K_DAY,
                autype=ft.AuType.QFQ,
                max_count=self.rsi_period + 10
            )
            
            if ret != ft.RET_OK:
                self.logger.error(f"获取K线数据失败: {data}")
                return None
            
            # 更新股票数据
            for stock in self.stocks:
                if stock["code"] == stock_code:
                    stock["data"]["kline"] = data
                    break
        else:
            data = stock_data["kline"]
        
        # 计算指标
        close_prices = data['close'].values
        rsi = self._calculate_rsi(close_prices, self.rsi_period)
        
        # 当前价格和RSI值
        current_price = close_prices[-1]
        current_rsi = rsi[-1]
        prev_rsi = rsi[-2]
        
        # 生成交易信号
        signal = None
        
        # RSI从超卖区域回升
        if prev_rsi < self.oversold_threshold and current_rsi > self.oversold_threshold:
            # 获取账户信息
            account_info = self.order_manager.get_account_info(trade_env=self.trade_env)
            if not account_info:
                return None
            
            # 计算可用资金
            cash = account_info['cash'][0]
            
            # 计算买入数量
            buy_value = cash * self.position_size
            quantity = int(buy_value / current_price / 100) * 100  # 取整百
            
            if quantity > 0:
                signal = {
                    "stock_code": stock_code,
                    "action": "BUY",
                    "price": current_price,
                    "quantity": quantity,
                    "reason": f"RSI从超卖区域回升，当前RSI: {current_rsi:.2f}"
                }
        
        # RSI从超买区域回落
        elif prev_rsi > self.overbought_threshold and current_rsi < self.overbought_threshold:
            # 获取持仓
            position_data = self.order_manager.get_position(stock_code=stock_code, trade_env=self.trade_env)
            if position_data is not None and len(position_data) > 0:
                # 获取持仓数量
                position_qty = position_data['qty'][0]
                
                if position_qty > 0:
                    signal = {
                        "stock_code": stock_code,
                        "action": "SELL",
                        "price": current_price,
                        "quantity": position_qty,
                        "reason": f"RSI从超买区域回落，当前RSI: {current_rsi:.2f}"
                    }
        
        return signal


class StrategyManager:
    """策略管理器"""
    
    def __init__(self, connection, order_manager, config, notification, logger=None):
        """初始化策略管理器
        
        Args:
            connection: FutuConnection实例
            order_manager: OrderManager实例
            config: 策略配置
            notification: NotificationManager实例
            logger: 日志记录器
        """
        self.connection = connection
        self.order_manager = order_manager
        self.config = config
        self.notification = notification
        self.logger = logger or logging.getLogger("futu_trader")
        
        self.strategies = {}  # 策略字典
        
        # 初始化策略
        self._init_strategies()
    
    def _init_strategies(self):
        """初始化策略"""
        strategy_configs = self.config.get("strategies", [])
        
        for strategy_config in strategy_configs:
            strategy_type = strategy_config.get("type")
            strategy_name = strategy_config.get("name")
            
            if not strategy_type or not strategy_name:
                self.logger.warning(f"策略配置缺少必要参数: {strategy_config}")
                continue
            
            try:
                # 创建策略实例
                if strategy_type == "price_breakout":
                    strategy = PriceBreakoutStrategy(
                        name=strategy_name,
                        connection=self.connection,
                        order_manager=self.order_manager,
                        config=strategy_config,
                        notification=self.notification,
                        logger=self.logger
                    )
                elif strategy_type == "moving_average_cross":
                    strategy = MovingAverageCrossStrategy(
                        name=strategy_name,
                        connection=self.connection,
                        order_manager=self.order_manager,
                        config=strategy_config,
                        notification=self.notification,
                        logger=self.logger
                    )
                elif strategy_type == "rsi":
                    strategy = RSIStrategy(
                        name=strategy_name,
                        connection=self.connection,
                        order_manager=self.order_manager,
                        config=strategy_config,
                        notification=self.notification,
                        logger=self.logger
                    )
                else:
                    self.logger.warning(f"未知的策略类型: {strategy_type}")
                    continue
                
                # 添加股票到策略
                stocks = strategy_config.get("stocks", [])
                for stock in stocks:
                    stock_code = stock.get("code")
                    market = stock.get("market", "HK")
                    
                    if stock_code:
                        # 转换市场类型
                        market_type = ft.Market.HK
                        if market == "US":
                            market_type = ft.Market.US
                        elif market == "CN":
                            market_type = ft.Market.SH
                        
                        strategy.add_stock(stock_code, market_type)
                
                # 添加策略到管理器
                self.strategies[strategy_name] = strategy
                self.logger.info(f"策略 {strategy_name} 初始化成功")
            except Exception as e:
                self.logger.error(f"初始化策略 {strategy_name} 出错: {e}")
    
    def get_strategy(self, name):
        """获取策略
        
        Args:
            name: 策略名称
            
        Returns:
            BaseStrategy: 策略实例
        """
        return self.strategies.get(name)
    
    def add_strategy(self, strategy):
        """添加策略
        
        Args:
            strategy: 策略实例
        """
        if strategy.name in self.strategies:
            self.logger.warning(f"策略 {strategy.name} 已存在")
            return False
        
        self.strategies[strategy.name] = strategy
        self.logger.info(f"策略 {strategy.name} 已添加")
        return True
    
    def remove_strategy(self, name):
        """移除策略
        
        Args:
            name: 策略名称
            
        Returns:
            bool: 是否成功移除
        """
        if name in self.strategies:
            del self.strategies[name]
            self.logger.info(f"策略 {name} 已移除")
            return True
        
        return False
    
    def enable_strategy(self, name):
        """启用策略
        
        Args:
            name: 策略名称
            
        Returns:
            bool: 是否成功启用
        """
        strategy = self.strategies.get(name)
        if strategy:
            strategy.enable()
            return True
        
        return False
    
    def disable_strategy(self, name):
        """禁用策略
        
        Args:
            name: 策略名称
            
        Returns:
            bool: 是否成功禁用
        """
        strategy = self.strategies.get(name)
        if strategy:
            strategy.disable()
            return True
        
        return False
    
    def run_all_strategies(self):
        """运行所有策略"""
        for name, strategy in self.strategies.items():
            try:
                strategy.run()
            except Exception as e:
                self.logger.error(f"运行策略 {name} 出错: {e}")
    
    def update_stock_data(self, stock_code, data):
        """更新股票数据
        
        Args:
            stock_code: 股票代码
            data: 股票数据
        """
        for strategy in self.strategies.values():
            strategy.update_data(stock_code, data)