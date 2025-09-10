#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
富途自动化交易系统 - 基本使用示例

本示例展示了如何使用系统的核心功能：
1. 连接富途API
2. 监控股票行情
3. 设置提醒规则
4. 执行简单交易
"""

import os
import sys
import time
import json
import logging
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入系统模块
from futu_api.connection import FutuConnection
from market_monitor.stock_monitor import StockMonitor
from market_monitor.alert import AlertManager
from trading.order import OrderManager
from utils.logger import setup_logger
from utils.notification import NotificationManager


# 设置日志
logger = setup_logger('example', level=logging.INFO)


def load_config(config_file='config.json'):
    """加载配置文件"""
    config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), config_file)
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"加载配置文件失败: {e}")
        sys.exit(1)


def example_stock_monitor(connection, config):
    """股票监控示例"""
    logger.info("=== 股票监控示例 ===")
    
    # 创建通知管理器
    notification = NotificationManager(
        email_config=config.get('notification', {}).get('email', {}),
        desktop_config=config.get('notification', {}).get('desktop', {})
    )
    
    # 创建提醒管理器
    alert_manager = AlertManager(notification)
    
    # 创建股票监控器
    monitor = StockMonitor(connection, alert_manager)
    
    # 添加股票
    for stock in config.get('stocks', []):
        monitor.add_stock(stock['code'], stock['name'])
        logger.info(f"添加股票: {stock['code']} {stock['name']}")
    
    # 添加提醒规则
    for price_alert in config.get('alerts', {}).get('price', []):
        alert_manager.add_price_alert(
            price_alert['stock'],
            price_alert['condition'],
            price_alert['value']
        )
        logger.info(f"添加价格提醒: {price_alert['stock']} {price_alert['condition']} {price_alert['value']}")
    
    for percent_alert in config.get('alerts', {}).get('percent', []):
        alert_manager.add_percent_alert(
            percent_alert['stock'],
            percent_alert['condition'],
            percent_alert['value']
        )
        logger.info(f"添加涨跌幅提醒: {percent_alert['stock']} {percent_alert['condition']} {percent_alert['value']}%")
    
    # 启动监控
    monitor.start()
    logger.info("股票监控已启动")
    
    # 获取股票行情
    for stock in config.get('stocks', [])[:2]:  # 只获取前两个股票的行情作为示例
        code = stock['code']
        quote = monitor.get_stock_quote(code)
        if quote:
            logger.info(f"股票行情 - {code}: 当前价格 {quote.get('price')}, 涨跌幅 {quote.get('change_rate')}%, "
                       f"成交量 {quote.get('volume')}")
    
    # 运行一段时间
    logger.info("监控运行中，等待10秒...")
    time.sleep(10)
    
    # 停止监控
    monitor.stop()
    logger.info("股票监控已停止")
    
    return monitor, alert_manager


def example_trading(connection, config, monitor):
    """交易示例"""
    logger.info("\n=== 交易示例 ===")
    
    # 创建订单管理器
    order_manager = OrderManager(
        connection,
        account_id=config.get('account', {}).get('account_id', ''),
        trade_env=config.get('account', {}).get('trade_env', 'SIMULATE'),
        market=config.get('account', {}).get('market', 'HK'),
        risk_control=config.get('risk_control', {})
    )
    
    # 获取账户信息
    account_info = order_manager.get_account_info()
    if account_info:
        logger.info(f"账户信息 - 资金: {account_info.get('power')}, "
                   f"总资产: {account_info.get('total_assets')}, "
                   f"现金: {account_info.get('cash')}")
    
    # 获取持仓信息
    positions = order_manager.get_positions()
    logger.info(f"当前持仓数量: {len(positions)}")
    for pos in positions:
        logger.info(f"持仓 - {pos.get('stock_code')}: 数量 {pos.get('quantity')}, "
                   f"可卖数量 {pos.get('can_sell_quantity')}, "
                   f"成本价 {pos.get('cost_price')}, "
                   f"市值 {pos.get('market_value')}")
    
    # 模拟下单（仅在模拟盘环境执行）
    if config.get('account', {}).get('trade_env', '') == 'SIMULATE':
        # 选择第一个股票作为示例
        if config.get('stocks'):
            example_stock = config.get('stocks')[0]['code']
            
            # 获取股票行情
            quote = monitor.get_stock_quote(example_stock)
            if quote and quote.get('price'):
                price = quote.get('price')
                # 买入价略低于当前价
                buy_price = round(price * 0.99, 2)
                # 卖出价略高于当前价
                sell_price = round(price * 1.01, 2)
                
                # 模拟买入
                logger.info(f"尝试买入 {example_stock}, 价格: {buy_price}, 数量: 100股")
                buy_result = order_manager.place_order(
                    stock_code=example_stock,
                    price=buy_price,
                    quantity=100,
                    direction='BUY',
                    order_type='LIMIT'
                )
                
                if buy_result and buy_result.get('order_id'):
                    order_id = buy_result.get('order_id')
                    logger.info(f"买入订单已提交，订单号: {order_id}")
                    
                    # 等待一段时间
                    logger.info("等待3秒...")
                    time.sleep(3)
                    
                    # 查询订单状态
                    order_status = order_manager.get_order_status(order_id)
                    logger.info(f"订单状态: {order_status}")
                    
                    # 取消订单
                    if order_status in ['SUBMITTED', 'FILLED_PART']:
                        cancel_result = order_manager.cancel_order(order_id)
                        logger.info(f"取消订单结果: {'成功' if cancel_result else '失败'}")
                else:
                    logger.warning("买入订单提交失败")
                
                # 模拟卖出（如果有持仓）
                for pos in positions:
                    if pos.get('stock_code') == example_stock and pos.get('can_sell_quantity', 0) > 0:
                        sell_quantity = min(pos.get('can_sell_quantity', 0), 100)
                        logger.info(f"尝试卖出 {example_stock}, 价格: {sell_price}, 数量: {sell_quantity}股")
                        sell_result = order_manager.place_order(
                            stock_code=example_stock,
                            price=sell_price,
                            quantity=sell_quantity,
                            direction='SELL',
                            order_type='LIMIT'
                        )
                        
                        if sell_result and sell_result.get('order_id'):
                            logger.info(f"卖出订单已提交，订单号: {sell_result.get('order_id')}")
                        else:
                            logger.warning("卖出订单提交失败")
                        break
    else:
        logger.info("当前为实盘环境，跳过模拟交易示例")
    
    return order_manager


def main():
    """主函数"""
    logger.info("富途自动化交易系统 - 基本使用示例")
    logger.info(f"当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 加载配置
    config = load_config()
    
    # 连接富途API
    connection = FutuConnection(
        host=config.get('api', {}).get('host', '127.0.0.1'),
        port=config.get('api', {}).get('port', 11111),
        client_id=22,
        unlock_password=config.get('api', {}).get('unlock_password', ''),
        security_firm=config.get('api', {}).get('security_firm', 'FUTUSECURITIES')
    )
    
    try:
        # 连接API
        logger.info("连接富途API...")
        if connection.connect():
            logger.info("富途API连接成功")
            
            # 运行股票监控示例
            monitor, alert_manager = example_stock_monitor(connection, config)
            
            # 运行交易示例
            order_manager = example_trading(connection, config, monitor)
            
            logger.info("\n示例运行完成")
        else:
            logger.error("富途API连接失败")
    except Exception as e:
        logger.exception(f"运行示例时发生错误: {e}")
    finally:
        # 断开连接
        if connection.is_connected():
            connection.disconnect()
            logger.info("富途API已断开连接")


if __name__ == '__main__':
    main()