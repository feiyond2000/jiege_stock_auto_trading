#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
交易执行模块

负责执行交易策略生成的交易信号，并管理交易执行的过程。
"""

import logging
import threading
import time
from datetime import datetime, timedelta
import futu as ft


class TradeExecutor:
    """交易执行器"""
    
    def __init__(self, connection, order_manager, strategy_manager, config, notification, logger=None):
        """初始化交易执行器
        
        Args:
            connection: FutuConnection实例
            order_manager: OrderManager实例
            strategy_manager: StrategyManager实例
            config: 交易配置
            notification: NotificationManager实例
            logger: 日志记录器
        """
        self.connection = connection
        self.order_manager = order_manager
        self.strategy_manager = strategy_manager
        self.config = config
        self.notification = notification
        self.logger = logger or logging.getLogger("futu_trader")
        
        self.running = False
        self.thread = None
        self.check_interval = self.config.get("check_interval", 60)  # 检查间隔，默认60秒
        
        # 交易时间设置
        self.trading_time = self.config.get("trading_time", {})
        self.trading_days = self.trading_time.get("days", [1, 2, 3, 4, 5])  # 默认周一到周五
        
        # 交易环境设置
        self.trade_env = ft.TrdEnv.SIMULATE  # 默认使用模拟环境
        if "trade_env" in self.config:
            if self.config["trade_env"].upper() == "REAL":
                self.trade_env = ft.TrdEnv.REAL
    
    def start(self):
        """启动交易执行器"""
        if self.running:
            self.logger.warning("交易执行器已经在运行")
            return False
        
        self.running = True
        self.thread = threading.Thread(target=self._run_loop)
        self.thread.daemon = True
        self.thread.start()
        
        self.logger.info("交易执行器已启动")
        self.notification.send_notification(
            title="交易执行器已启动",
            message="自动交易系统已开始运行",
            level="INFO"
        )
        
        return True
    
    def stop(self):
        """停止交易执行器"""
        if not self.running:
            self.logger.warning("交易执行器已经停止")
            return False
        
        self.running = False
        if self.thread:
            self.thread.join(timeout=5.0)
            self.thread = None
        
        self.logger.info("交易执行器已停止")
        self.notification.send_notification(
            title="交易执行器已停止",
            message="自动交易系统已停止运行",
            level="INFO"
        )
        
        return True
    
    def _run_loop(self):
        """交易执行循环"""
        while self.running:
            try:
                # 检查是否在交易时间内
                if self._is_trading_time():
                    # 运行所有策略
                    self.strategy_manager.run_all_strategies()
                    
                    # 检查订单状态
                    self._check_orders()
                else:
                    self.logger.debug("当前不在交易时间内")
            except Exception as e:
                self.logger.error(f"交易执行循环出错: {e}")
            
            # 等待下一次检查
            time.sleep(self.check_interval)
    
    def _is_trading_time(self):
        """检查当前是否在交易时间内
        
        Returns:
            bool: 是否在交易时间内
        """
        now = datetime.now()
        
        # 检查是否是交易日
        if now.weekday() not in self.trading_days:
            return False
        
        # 获取市场交易时间设置
        hk_market = self.trading_time.get("HK", {})
        us_market = self.trading_time.get("US", {})
        cn_market = self.trading_time.get("CN", {})
        
        # 检查是否在任一市场的交易时间内
        in_trading_time = False
        
        # 检查港股市场
        if hk_market:
            am_start = hk_market.get("am_start", "09:30")
            am_end = hk_market.get("am_end", "12:00")
            pm_start = hk_market.get("pm_start", "13:00")
            pm_end = hk_market.get("pm_end", "16:00")
            
            current_time = now.strftime("%H:%M")
            if (am_start <= current_time <= am_end) or (pm_start <= current_time <= pm_end):
                in_trading_time = True
        
        # 检查美股市场
        if not in_trading_time and us_market:
            start = us_market.get("start", "21:30")
            end = us_market.get("end", "04:00")
            
            current_time = now.strftime("%H:%M")
            if start <= current_time or current_time <= end:
                in_trading_time = True
        
        # 检查A股市场
        if not in_trading_time and cn_market:
            am_start = cn_market.get("am_start", "09:30")
            am_end = cn_market.get("am_end", "11:30")
            pm_start = cn_market.get("pm_start", "13:00")
            pm_end = cn_market.get("pm_end", "15:00")
            
            current_time = now.strftime("%H:%M")
            if (am_start <= current_time <= am_end) or (pm_start <= current_time <= pm_end):
                in_trading_time = True
        
        return in_trading_time
    
    def _check_orders(self):
        """检查订单状态"""
        # 获取所有订单
        orders = self.order_manager.orders
        
        for order in orders:
            # 只检查已提交但未完成的订单
            if order["status"] in ["SUBMITTED", "FILLED_PART"]:
                # 获取订单状态
                order_info = self.order_manager.get_order_status(
                    order_id=order["id"],
                    trade_env=order["trade_env"]
                )
                
                if order_info:
                    # 检查是否需要取消长时间未成交的订单
                    self._check_order_timeout(order_info)
    
    def _check_order_timeout(self, order_info):
        """检查订单是否超时
        
        Args:
            order_info: 订单信息
        """
        # 获取订单超时设置
        order_timeout = self.config.get("order_timeout", 1800)  # 默认30分钟
        
        # 计算订单提交时间与当前时间的差值
        create_time = order_info["create_time"]
        now = datetime.now()
        time_diff = (now - create_time).total_seconds()
        
        # 如果订单已经超时且未完全成交，则取消订单
        if time_diff > order_timeout and order_info["status"] in ["SUBMITTED", "FILLED_PART"]:
            self.logger.info(f"订单 {order_info['id']} 已超时 {time_diff} 秒，准备取消")
            
            # 取消订单
            result = self.order_manager.cancel_order(
                order_id=order_info["id"],
                trade_env=order_info["trade_env"]
            )
            
            if result:
                self.logger.info(f"已取消超时订单 {order_info['id']}")
                
                # 发送通知
                self.notification.send_notification(
                    title="已取消超时订单",
                    message=f"股票 {order_info['stock_code']} {order_info['direction']} 订单已超时取消",
                    level="WARNING"
                )
    
    def execute_manual_order(self, stock_code, direction, quantity, price=None, market=ft.Market.HK):
        """执行手动订单
        
        Args:
            stock_code: 股票代码
            direction: 交易方向 (BUY, SELL)
            quantity: 数量
            price: 价格，如果为None则为市价单
            market: 交易市场
            
        Returns:
            dict: 订单信息
        """
        # 检查是否在交易时间内
        if not self._is_trading_time():
            self.logger.warning("当前不在交易时间内，无法下单")
            
            # 发送通知
            self.notification.send_notification(
                title="下单失败",
                message=f"当前不在交易时间内，无法下单",
                level="WARNING"
            )
            
            return None
        
        # 执行订单
        order_info = self.order_manager.place_order(
            stock_code=stock_code,
            direction=direction,
            quantity=quantity,
            price=price,
            trade_env=self.trade_env,
            market=market,
            strategy_name="manual"
        )
        
        return order_info
    
    def get_market_status(self, market=ft.Market.HK):
        """获取市场状态
        
        Args:
            market: 市场类型
            
        Returns:
            dict: 市场状态
        """
        quote_ctx = self.connection.get_quote_ctx()
        if not quote_ctx:
            self.logger.error("获取行情上下文失败")
            return None
        
        try:
            # 获取市场状态
            ret, data = quote_ctx.get_global_state()
            if ret != ft.RET_OK:
                self.logger.error(f"获取市场状态失败: {data}")
                return None
            
            # 处理返回的数据格式
            market_status = {}
            market_str = str(market)
            
            # 检查数据类型并处理
            if hasattr(data, 'iterrows'):
                # DataFrame格式
                for _, row in data.iterrows():
                    if str(row.get('market', '')) == market_str:
                        market_status = {
                            "market": str(row.get('market', '')),
                            "market_state": str(row.get('market_state', 'UNKNOWN')),
                            "time_zone": str(row.get('time_zone', '')),
                            "time": str(row.get('time', ''))
                        }
                        break
            elif isinstance(data, dict):
                # 字典格式
                if str(data.get('market', '')) == market_str:
                    market_status = {
                        "market": str(data.get('market', '')),
                        "market_state": str(data.get('market_state', 'UNKNOWN')),
                        "time_zone": str(data.get('time_zone', '')),
                        "time": str(data.get('time', ''))
                    }
                else:
                    # 检查嵌套结构
                    for key, value in data.items():
                        if isinstance(value, dict) and str(value.get('market', '')) == market_str:
                            market_status = {
                                "market": str(value.get('market', '')),
                                "market_state": str(value.get('market_state', 'UNKNOWN')),
                                "time_zone": str(value.get('time_zone', '')),
                                "time": str(value.get('time', ''))
                            }
                            break
            elif isinstance(data, list):
                # 列表格式
                for item in data:
                    if isinstance(item, dict) and str(item.get('market', '')) == market_str:
                        market_status = {
                            "market": str(item.get('market', '')),
                            "market_state": str(item.get('market_state', 'UNKNOWN')),
                            "time_zone": str(item.get('time_zone', '')),
                            "time": str(item.get('time', ''))
                        }
                        break
            
            return market_status if market_status else {"market": market_str, "market_state": "UNKNOWN"}
        except Exception as e:
            self.logger.error(f"获取市场状态时出错: {e}")
            return None