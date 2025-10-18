#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Web界面模块

提供Web界面，方便用户通过浏览器操作和管理自动化交易系统。
"""

import json
import logging
import os
import sys
import threading
import time
from datetime import datetime

import futu as ft
from flask import Flask, render_template, request, jsonify, redirect, url_for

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


app = Flask(__name__, template_folder='../templates', static_folder='../static')

# 全局变量
config = {}
logger = None
notification = None
connection = None
auth = None
stock_monitor = None
alert_manager = None
order_manager = None
strategy_manager = None
trade_executor = None


def init_system(config_path="config.json"):
    """初始化系统
    
    Args:
        config_path: 配置文件路径
        
    Returns:
        bool: 是否成功初始化
    """
    global config, logger, notification, connection, auth, stock_monitor, alert_manager, order_manager, strategy_manager, trade_executor
    
    try:
        # 加载配置文件
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        # 设置日志记录器
        log_config = config.get("log", {})
        if not log_config:
            log_config = {"level": "INFO", "file": "futu_trader.log"}
        logger = setup_logger(log_config)
        
        # 初始化通知管理器
        notification_config = config.get("notification", {})
        notification = NotificationManager(notification_config, logger)

        # 初始化API连接
        api_config = config.get("api", {})
        host = api_config.get("host", "127.0.0.1")
        port = api_config.get("port", 11111)
        timeout = api_config.get("timeout", 15)
        retry_count = api_config.get("retry_count", 3)
        connection = FutuConnection(host, port, timeout, retry_count, logger)
        
        # 初始化认证
        auth = FutuAuth(connection, logger)
        
        # 初始化订单管理器
        trading_config = config.get("trading", {})
        order_manager = OrderManager(connection, trading_config, notification, logger)
        
        # 初始化策略管理器
        strategy_manager = StrategyManager(connection, order_manager, trading_config, notification, logger)
        
        # 初始化交易执行器
        trade_executor = TradeExecutor(connection=connection, order_manager=order_manager, strategy_manager=strategy_manager, config=trading_config, notification_manager=notification, logger_obj=logger)
        
        # 初始化提醒管理器
        alert_manager = AlertManager(notification, logger)
        
        # 初始化股票监控器
        monitor_config = config.get("monitor", {})
        stock_monitor = StockMonitor(connection, monitor_config, notification, logger)
        
        logger.info("系统初始化完成")
        return True
    except Exception as e:
        if logger:
            logger.error("系统初始化失败: {}".format(e))
        else:
            print("系统初始化失败: {}".format(e))
        return False


@app.route('/')
def index():
    """首页"""
    return render_template('index.html')


@app.route('/api/status')
def api_status():
    """获取系统状态"""
    try:
        # 检查API连接状态
        connected = connection.is_connected()
        status = {
            "api_connected": connected,
            "monitor_running": stock_monitor.running if stock_monitor else False,
            "trade_running": trade_executor.running if trade_executor else False
        }
        
        if connected:
            # 获取账户信息
            account_info = order_manager.get_account_info()
            if account_info is not None and len(account_info) > 0:
                status["account"] = {
                    "acc_id": str(account_info['acc_id'].iloc[0]) if 'acc_id' in account_info.columns else "N/A",
                    "acc_type": str(account_info['acc_type'].iloc[0]) if 'acc_type' in account_info.columns else "N/A",
                    "cash": float(account_info['cash'].iloc[0]) if 'cash' in account_info.columns else 0.0,
                    "total_assets": float(account_info['total_assets'].iloc[0]) if 'total_assets' in account_info.columns else 0.0,
                    "market_val": float(account_info['market_val'].iloc[0]) if 'market_val' in account_info.columns else 0.0,
                    "currency": str(account_info['currency'].iloc[0]) if 'currency' in account_info.columns else "N/A"
                }
            
            # 获取市场状态
            hk_status = trade_executor.get_market_status(ft.Market.HK)
            us_status = trade_executor.get_market_status(ft.Market.US)
            cn_status = trade_executor.get_market_status(ft.Market.SH)
            
            status["market"] = {}
            if hk_status:
                status["market"]["HK"] = hk_status['market_state']
            if us_status:
                status["market"]["US"] = us_status['market_state']
            if cn_status:
                status["market"]["CN"] = cn_status['market_state']
        
        return jsonify({"success": True, "data": status})
    except Exception as e:
        logger.error(f"获取系统状态出错: {e}")
        return jsonify({"success": False, "message": str(e)})


@app.route('/api/connect', methods=['POST'])
def api_connect():
    """连接富途API"""
    try:
        result = connection.connect()
        if result:
            return jsonify({"success": True, "message": "连接富途API成功"})
        else:
            return jsonify({"success": False, "message": "连接富途API失败"})
    except Exception as e:
        logger.error(f"连接富途API出错: {e}")
        return jsonify({"success": False, "message": str(e)})


@app.route('/api/disconnect', methods=['POST'])
def api_disconnect():
    """断开富途API连接"""
    try:
        result = connection.disconnect()
        if result:
            return jsonify({"success": True, "message": "断开富途API连接成功"})
        else:
            return jsonify({"success": False, "message": "断开富途API连接失败"})
    except Exception as e:
        logger.error(f"断开富途API连接出错: {e}")
        return jsonify({"success": False, "message": str(e)})


@app.route('/api/monitor/start', methods=['POST'])
def api_monitor_start():
    """启动股票监控"""
    try:
        result = stock_monitor.start()
        if result:
            return jsonify({"success": True, "message": "股票监控已启动"})
        else:
            return jsonify({"success": False, "message": "股票监控启动失败"})
    except Exception as e:
        logger.error(f"启动股票监控出错: {e}")
        return jsonify({"success": False, "message": str(e)})


@app.route('/api/monitor/stop', methods=['POST'])
def api_monitor_stop():
    """停止股票监控"""
    try:
        result = stock_monitor.stop()
        if result:
            return jsonify({"success": True, "message": "股票监控已停止"})
        else:
            return jsonify({"success": False, "message": "股票监控停止失败"})
    except Exception as e:
        logger.error(f"停止股票监控出错: {e}")
        return jsonify({"success": False, "message": str(e)})


@app.route('/api/monitor/stocks')
def api_monitor_stocks():
    """获取监控股票列表"""
    try:
        # 强制更新股票数据
        stock_monitor._update_stock_data()
        
        stocks = stock_monitor.get_stocks()
        
        # 获取实时股票数据
        enriched_stocks = []
        for stock in stocks:
            stock_data = stock_monitor.get_stock_data(stock['code'])
            enriched_stock = {
                'code': stock['code'],
                'name': stock.get('name', stock['code']),
                'current_price': None,
                'price_change': None,
                'volume': None,
                'change_percent': None,
                'open_price': None,
                'high_price': None,
                'low_price': None,
                'turnover': None
            }
            
            if stock_data:
                enriched_stock.update({
                    'current_price': stock_data.get('last_price'),
                    'price_change': stock_data.get('change_percent'),
                    'volume': stock_data.get('volume'),
                    'change_percent': stock_data.get('change_percent'),
                    'open_price': stock_data.get('open_price'),
                    'high_price': stock_data.get('high_price'),
                    'low_price': stock_data.get('low_price'),
                    'turnover': stock_data.get('turnover')
                })
            
            enriched_stocks.append(enriched_stock)
        
        return jsonify({"success": True, "data": enriched_stocks})
    except Exception as e:
        logger.error(f"获取监控股票列表出错: {e}")
        return jsonify({"success": False, "message": str(e)})


@app.route('/api/monitor/add', methods=['POST'])
def api_monitor_add():
    """添加监控股票"""
    try:
        data = request.json
        stock_code = data.get("stock_code")
        market = data.get("market", "HK")
        
        if not stock_code:
            return jsonify({"success": False, "message": "请提供股票代码"})
        
        # 转换市场类型
        market_type = ft.Market.HK
        if market == "US":
            market_type = ft.Market.US
        elif market == "CN":
            market_type = ft.Market.SH
        
        result = stock_monitor.add_stock(stock_code, market_type)
        if result:
            return jsonify({"success": True, "message": f"已添加股票 {stock_code} 到监控列表"})
        else:
            return jsonify({"success": False, "message": f"添加股票 {stock_code} 失败"})
    except Exception as e:
        logger.error(f"添加监控股票出错: {e}")
        return jsonify({"success": False, "message": str(e)})


@app.route('/api/monitor/remove', methods=['POST'])
def api_monitor_remove():
    """移除监控股票"""
    try:
        data = request.json
        stock_code = data.get("stock_code")
        
        if not stock_code:
            return jsonify({"success": False, "message": "请提供股票代码"})
        
        result = stock_monitor.remove_stock(stock_code)
        if result:
            return jsonify({"success": True, "message": f"已从监控列表移除股票 {stock_code}"})
        else:
            return jsonify({"success": False, "message": f"移除股票 {stock_code} 失败"})
    except Exception as e:
        logger.error(f"移除监控股票出错: {e}")
        return jsonify({"success": False, "message": str(e)})


@app.route('/api/trade/start', methods=['POST'])
def api_trade_start():
    """启动自动交易"""
    try:
        result = trade_executor.start()
        if result:
            return jsonify({"success": True, "message": "自动交易已启动"})
        else:
            return jsonify({"success": False, "message": "自动交易启动失败"})
    except Exception as e:
        logger.error(f"启动自动交易出错: {e}")
        return jsonify({"success": False, "message": str(e)})


@app.route('/api/trade/stop', methods=['POST'])
def api_trade_stop():
    """停止自动交易"""
    try:
        result = trade_executor.stop()
        if result:
            return jsonify({"success": True, "message": "自动交易已停止"})
        else:
            return jsonify({"success": False, "message": "自动交易停止失败"})
    except Exception as e:
        logger.error(f"停止自动交易出错: {e}")
        return jsonify({"success": False, "message": str(e)})


@app.route('/api/orders')
def api_orders():
    """获取订单列表"""
    try:
        orders = order_manager.orders
        # 转换日期时间对象为字符串
        for order in orders:
            order["create_time"] = order["create_time"].strftime("%Y-%m-%d %H:%M:%S")
            order["update_time"] = order["update_time"].strftime("%Y-%m-%d %H:%M:%S")
        
        return jsonify({"success": True, "data": orders})
    except Exception as e:
        logger.error(f"获取订单列表出错: {e}")
        return jsonify({"success": False, "message": str(e)})


@app.route('/api/order', methods=['POST'])
def api_order():
    """手动下单"""
    try:
        data = request.json
        stock_code = data.get("stock_code")
        direction = data.get("direction")
        quantity = data.get("quantity")
        price = data.get("price")
        market = data.get("market", "HK")
        
        if not stock_code or not direction or not quantity:
            return jsonify({"success": False, "message": "请提供股票代码、交易方向和数量"})
        
        # 转换数据类型
        quantity = int(quantity)
        price = float(price) if price else None
        
        # 检查交易方向
        if direction not in ["BUY", "SELL"]:
            return jsonify({"success": False, "message": "交易方向必须是 BUY 或 SELL"})
        
        # 转换市场类型
        market_type = ft.Market.HK
        if market == "US":
            market_type = ft.Market.US
        elif market == "CN":
            market_type = ft.Market.SH
        
        # 检查是否在交易时间内
        if not trade_executor._is_trading_time():
            return jsonify({"success": False, "message": "当前不在交易时间内，无法下单"})

        order_info = trade_executor.execute_manual_order(
            stock_code=stock_code,
            direction=direction,
            quantity=quantity,
            price=price,
            market=market_type
        )
        
        if order_info:
            # 转换日期时间对象为字符串
            order_info["create_time"] = order_info["create_time"].strftime("%Y-%m-%d %H:%M:%S")
            order_info["update_time"] = order_info["update_time"].strftime("%Y-%m-%d %H:%M:%S")
            
            return jsonify({"success": True, "message": "订单提交成功", "data": order_info})
        else:
            return jsonify({"success": False, "message": "订单提交失败"})
    except Exception as e:
        logger.error(f"下单出错: {e}")
        return jsonify({"success": False, "message": str(e)})


@app.route('/api/order/cancel', methods=['POST'])
def api_order_cancel():
    """取消订单"""
    try:
        data = request.json
        order_id = data.get("order_id")
        
        if not order_id:
            return jsonify({"success": False, "message": "请提供订单ID"})
        
        result = order_manager.cancel_order(order_id)
        if result:
            return jsonify({"success": True, "message": f"订单 {order_id} 已取消"})
        else:
            return jsonify({"success": False, "message": f"取消订单 {order_id} 失败"})
    except Exception as e:
        logger.error(f"取消订单出错: {e}")
        return jsonify({"success": False, "message": str(e)})


@app.route('/api/position')
def api_position():
    """获取持仓信息"""
    try:
        stock_code = request.args.get("stock_code")
        position_data = order_manager.get_position(stock_code)
        
        if position_data is not None and len(position_data) > 0:
            # 转换为列表
            positions = []
            for index, row in position_data.iterrows():
                position = {
                    "code": row['code'],
                    "qty": int(row['qty']),
                    "can_sell_qty": int(row['can_sell_qty']),
                    "cost_price": float(row['cost_price']),
                    "price": float(float(row['nominal_price']) if 'nominal_price' in row else float(row.get('price', 0))),
                    "market_val": float(row['market_val']),
                    "pl": float(float(row.get('pl', 0.0))),
                    "pl_ratio": float(float(row.get('pl_ratio', 0.0)))
                }
                positions.append(position)
            
            return jsonify({"success": True, "data": positions})
        else:
            return jsonify({"success": True, "data": []})
    except Exception as e:
        logger.error(f"获取持仓信息出错: {e}")
        return jsonify({"success": False, "message": str(e)})


@app.route('/api/account')
def api_account():
    """获取账户信息"""
    try:
        account_info = order_manager.get_account_info()
        if account_info is not None:
            account = {
                "acc_id": account_info['acc_id'][0],
                "acc_type": account_info['acc_type'][0],
                "cash": float(account_info['cash'][0]),
                "total_assets": float(account_info['total_assets'][0]),
                "market_val": float(account_info['market_val'][0]),
                "currency": account_info['currency'][0],
                "debt": float(account_info['debt'][0]),
                "cash_available_withdrawal": float(account_info['cash_available_withdrawal'][0])
            }
            return jsonify({"success": True, "data": account})
        else:
            return jsonify({"success": False, "message": "获取账户信息失败"})
    except Exception as e:
        logger.error(f"获取账户信息出错: {e}")
        return jsonify({"success": False, "message": str(e)})


@app.route('/api/strategies')
def api_strategies():
    """获取交易策略列表"""
    try:
        strategies = strategy_manager.strategies
        strategy_list = []
        
        for name, strategy in strategies.items():
            strategy_info = {
                "name": name,
                "type": strategy.__class__.__name__,
                "enabled": strategy.enabled,
                "stocks": [stock["code"] for stock in strategy.stocks]
            }
            strategy_list.append(strategy_info)
        
        return jsonify({"success": True, "data": strategy_list})
    except Exception as e:
        logger.error(f"获取交易策略列表出错: {e}")
        return jsonify({"success": False, "message": str(e)})


@app.route('/api/strategy/enable', methods=['POST'])
def api_strategy_enable():
    """启用交易策略"""
    try:
        data = request.json
        strategy_name = data.get("strategy_name")
        
        if not strategy_name:
            return jsonify({"success": False, "message": "请提供策略名称"})
        
        result = strategy_manager.enable_strategy(strategy_name)
        if result:
            return jsonify({"success": True, "message": f"策略 {strategy_name} 已启用"})
        else:
            return jsonify({"success": False, "message": f"启用策略 {strategy_name} 失败"})
    except Exception as e:
        logger.error(f"启用交易策略出错: {e}")
        return jsonify({"success": False, "message": str(e)})


@app.route('/api/strategy/disable', methods=['POST'])
def api_strategy_disable():
    """禁用交易策略"""
    try:
        data = request.json
        strategy_name = data.get("strategy_name")
        
        if not strategy_name:
            return jsonify({"success": False, "message": "请提供策略名称"})
        
        result = strategy_manager.disable_strategy(strategy_name)
        if result:
            return jsonify({"success": True, "message": f"策略 {strategy_name} 已禁用"})
        else:
            return jsonify({"success": False, "message": f"禁用策略 {strategy_name} 失败"})
    except Exception as e:
        logger.error(f"禁用交易策略出错: {e}")
        return jsonify({"success": False, "message": str(e)})


@app.route('/api/quote')
def api_quote():
    """获取股票行情"""
    try:
        stock_code = request.args.get("stock_code")
        market = request.args.get("market", "HK")
        
        if not stock_code:
            return jsonify({"success": False, "message": "请提供股票代码"})
        
        # 获取行情上下文
        quote_ctx = None
        for _ in range(3): # 尝试获取3次
            quote_ctx = connection.get_quote_ctx()
            if quote_ctx:
                break
            time.sleep(1) # 等待1秒后重试

        if not quote_ctx:
            return jsonify({"success": False, "message": "获取行情上下文失败"})
        
        # 获取股票行情快照
        ret, data = quote_ctx.get_market_snapshot([stock_code])
        if ret != ft.RET_OK:
            return jsonify({"success": False, "message": f"获取股票行情失败: {data}"})
        
        # 转换为字典
        if len(data) > 0:
            row = data.iloc[0]
            quote = {
                "code": row['code'],
                "name": row['name'],
                "last_price": float(row['last_price']),
                "open_price": float(row['open_price']),
                "high_price": float(row['high_price']),
                "low_price": float(row['low_price']),
                "prev_close_price": float(row['prev_close_price']),
                "change_rate": float(row['change_rate']),
                "volume": int(row['volume']),
                "turnover": float(row['turnover']),
                "pe_ratio": float(row['pe_ratio']) if not pd.isna(row['pe_ratio']) else None,
                "market_val": float(row['market_val']) if not pd.isna(row['market_val']) else None
            }
            return jsonify({"success": True, "data": quote})
        else:
            return jsonify({"success": False, "message": f"未找到股票 {stock_code} 的行情信息"})
    except Exception as e:
        logger.error(f"获取股票行情出错: {e}")
        return jsonify({"success": False, "message": str(e)})


@app.route('/api/alerts')
def api_alerts():
    """获取提醒规则列表"""
    try:
        alerts = alert_manager.alerts
        alert_list = []
        
        for alert_id, alert in alerts.items():
            alert_info = {
                "id": alert_id,
                "stock_code": alert['stock_code'],
                "type": alert['type'],
                "condition": alert['condition'],
                "value": alert['value'],
                "enabled": alert['enabled']
            }
            alert_list.append(alert_info)
        
        return jsonify({"success": True, "data": alert_list})
    except Exception as e:
        logger.error(f"获取提醒规则列表出错: {e}")
        return jsonify({"success": False, "message": str(e)})


@app.route('/api/alert/add', methods=['POST'])
def api_alert_add():
    """添加提醒规则"""
    try:
        data = request.json
        stock_code = data.get("stock_code")
        alert_type = data.get("type")
        condition = data.get("condition")
        value = data.get("value")
        
        if not stock_code or not alert_type or not condition or not value:
            return jsonify({"success": False, "message": "请提供股票代码、类型、条件和值"})
        
        alert_id = alert_manager.add_alert(
            stock_code=stock_code,
            alert_type=alert_type,
            condition=condition,
            value=value
        )
        
        if alert_id:
            return jsonify({"success": True, "message": f"已添加提醒规则", "data": {"id": alert_id}})
        else:
            return jsonify({"success": False, "message": "添加提醒规则失败"})
    except Exception as e:
        logger.error(f"添加提醒规则出错: {e}")
        return jsonify({"success": False, "message": str(e)})


@app.route('/api/alert/remove', methods=['POST'])
def api_alert_remove():
    """移除提醒规则"""
    try:
        data = request.json
        alert_id = data.get("alert_id")
        
        if not alert_id:
            return jsonify({"success": False, "message": "请提供提醒ID"})
        
        result = alert_manager.remove_alert(alert_id)
        if result:
            return jsonify({"success": True, "message": f"已移除提醒规则 {alert_id}"})
        else:
            return jsonify({"success": False, "message": f"移除提醒规则 {alert_id} 失败"})
    except Exception as e:
        logger.error(f"移除提醒规则出错: {e}")
        return jsonify({"success": False, "message": str(e)})


@app.route('/api/alert/enable', methods=['POST'])
def api_alert_enable():
    """启用提醒规则"""
    try:
        data = request.json
        alert_id = data.get("alert_id")
        
        if not alert_id:
            return jsonify({"success": False, "message": "请提供提醒ID"})
        
        result = alert_manager.enable_alert(alert_id)
        if result:
            return jsonify({"success": True, "message": f"已启用提醒规则 {alert_id}"})
        else:
            return jsonify({"success": False, "message": f"启用提醒规则 {alert_id} 失败"})
    except Exception as e:
        logger.error(f"启用提醒规则出错: {e}")
        return jsonify({"success": False, "message": str(e)})


@app.route('/api/alert/disable', methods=['POST'])
def api_alert_disable():
    """禁用提醒规则"""
    try:
        data = request.json
        alert_id = data.get("alert_id")
        
        if not alert_id:
            return jsonify({"success": False, "message": "请提供提醒ID"})
        
        result = alert_manager.disable_alert(alert_id)
        if result:
            return jsonify({"success": True, "message": f"已禁用提醒规则 {alert_id}"})
        else:
            return jsonify({"success": False, "message": f"禁用提醒规则 {alert_id} 失败"})
    except Exception as e:
        logger.error(f"禁用提醒规则出错: {e}")
        return jsonify({"success": False, "message": str(e)})


@app.route('/api/system/start', methods=['POST'])
def api_system_start():
    """启动所有系统组件"""
    try:
        # 连接API
        conn_result = connection.connect()
        if not conn_result:
            return jsonify({"success": False, "message": "连接富途API失败，无法启动系统"})
        
        # 启动股票监控
        monitor_result = stock_monitor.start()
        
        # 启动自动交易
        trade_result = trade_executor.start()
        
        return jsonify({"success": True, "message": "系统已启动", "data": {
            "monitor": monitor_result,
            "trade": trade_result
        }})
    except Exception as e:
        logger.error(f"启动系统出错: {e}")
        return jsonify({"success": False, "message": str(e)})


@app.route('/api/system/stop', methods=['POST'])
def api_system_stop():
    """停止所有系统组件"""
    try:
        # 停止自动交易
        trade_result = trade_executor.stop()
        
        # 停止股票监控
        monitor_result = stock_monitor.stop()
        
        # 断开API连接
        conn_result = connection.disconnect()
        
        return jsonify({"success": True, "message": "系统已停止", "data": {
            "monitor": monitor_result,
            "trade": trade_result,
            "connection": conn_result
        }})
    except Exception as e:
        logger.error(f"停止系统出错: {e}")
        return jsonify({"success": False, "message": str(e)})


def main(config=None, port=None, host=None, debug=False):
    """主函数
    
    Args:
        config (str, optional): 配置文件路径. Defaults to None.
        port (int, optional): Web服务端口. Defaults to None.
        host (str, optional): Web服务主机. Defaults to None.
        debug (bool, optional): 是否启用调试模式. Defaults to False.
    """
    import argparse
    import sys
    
    # 如果没有传入参数，则从命令行解析
    if config is None and port is None and host is None and len(sys.argv) > 1:
        parser = argparse.ArgumentParser(description="富途自动化交易系统Web界面")
        parser.add_argument("-c", "--config", default="config.json", help="配置文件路径")
        parser.add_argument("-p", "--port", type=int, default=5000, help="Web服务端口")
        parser.add_argument("--host", default="127.0.0.1", help="Web服务主机")
        parser.add_argument("--debug", action="store_true", help="是否启用调试模式")
        args = parser.parse_args()
        
        config = args.config
        port = args.port
        host = args.host
        debug = args.debug
    
    # 设置默认值
    if config is None:
        config = "config.json"
    if port is None:
        port = 5000
    if host is None:
        host = "127.0.0.1"
    
    # 初始化系统
    if not init_system(config):
        print("系统初始化失败，无法启动Web界面")
        return
    
    # 启动Web服务
    app.run(host=host, port=port, debug=debug)


if __name__ == "__main__":
    main()