#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
命令行界面模块

提供命令行交互界面，方便用户操作和管理自动化交易系统。
"""

import argparse
import cmd
import json
import logging
import os
import sys
import time
from datetime import datetime

import futu as ft

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from futu_api.connection import FutuConnection
from futu_api.auth import FutuAuth
from market_monitor.stock_monitor import StockMonitor
from market_monitor.alert import AlertManager
from trading.order import OrderManager
from trading.strategy import StrategyManager
from trading.executor import TradeExecutor
from utils.notification import NotificationManager
from utils.logger import setup_logger


class FutuTraderCLI(cmd.Cmd):
    """富途自动化交易系统命令行界面"""
    
    intro = "欢迎使用富途自动化交易系统命令行界面。输入 help 或 ? 查看帮助。"
    prompt = "富途交易> "
    
    def __init__(self, config_path="config.json"):
        """初始化命令行界面
        
        Args:
            config_path: 配置文件路径
        """
        super().__init__()
        self.config_path = config_path
        self.config = {}
        self.logger = None
        self.notification = None
        self.connection = None
        self.auth = None
        self.stock_monitor = None
        self.alert_manager = None
        self.order_manager = None
        self.strategy_manager = None
        self.trade_executor = None
        
        # 初始化系统
        self._init_system()
    
    def _init_system(self):
        """初始化系统"""
        try:
            # 加载配置文件
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
            
            # 设置日志记录器
            log_config = self.config.get("log", {})
            log_level = log_config.get("level", "INFO")
            log_file = log_config.get("file", "futu_trader.log")
            self.logger = setup_logger("futu_trader", log_level, log_file)
            
            # 初始化通知管理器
            notification_config = self.config.get("notification", {})
            self.notification = NotificationManager(notification_config, self.logger)
            
            # 初始化API连接
            api_config = self.config.get("api", {})
            self.connection = FutuConnection(api_config, self.notification, self.logger)
            
            # 初始化认证
            self.auth = FutuAuth(self.connection, api_config, self.logger)
            
            # 初始化订单管理器
            trading_config = self.config.get("trading", {})
            self.order_manager = OrderManager(self.connection, trading_config, self.notification, self.logger)
            
            # 初始化策略管理器
            self.strategy_manager = StrategyManager(self.connection, self.order_manager, trading_config, self.notification, self.logger)
            
            # 初始化交易执行器
            self.trade_executor = TradeExecutor(self.connection, self.order_manager, self.strategy_manager, trading_config, self.notification, self.logger)
            
            # 初始化提醒管理器
            alert_config = self.config.get("alert", {})
            self.alert_manager = AlertManager(alert_config, self.notification, self.logger)
            
            # 初始化股票监控器
            monitor_config = self.config.get("monitor", {})
            self.stock_monitor = StockMonitor(self.connection, monitor_config, self.alert_manager, self.notification, self.logger)
            
            self.logger.info("系统初始化完成")
            print("系统初始化完成")
        except Exception as e:
            print(f"系统初始化失败: {e}")
            if self.logger:
                self.logger.error(f"系统初始化失败: {e}")
            sys.exit(1)
    
    def do_connect(self, arg):
        """连接富途API
        
        用法: connect
        """
        try:
            result = self.connection.connect()
            if result:
                print("连接富途API成功")
            else:
                print("连接富途API失败")
        except Exception as e:
            print(f"连接富途API出错: {e}")
    
    def do_disconnect(self, arg):
        """断开富途API连接
        
        用法: disconnect
        """
        try:
            result = self.connection.disconnect()
            if result:
                print("断开富途API连接成功")
            else:
                print("断开富途API连接失败")
        except Exception as e:
            print(f"断开富途API连接出错: {e}")
    
    def do_status(self, arg):
        """查看系统状态
        
        用法: status
        """
        try:
            # 检查API连接状态
            connected = self.connection.is_connected()
            print(f"API连接状态: {'已连接' if connected else '未连接'}")
            
            if connected:
                # 检查行情权限
                quote_rights = self.auth.check_quote_rights()
                print("行情权限:")
                for market, rights in quote_rights.items():
                    print(f"  {market}: {', '.join(rights)}")
                
                # 检查交易权限
                trade_rights = self.auth.check_trade_rights()
                print("交易权限:")
                for market, enabled in trade_rights.items():
                    print(f"  {market}: {'已启用' if enabled else '未启用'}")
                
                # 获取账户信息
                account_info = self.order_manager.get_account_info()
                if account_info is not None and len(account_info) > 0:
                    print("账户信息:")
                    acc_id = str(account_info['acc_id'].iloc[0]) if 'acc_id' in account_info.columns else "N/A"
                    acc_type = str(account_info['acc_type'].iloc[0]) if 'acc_type' in account_info.columns else "N/A"
                    cash = float(account_info['cash'].iloc[0]) if 'cash' in account_info.columns else 0.0
                    total_assets = float(account_info['total_assets'].iloc[0]) if 'total_assets' in account_info.columns else 0.0
                    market_val = float(account_info['market_val'].iloc[0]) if 'market_val' in account_info.columns else 0.0
                    currency = str(account_info['currency'].iloc[0]) if 'currency' in account_info.columns else "N/A"
                    
                    print(f"  账户ID: {acc_id}")
                    print(f"  账户类型: {acc_type}")
                    print(f"  账户现金: {cash:.2f} {currency}")
                    print(f"  账户总资产: {total_assets:.2f} {currency}")
                    print(f"  账户市值: {market_val:.2f} {currency}")
                
                # 获取市场状态
                hk_status = self.trade_executor.get_market_status(ft.Market.HK)
                us_status = self.trade_executor.get_market_status(ft.Market.US)
                cn_status = self.trade_executor.get_market_status(ft.Market.SH)
                
                print("市场状态:")
                if hk_status:
                    print(f"  港股: {hk_status['market_state']}")
                if us_status:
                    print(f"  美股: {us_status['market_state']}")
                if cn_status:
                    print(f"  A股: {cn_status['market_state']}")
        except Exception as e:
            print(f"获取系统状态出错: {e}")
    
    def do_monitor_start(self, arg):
        """启动股票监控
        
        用法: monitor_start
        """
        try:
            result = self.stock_monitor.start()
            if result:
                print("股票监控已启动")
            else:
                print("股票监控启动失败")
        except Exception as e:
            print(f"启动股票监控出错: {e}")
    
    def do_monitor_stop(self, arg):
        """停止股票监控
        
        用法: monitor_stop
        """
        try:
            result = self.stock_monitor.stop()
            if result:
                print("股票监控已停止")
            else:
                print("股票监控停止失败")
        except Exception as e:
            print(f"停止股票监控出错: {e}")
    
    def do_monitor_add(self, arg):
        """添加监控股票
        
        用法: monitor_add 股票代码 市场
        例如: monitor_add 00700 HK
        """
        args = arg.split()
        if len(args) < 1:
            print("请提供股票代码")
            return
        
        stock_code = args[0]
        market = args[1] if len(args) > 1 else "HK"
        
        try:
            # 转换市场类型
            market_type = ft.Market.HK
            if market == "US":
                market_type = ft.Market.US
            elif market == "CN":
                market_type = ft.Market.SH
            
            result = self.stock_monitor.add_stock(stock_code, market_type)
            if result:
                print(f"已添加股票 {stock_code} 到监控列表")
            else:
                print(f"添加股票 {stock_code} 失败")
        except Exception as e:
            print(f"添加监控股票出错: {e}")
    
    def do_monitor_remove(self, arg):
        """移除监控股票
        
        用法: monitor_remove 股票代码
        例如: monitor_remove 00700
        """
        args = arg.split()
        if len(args) < 1:
            print("请提供股票代码")
            return
        
        stock_code = args[0]
        
        try:
            result = self.stock_monitor.remove_stock(stock_code)
            if result:
                print(f"已从监控列表移除股票 {stock_code}")
            else:
                print(f"移除股票 {stock_code} 失败")
        except Exception as e:
            print(f"移除监控股票出错: {e}")
    
    def do_monitor_list(self, arg):
        """列出监控股票
        
        用法: monitor_list
        """
        try:
            stocks = self.stock_monitor.get_stocks()
            if stocks:
                print("监控股票列表:")
                for stock in stocks:
                    print(f"  {stock['code']} ({stock['market']})")
            else:
                print("监控列表为空")
        except Exception as e:
            print(f"列出监控股票出错: {e}")
    
    def do_trade_start(self, arg):
        """启动自动交易
        
        用法: trade_start
        """
        try:
            result = self.trade_executor.start()
            if result:
                print("自动交易已启动")
            else:
                print("自动交易启动失败")
        except Exception as e:
            print(f"启动自动交易出错: {e}")
    
    def do_trade_stop(self, arg):
        """停止自动交易
        
        用法: trade_stop
        """
        try:
            result = self.trade_executor.stop()
            if result:
                print("自动交易已停止")
            else:
                print("自动交易停止失败")
        except Exception as e:
            print(f"停止自动交易出错: {e}")
    
    def do_order(self, arg):
        """手动下单
        
        用法: order 股票代码 方向 数量 [价格] [市场]
        例如: order 00700 BUY 100 400 HK
        注意: 如果不提供价格，则为市价单
        """
        args = arg.split()
        if len(args) < 3:
            print("请提供股票代码、交易方向和数量")
            return
        
        stock_code = args[0]
        direction = args[1].upper()
        quantity = int(args[2])
        price = float(args[3]) if len(args) > 3 else None
        market = args[4] if len(args) > 4 else "HK"
        
        if direction not in ["BUY", "SELL"]:
            print("交易方向必须是 BUY 或 SELL")
            return
        
        try:
            # 检查是否在交易时间内
            if not self.trade_executor._is_trading_time():
                print("当前不在交易时间内，无法下单")
                return

            # 转换市场类型
            market_type = ft.Market.HK
            if market == "US":
                market_type = ft.Market.US
            elif market == "CN":
                market_type = ft.Market.SH
            
            order_info = self.trade_executor.execute_manual_order(
                stock_code=stock_code,
                direction=direction,
                quantity=quantity,
                price=price,
                market=market_type
            )
            
            if order_info:
                print(f"订单提交成功: {order_info['id']}")
                print(f"  股票: {order_info['stock_code']}")
                print(f"  方向: {order_info['direction']}")
                print(f"  数量: {order_info['quantity']}")
                print(f"  价格: {order_info['price'] if order_info['price'] else '市价'}")
                print(f"  状态: {order_info['status']}")
            else:
                print("订单提交失败")
        except Exception as e:
            print(f"下单出错: {e}")
    
    def do_cancel(self, arg):
        """取消订单
        
        用法: cancel 订单ID
        例如: cancel 12345
        """
        args = arg.split()
        if len(args) < 1:
            print("请提供订单ID")
            return
        
        order_id = args[0]
        
        try:
            result = self.order_manager.cancel_order(order_id)
            if result:
                print(f"订单 {order_id} 已取消")
            else:
                print(f"取消订单 {order_id} 失败")
        except Exception as e:
            print(f"取消订单出错: {e}")
    
    def do_orders(self, arg):
        """查看订单列表
        
        用法: orders
        """
        try:
            orders = self.order_manager.orders
            if orders:
                print("订单列表:")
                for order in orders:
                    print(f"  ID: {order['id']}")
                    print(f"    股票: {order['stock_code']}")
                    print(f"    方向: {order['direction']}")
                    print(f"    数量: {order['quantity']}")
                    print(f"    价格: {order['price'] if order['price'] else '市价'}")
                    print(f"    状态: {order['status']}")
                    print(f"    创建时间: {order['create_time']}")
                    print(f"    更新时间: {order['update_time']}")
                    print(f"    策略: {order['strategy_name']}")
                    print("")
            else:
                print("订单列表为空")
        except Exception as e:
            print(f"查看订单列表出错: {e}")
    
    def do_position(self, arg):
        """查看持仓
        
        用法: position [股票代码]
        例如: position 00700
        """
        args = arg.split()
        stock_code = args[0] if len(args) > 0 else None
        
        try:
            position_data = self.order_manager.get_position(stock_code)
            if position_data is not None and len(position_data) > 0:
                print("持仓列表:")
                for index, row in position_data.iterrows():
                    print(f"  股票: {row['code']}")
                    print(f"    数量: {row['qty']}")
                    print(f"    可卖数量: {row['can_sell_qty']}")
                    print(f"    成本价: {row['cost_price']:.2f}")
                    print(f"    当前价: {row['price']:.2f}")
                    print(f"    市值: {row['market_val']:.2f}")
                    print(f"    盈亏: {row['pl']:.2f} ({row['pl_ratio']:.2f}%)")
                    print("")
            else:
                print("持仓列表为空")
        except Exception as e:
            print(f"查看持仓出错: {e}")
    
    def do_account(self, arg):
        """查看账户信息
        
        用法: account
        """
        try:
            account_info = self.order_manager.get_account_info()
            if account_info is not None:
                print("账户信息:")
                print(f"  账户ID: {account_info['acc_id'][0]}")
                print(f"  账户类型: {account_info['acc_type'][0]}")
                print(f"  账户现金: {account_info['cash'][0]:.2f} {account_info['currency'][0]}")
                print(f"  账户总资产: {account_info['total_assets'][0]:.2f} {account_info['currency'][0]}")
                print(f"  账户市值: {account_info['market_val'][0]:.2f} {account_info['currency'][0]}")
                print(f"  账户负债: {account_info['debt'][0]:.2f} {account_info['currency'][0]}")
                print(f"  账户可提现金额: {account_info['cash_available_withdrawal'][0]:.2f} {account_info['currency'][0]}")
            else:
                print("获取账户信息失败")
        except Exception as e:
            print(f"查看账户信息出错: {e}")
    
    def do_strategy_list(self, arg):
        """列出交易策略
        
        用法: strategy_list
        """
        try:
            strategies = self.strategy_manager.strategies
            if strategies:
                print("交易策略列表:")
                for name, strategy in strategies.items():
                    print(f"  名称: {name}")
                    print(f"    类型: {strategy.__class__.__name__}")
                    print(f"    状态: {'启用' if strategy.enabled else '禁用'}")
                    print(f"    监控股票数: {len(strategy.stocks)}")
                    print("")
            else:
                print("交易策略列表为空")
        except Exception as e:
            print(f"列出交易策略出错: {e}")
    
    def do_strategy_enable(self, arg):
        """启用交易策略
        
        用法: strategy_enable 策略名称
        例如: strategy_enable 均线交叉策略
        """
        args = arg.split()
        if len(args) < 1:
            print("请提供策略名称")
            return
        
        strategy_name = arg  # 使用完整的参数作为策略名称
        
        try:
            result = self.strategy_manager.enable_strategy(strategy_name)
            if result:
                print(f"策略 {strategy_name} 已启用")
            else:
                print(f"启用策略 {strategy_name} 失败")
        except Exception as e:
            print(f"启用交易策略出错: {e}")
    
    def do_strategy_disable(self, arg):
        """禁用交易策略
        
        用法: strategy_disable 策略名称
        例如: strategy_disable 均线交叉策略
        """
        args = arg.split()
        if len(args) < 1:
            print("请提供策略名称")
            return
        
        strategy_name = arg  # 使用完整的参数作为策略名称
        
        try:
            result = self.strategy_manager.disable_strategy(strategy_name)
            if result:
                print(f"策略 {strategy_name} 已禁用")
            else:
                print(f"禁用策略 {strategy_name} 失败")
        except Exception as e:
            print(f"禁用交易策略出错: {e}")
    
    def do_quote(self, arg):
        """获取股票行情
        
        用法: quote 股票代码 [市场]
        例如: quote 00700 HK
        """
        args = arg.split()
        if len(args) < 1:
            print("请提供股票代码")
            return
        
        stock_code = args[0]
        market = args[1] if len(args) > 1 else "HK"
        
        try:
            # 转换市场类型
            market_type = ft.Market.HK
            if market == "US":
                market_type = ft.Market.US
            elif market == "CN":
                market_type = ft.Market.SH
            
            # 获取行情上下文
            quote_ctx = self.connection.get_quote_ctx()
            if not quote_ctx:
                print("获取行情上下文失败")
                return
            
            # 获取股票行情快照
            ret, data = quote_ctx.get_market_snapshot([stock_code])
            if ret != ft.RET_OK:
                print(f"获取股票行情失败: {data}")
                return
            
            # 显示行情信息
            if len(data) > 0:
                row = data.iloc[0]
                print(f"股票行情: {row['code']} {row['name']}")
                print(f"  最新价: {row['last_price']:.3f}")
                print(f"  开盘价: {row['open_price']:.3f}")
                print(f"  最高价: {row['high_price']:.3f}")
                print(f"  最低价: {row['low_price']:.3f}")
                print(f"  昨收价: {row['prev_close_price']:.3f}")
                print(f"  涨跌幅: {row['change_rate']:.2f}%")
                print(f"  成交量: {row['volume']}")
                print(f"  成交额: {row['turnover']:.2f}")
                print(f"  市盈率: {row['pe_ratio']:.2f}")
                print(f"  市值: {row['market_val']:.2f}")
            else:
                print(f"未找到股票 {stock_code} 的行情信息")
        except Exception as e:
            print(f"获取股票行情出错: {e}")
    
    def do_alert_list(self, arg):
        """列出提醒规则
        
        用法: alert_list
        """
        try:
            alerts = self.alert_manager.alerts
            if alerts:
                print("提醒规则列表:")
                for alert_id, alert in alerts.items():
                    print(f"  ID: {alert_id}")
                    print(f"    股票: {alert['stock_code']}")
                    print(f"    类型: {alert['type']}")
                    print(f"    条件: {alert['condition']}")
                    print(f"    值: {alert['value']}")
                    print(f"    状态: {'启用' if alert['enabled'] else '禁用'}")
                    print("")
            else:
                print("提醒规则列表为空")
        except Exception as e:
            print(f"列出提醒规则出错: {e}")
    
    def do_alert_add(self, arg):
        """添加提醒规则
        
        用法: alert_add 股票代码 类型 条件 值
        例如: alert_add 00700 price > 400
        支持的类型: price, percent, volume, ma_cross
        """
        args = arg.split()
        if len(args) < 4:
            print("请提供股票代码、类型、条件和值")
            return
        
        stock_code = args[0]
        alert_type = args[1].lower()
        condition = args[2]
        value = args[3]
        
        try:
            alert_id = self.alert_manager.add_alert(
                stock_code=stock_code,
                alert_type=alert_type,
                condition=condition,
                value=value
            )
            
            if alert_id:
                print(f"已添加提醒规则: {alert_id}")
            else:
                print("添加提醒规则失败")
        except Exception as e:
            print(f"添加提醒规则出错: {e}")
    
    def do_alert_remove(self, arg):
        """移除提醒规则
        
        用法: alert_remove 提醒ID
        例如: alert_remove 12345
        """
        args = arg.split()
        if len(args) < 1:
            print("请提供提醒ID")
            return
        
        alert_id = args[0]
        
        try:
            result = self.alert_manager.remove_alert(alert_id)
            if result:
                print(f"已移除提醒规则 {alert_id}")
            else:
                print(f"移除提醒规则 {alert_id} 失败")
        except Exception as e:
            print(f"移除提醒规则出错: {e}")
    
    def do_alert_enable(self, arg):
        """启用提醒规则
        
        用法: alert_enable 提醒ID
        例如: alert_enable 12345
        """
        args = arg.split()
        if len(args) < 1:
            print("请提供提醒ID")
            return
        
        alert_id = args[0]
        
        try:
            result = self.alert_manager.enable_alert(alert_id)
            if result:
                print(f"已启用提醒规则 {alert_id}")
            else:
                print(f"启用提醒规则 {alert_id} 失败")
        except Exception as e:
            print(f"启用提醒规则出错: {e}")
    
    def do_alert_disable(self, arg):
        """禁用提醒规则
        
        用法: alert_disable 提醒ID
        例如: alert_disable 12345
        """
        args = arg.split()
        if len(args) < 1:
            print("请提供提醒ID")
            return
        
        alert_id = args[0]
        
        try:
            result = self.alert_manager.disable_alert(alert_id)
            if result:
                print(f"已禁用提醒规则 {alert_id}")
            else:
                print(f"禁用提醒规则 {alert_id} 失败")
        except Exception as e:
            print(f"禁用提醒规则出错: {e}")
    
    def do_start(self, arg):
        """启动所有系统组件
        
        用法: start
        """
        try:
            # 连接API
            conn_result = self.connection.connect()
            if not conn_result:
                print("连接富途API失败，无法启动系统")
                return
            
            # 启动股票监控
            monitor_result = self.stock_monitor.start()
            if not monitor_result:
                print("启动股票监控失败")
            else:
                print("股票监控已启动")
            
            # 启动自动交易
            trade_result = self.trade_executor.start()
            if not trade_result:
                print("启动自动交易失败")
            else:
                print("自动交易已启动")
            
            print("系统已启动")
        except Exception as e:
            print(f"启动系统出错: {e}")
    
    def do_stop(self, arg):
        """停止所有系统组件
        
        用法: stop
        """
        try:
            # 停止自动交易
            trade_result = self.trade_executor.stop()
            if not trade_result:
                print("停止自动交易失败")
            else:
                print("自动交易已停止")
            
            # 停止股票监控
            monitor_result = self.stock_monitor.stop()
            if not monitor_result:
                print("停止股票监控失败")
            else:
                print("股票监控已停止")
            
            # 断开API连接
            conn_result = self.connection.disconnect()
            if not conn_result:
                print("断开富途API连接失败")
            else:
                print("已断开富途API连接")
            
            print("系统已停止")
        except Exception as e:
            print(f"停止系统出错: {e}")
    
    def do_exit(self, arg):
        """退出程序
        
        用法: exit
        """
        print("正在退出程序...")
        
        # 停止所有系统组件
        try:
            self.trade_executor.stop()
            self.stock_monitor.stop()
            self.connection.disconnect()
        except:
            pass
        
        return True
    
    def do_quit(self, arg):
        """退出程序
        
        用法: quit
        """
        return self.do_exit(arg)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="富途自动化交易系统命令行界面")
    parser.add_argument("-c", "--config", default="config.json", help="配置文件路径")
    args = parser.parse_args()
    
    cli = FutuTraderCLI(args.config)
    cli.cmdloop()


if __name__ == "__main__":
    main()