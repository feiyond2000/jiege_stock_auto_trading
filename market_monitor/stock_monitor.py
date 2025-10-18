#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
股票监控模块

负责监控股票行情并根据设定的条件触发提醒。
"""

import time
import threading
import logging
from datetime import datetime
import futu as ft


class StockMonitor:
    """股票监控类"""
    
    def __init__(self, connection, config, notification, logger=None):
        """初始化股票监控器
        
        Args:
            connection: FutuConnection实例
            config: 监控配置
            notification: NotificationManager实例
            logger: 日志记录器
        """
        self.connection = connection
        self.config = config
        self.notification = notification
        self.logger = logger or logging.getLogger("futu_trader")
        
        self.running = False
        self.monitor_thread = None
        self.stock_data = {}  # 存储股票数据
        self.triggered_alerts = set()  # 已触发的提醒，避免重复提醒
        
        # 初始化股票列表
        self.stocks = self.config.get("stocks", [])
        self.refresh_interval = self.config.get("refresh_interval", 60)  # 默认60秒刷新一次
    
    def get_stocks(self):
        """获取监控的股票列表
        
        Returns:
            list: 股票列表
        """
        return self.stocks
    
    def start(self):
        """启动股票监控
        
        Returns:
            bool: 是否成功启动
        """
        if self.running:
            self.logger.info("股票监控已经在运行")
            return True
        
        if not self.connection.connected:
            if not self.connection.connect():
                self.logger.error("无法连接到富途API，股票监控启动失败")
                return False
        
        self.running = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop)
        self.monitor_thread.daemon = True
        self.monitor_thread.start()
        
        self.logger.info("股票监控已启动")
        return True
    
    def stop(self):
        """停止股票监控
        
        Returns:
            bool: 是否成功停止
        """
        if not self.running:
            self.logger.info("股票监控已经停止")
            return True
        
        self.running = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5.0)
            self.monitor_thread = None
        
        self.logger.info("股票监控已停止")
        return True
    
    def _monitor_loop(self):
        """监控循环"""
        self.logger.info("开始监控股票行情...")
        
        # 订阅股票行情
        self._subscribe_stocks()
        
        # 主循环
        while self.running:
            try:
                # 检查连接状态
                if not self.connection.check_connection():
                    self.logger.warning("富途API连接已断开，尝试重新连接...")
                    if not self.connection.reconnect():
                        self.logger.error("重新连接失败，暂停监控")
                        time.sleep(10)  # 等待10秒后重试
                        continue
                    # 重新订阅股票
                    self._subscribe_stocks()
                
                # 获取股票行情
                self._update_stock_data()
                
                # 检查提醒条件
                self._check_alerts()
                
                # 等待下一次刷新
                time.sleep(self.refresh_interval)
            except Exception as e:
                self.logger.error(f"监控循环出错: {e}")
                time.sleep(5)  # 出错后等待5秒再继续
    
    def _subscribe_stocks(self):
        """订阅股票行情"""
        if not self.stocks:
            self.logger.warning("没有配置要监控的股票")
            return
        
        quote_ctx = self.connection.get_quote_ctx()
        if not quote_ctx:
            self.logger.error("获取行情上下文失败，无法订阅股票")
            return
        
        # 获取所有股票代码
        stock_codes = [stock["code"] for stock in self.stocks]
        
        try:
            # 订阅基本行情和逐笔
            ret, data = quote_ctx.subscribe(stock_codes, [
                ft.SubType.QUOTE,  # 基本行情
                ft.SubType.TICKER,  # 逐笔
                ft.SubType.RT_DATA  # 实时分时
            ])
            
            if ret != ft.RET_OK:
                self.logger.error(f"订阅股票行情失败: {data}")
                return
            
            self.logger.info(f"成功订阅 {len(stock_codes)} 只股票的行情")
        except Exception as e:
            self.logger.error(f"订阅股票行情时出错: {e}")
    
    def _update_stock_data(self):
        """更新股票数据"""
        if not self.stocks:
            return
        
        quote_ctx = self.connection.get_quote_ctx()
        if not quote_ctx:
            self.logger.error("获取行情上下文失败，无法更新股票数据")
            return
        
        # 获取所有股票代码
        stock_codes = [stock["code"] for stock in self.stocks]
        
        try:
            # 获取股票实时行情
            ret, data = quote_ctx.get_market_snapshot(stock_codes)
            if ret != ft.RET_OK:
                self.logger.error(f"获取股票行情快照失败: {data}")
                return
            
            # 更新股票数据
            for _, row in data.iterrows():
                code = row['code']
                last_price = row['last_price']
                open_price = row['open_price']
                high_price = row['high_price']
                low_price = row['low_price']
                volume = row['volume']
                turnover = row['turnover']
                
                # 使用API返回的涨跌幅，而不是自己计算
                raw_change_percent = row.get('change_percent', 0.0)
                change_percent = raw_change_percent
                if not isinstance(change_percent, (int, float)):
                    try:
                        change_percent = float(change_percent)
                    except ValueError:
                        change_percent = 0.0
                self.logger.debug(f"股票 {code} 原始 change_percent: {raw_change_percent}, 处理后 change_percent: {change_percent}")
                
                # 存储数据
                if code not in self.stock_data:
                    self.stock_data[code] = {
                        'prev_price': last_price,
                        'prev_update_time': datetime.now()
                    }
                
                # 计算价格变化
                prev_price = self.stock_data[code].get('prev_price', last_price)
                price_change = last_price - prev_price
                
                # 更新数据
                self.stock_data[code].update({
                    'last_price': last_price,
                    'open_price': open_price,
                    'high_price': high_price,
                    'low_price': low_price,
                    'volume': volume,
                    'turnover': turnover,
                    'change_percent': change_percent,
                    'price_change': price_change,
                    'update_time': datetime.now()
                })
                
                # 每次更新后记录当前价格作为下次比较的基准
                self.stock_data[code]['prev_price'] = last_price
                self.stock_data[code]['prev_update_time'] = datetime.now()
                
                self.logger.debug(f"更新股票 {code} 数据: 价格={last_price}, 涨跌幅={change_percent:.2f}%")
        except Exception as e:
            self.logger.error(f"更新股票数据时出错: {e}")
    
    def _check_alerts(self):
        """检查提醒条件"""
        if not self.stocks or not self.stock_data:
            return
        
        current_time = datetime.now()
        
        # 遍历所有股票
        for stock in self.stocks:
            code = stock["code"]
            name = stock.get("name", code)
            
            # 检查是否有该股票的数据
            if code not in self.stock_data:
                continue
            
            stock_data = self.stock_data[code]
            last_price = stock_data.get('last_price')
            change_percent = stock_data.get('change_percent', 0)
            
            if last_price is None:
                continue
            
            # 检查该股票的所有提醒条件
            for alert in stock.get("alerts", []):
                alert_type = alert.get("type")
                alert_value = alert.get("value")
                alert_message = alert.get("message", f"{name} 触发提醒")
                
                # 生成提醒ID，用于避免重复提醒
                alert_id = f"{code}_{alert_type}_{alert_value}"
                
                # 如果已经触发过，检查是否需要重置
                if alert_id in self.triggered_alerts:
                    # 对于价格类型的提醒，当价格回落/回升一定比例后重置
                    if alert_type == "price_above" and last_price < alert_value * 0.98:
                        self.triggered_alerts.remove(alert_id)
                    elif alert_type == "price_below" and last_price > alert_value * 1.02:
                        self.triggered_alerts.remove(alert_id)
                    # 对于涨跌幅类型的提醒，每天重置
                    elif alert_type == "change_percent":
                        # 检查上次触发时间，如果是前一天则重置
                        last_trigger_time = stock_data.get('last_trigger_time', {})
                        if alert_id in last_trigger_time:
                            if (current_time - last_trigger_time[alert_id]).days >= 1:
                                self.triggered_alerts.remove(alert_id)
                    continue
                
                # 检查提醒条件
                triggered = False
                
                if alert_type == "price_above" and last_price > alert_value:
                    triggered = True
                    message = f"{alert_message} (当前价格: {last_price})"
                
                elif alert_type == "price_below" and last_price < alert_value:
                    triggered = True
                    message = f"{alert_message} (当前价格: {last_price})"
                
                elif alert_type == "change_percent" and abs(change_percent) > alert_value:
                    triggered = True
                    direction = "上涨" if change_percent > 0 else "下跌"
                    message = f"{name} {direction} {abs(change_percent):.2f}% (当前价格: {last_price})"
                
                # 如果触发提醒
                if triggered:
                    self.logger.info(f"触发股票提醒: {message}")
                    
                    # 发送通知
                    self.notification.send_notification(
                        title=f"股票提醒 - {name}",
                        message=message,
                        level="INFO"
                    )
                    
                    # 记录已触发的提醒
                    self.triggered_alerts.add(alert_id)
                    
                    # 记录触发时间
                    if 'last_trigger_time' not in stock_data:
                        stock_data['last_trigger_time'] = {}
                    stock_data['last_trigger_time'][alert_id] = current_time
    
    def add_stock(self, code, name=None, alerts=None):
        """添加监控股票
        
        Args:
            code: 股票代码
            name: 股票名称
            alerts: 提醒条件列表
            
        Returns:
            bool: 是否成功添加
        """
        # 检查是否已存在
        for stock in self.stocks:
            if stock["code"] == code:
                self.logger.warning(f"股票 {code} 已在监控列表中")
                return False
        
        # 添加新股票
        new_stock = {
            "code": code,
            "name": name or code,
            "alerts": alerts or []
        }
        
        self.stocks.append(new_stock)
        self.logger.info(f"添加股票 {code} 到监控列表")
        
        # 如果监控已启动，订阅该股票
        if self.running:
            quote_ctx = self.connection.get_quote_ctx()
            if quote_ctx:
                try:
                    ret, data = quote_ctx.subscribe([code], [
                        ft.SubType.QUOTE,
                        ft.SubType.TICKER,
                        ft.SubType.RT_DATA
                    ])
                    
                    if ret != ft.RET_OK:
                        self.logger.error(f"订阅新添加的股票 {code} 失败: {data}")
                except Exception as e:
                    self.logger.error(f"订阅新添加的股票 {code} 时出错: {e}")
        
        return True
    
    def remove_stock(self, code):
        """移除监控股票
        
        Args:
            code: 股票代码
            
        Returns:
            bool: 是否成功移除
        """
        for i, stock in enumerate(self.stocks):
            if stock["code"] == code:
                self.stocks.pop(i)
                
                # 移除相关数据
                if code in self.stock_data:
                    del self.stock_data[code]
                
                # 移除相关的已触发提醒
                self.triggered_alerts = {alert_id for alert_id in self.triggered_alerts 
                                        if not alert_id.startswith(f"{code}_")}
                
                self.logger.info(f"从监控列表中移除股票 {code}")
                return True
        
        self.logger.warning(f"股票 {code} 不在监控列表中")
        return False
    
    def get_stock_data(self, code=None):
        """获取股票数据
        
        Args:
            code: 股票代码，如果为None则返回所有股票数据
            
        Returns:
            dict: 股票数据
        """
        if code:
            return self.stock_data.get(code)
        return self.stock_data