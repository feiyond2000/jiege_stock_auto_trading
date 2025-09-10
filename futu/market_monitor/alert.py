#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
提醒功能模块

负责处理股票价格提醒和交易信号提醒。
"""

import logging
from datetime import datetime
import time


class AlertManager:
    """提醒管理器"""
    
    def __init__(self, notification, logger=None):
        """初始化提醒管理器
        
        Args:
            notification: NotificationManager实例
            logger: 日志记录器
        """
        self.notification = notification
        self.logger = logger or logging.getLogger("futu_trader")
        self.alert_history = []  # 提醒历史记录
        self.alerts = {}  # 提醒规则字典
    
    def price_alert(self, stock_code, stock_name, price, alert_type, threshold):
        """价格提醒
        
        Args:
            stock_code: 股票代码
            stock_name: 股票名称
            price: 当前价格
            alert_type: 提醒类型 (price_above, price_below)
            threshold: 阈值
            
        Returns:
            bool: 是否成功发送提醒
        """
        if alert_type == "price_above":
            if price > threshold:
                message = f"{stock_name} ({stock_code}) 价格上涨至 {price}，超过设定阈值 {threshold}"
                self._send_alert("价格上涨提醒", message, stock_code, "price_above")
                return True
        
        elif alert_type == "price_below":
            if price < threshold:
                message = f"{stock_name} ({stock_code}) 价格下跌至 {price}，低于设定阈值 {threshold}"
                self._send_alert("价格下跌提醒", message, stock_code, "price_below")
                return True
        
        return False
    
    def change_alert(self, stock_code, stock_name, change_percent, threshold):
        """涨跌幅提醒
        
        Args:
            stock_code: 股票代码
            stock_name: 股票名称
            change_percent: 涨跌幅百分比
            threshold: 阈值
            
        Returns:
            bool: 是否成功发送提醒
        """
        if abs(change_percent) > threshold:
            direction = "上涨" if change_percent > 0 else "下跌"
            message = f"{stock_name} ({stock_code}) {direction} {abs(change_percent):.2f}%，超过设定阈值 {threshold}%"
            self._send_alert(f"涨跌幅提醒", message, stock_code, "change_percent")
            return True
        
        return False
    
    def volume_alert(self, stock_code, stock_name, volume, threshold):
        """成交量提醒
        
        Args:
            stock_code: 股票代码
            stock_name: 股票名称
            volume: 成交量
            threshold: 阈值
            
        Returns:
            bool: 是否成功发送提醒
        """
        if volume > threshold:
            message = f"{stock_name} ({stock_code}) 成交量达到 {volume}，超过设定阈值 {threshold}"
            self._send_alert("成交量提醒", message, stock_code, "volume")
            return True
        
        return False
    
    def ma_cross_alert(self, stock_code, stock_name, direction, fast_period, slow_period):
        """均线交叉提醒
        
        Args:
            stock_code: 股票代码
            stock_name: 股票名称
            direction: 交叉方向 (above, below)
            fast_period: 快线周期
            slow_period: 慢线周期
            
        Returns:
            bool: 是否成功发送提醒
        """
        if direction == "above":
            message = f"{stock_name} ({stock_code}) {fast_period}日均线上穿{slow_period}日均线，可能是买入信号"
            self._send_alert("均线交叉提醒", message, stock_code, "ma_cross_above")
        else:
            message = f"{stock_name} ({stock_code}) {fast_period}日均线下穿{slow_period}日均线，可能是卖出信号"
            self._send_alert("均线交叉提醒", message, stock_code, "ma_cross_below")
        
        return True
    
    def trade_signal_alert(self, stock_code, stock_name, signal_type, price=None, quantity=None, reason=None):
        """交易信号提醒
        
        Args:
            stock_code: 股票代码
            stock_name: 股票名称
            signal_type: 信号类型 (buy, sell)
            price: 价格
            quantity: 数量
            reason: 原因
            
        Returns:
            bool: 是否成功发送提醒
        """
        if signal_type == "buy":
            title = "买入信号提醒"
            action = "买入"
        else:
            title = "卖出信号提醒"
            action = "卖出"
        
        price_str = f"价格 {price}" if price else ""
        quantity_str = f"数量 {quantity}" if quantity else ""
        reason_str = f"原因: {reason}" if reason else ""
        
        details = ", ".join(filter(None, [price_str, quantity_str]))
        if details:
            message = f"{stock_name} ({stock_code}) 产生{action}信号，{details}"
        else:
            message = f"{stock_name} ({stock_code}) 产生{action}信号"
        
        if reason_str:
            message += f"\n{reason_str}"
        
        self._send_alert(title, message, stock_code, f"signal_{signal_type}")
        return True
    
    def custom_alert(self, title, message, stock_code=None, alert_type="custom"):
        """自定义提醒
        
        Args:
            title: 提醒标题
            message: 提醒内容
            stock_code: 股票代码
            alert_type: 提醒类型
            
        Returns:
            bool: 是否成功发送提醒
        """
        self._send_alert(title, message, stock_code, alert_type)
        return True
    
    def _send_alert(self, title, message, stock_code=None, alert_type=""):
        """发送提醒
        
        Args:
            title: 提醒标题
            message: 提醒内容
            stock_code: 股票代码
            alert_type: 提醒类型
        """
        try:
            # 记录提醒
            self.logger.info(f"提醒: {title} - {message}")
            
            # 发送通知
            self.notification.send_notification(title, message)
            
            # 添加到历史记录
            self.alert_history.append({
                "time": datetime.now(),
                "title": title,
                "message": message,
                "stock_code": stock_code,
                "type": alert_type
            })
            
            # 限制历史记录长度
            if len(self.alert_history) > 100:
                self.alert_history = self.alert_history[-100:]
        except Exception as e:
            self.logger.error(f"发送提醒失败: {e}")
    
    def get_alert_history(self, stock_code=None, alert_type=None, limit=20):
        """获取提醒历史
        
        Args:
            stock_code: 股票代码过滤
            alert_type: 提醒类型过滤
            limit: 返回记录数量限制
            
        Returns:
            list: 提醒历史记录
        """
        filtered_history = self.alert_history
        
        if stock_code:
            filtered_history = [alert for alert in filtered_history 
                               if alert.get("stock_code") == stock_code]
        
        if alert_type:
            filtered_history = [alert for alert in filtered_history 
                               if alert.get("type") == alert_type]
        
        # 返回最近的记录
        return filtered_history[-limit:]
    
    def add_alert(self, stock_code, alert_type, condition, value, enabled=True):
        """添加提醒规则
        
        Args:
            stock_code: 股票代码
            alert_type: 提醒类型 (price_above, price_below, change_percent, volume)
            condition: 条件描述
            value: 阈值
            enabled: 是否启用
            
        Returns:
            str: 提醒ID
        """
        try:
            alert_id = f"{stock_code}_{alert_type}_{int(time.time())}"
            
            self.alerts[alert_id] = {
                'stock_code': stock_code,
                'type': alert_type,
                'condition': condition,
                'value': value,
                'enabled': enabled,
                'created_time': datetime.now()
            }
            
            self.logger.info(f"添加提醒规则: {alert_id} - {stock_code} {alert_type} {condition} {value}")
            return alert_id
        except Exception as e:
            self.logger.error(f"添加提醒规则失败: {e}")
            return None
    
    def remove_alert(self, alert_id):
        """移除提醒规则
        
        Args:
            alert_id: 提醒ID
            
        Returns:
            bool: 是否成功移除
        """
        try:
            if alert_id in self.alerts:
                del self.alerts[alert_id]
                self.logger.info(f"移除提醒规则: {alert_id}")
                return True
            else:
                self.logger.warning(f"提醒规则不存在: {alert_id}")
                return False
        except Exception as e:
            self.logger.error(f"移除提醒规则失败: {e}")
            return False
    
    def enable_alert(self, alert_id):
        """启用提醒规则
        
        Args:
            alert_id: 提醒ID
            
        Returns:
            bool: 是否成功启用
        """
        try:
            if alert_id in self.alerts:
                self.alerts[alert_id]['enabled'] = True
                self.logger.info(f"启用提醒规则: {alert_id}")
                return True
            else:
                self.logger.warning(f"提醒规则不存在: {alert_id}")
                return False
        except Exception as e:
            self.logger.error(f"启用提醒规则失败: {e}")
            return False
    
    def disable_alert(self, alert_id):
        """禁用提醒规则
        
        Args:
            alert_id: 提醒ID
            
        Returns:
            bool: 是否成功禁用
        """
        try:
            if alert_id in self.alerts:
                self.alerts[alert_id]['enabled'] = False
                self.logger.info(f"禁用提醒规则: {alert_id}")
                return True
            else:
                self.logger.warning(f"提醒规则不存在: {alert_id}")
                return False
        except Exception as e:
            self.logger.error(f"禁用提醒规则失败: {e}")
            return False