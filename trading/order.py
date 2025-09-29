#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
订单管理模块

负责处理股票订单的创建、提交和查询。
"""

import logging
import uuid
from datetime import datetime
import futu as ft
import pandas as pd


class OrderManager:
    """订单管理类"""
    
    def __init__(self, connection, config, notification, logger=None):
        """初始化订单管理器
        
        Args:
            connection: FutuConnection实例
            config: 交易配置
            notification: NotificationManager实例
            logger: 日志记录器
        """
        self.connection = connection
        self.config = config
        self.notification = notification
        self.logger = logger or logging.getLogger("futu_trader")
        
        self.orders = []  # 订单记录
        self.risk_control = self.config.get("risk_control", {})
    
    def place_order(self, stock_code, direction, quantity, price=None, order_type=ft.OrderType.NORMAL, 
                   trade_env=ft.TrdEnv.SIMULATE, market=ft.Market.HK, strategy_name=None):
        """下单
        
        Args:
            stock_code: 股票代码
            direction: 交易方向 (BUY, SELL)
            quantity: 数量
            price: 价格，如果为None则为市价单
            order_type: 订单类型
            trade_env: 交易环境
            market: 交易市场
            strategy_name: 策略名称
            
        Returns:
            dict: 订单信息
        """
        # 风险控制检查
        if not self._risk_check(stock_code, direction, quantity, price):
            return None
        
        # 获取交易上下文
        trade_ctx = self.connection.get_trade_ctx(trade_env=trade_env)
        if not trade_ctx:
            self.logger.error("获取交易上下文失败，无法下单")
            return None
        
        # 生成订单ID
        order_id = str(uuid.uuid4())
        
        try:
            # 设置订单参数
            if direction == "BUY":
                trd_side = ft.TrdSide.BUY
            else:
                trd_side = ft.TrdSide.SELL
            
            # 如果没有指定价格，使用市价单
            if price is None:
                order_type = ft.OrderType.MARKET
                price = 0.0
            
            # 提交订单
            ret, data = trade_ctx.place_order(
                price=price,
                qty=quantity,
                code=stock_code,
                trd_side=trd_side,
                order_type=order_type,
                trd_env=trade_env
            )
            
            if ret != ft.RET_OK:
                self.logger.error(f"下单失败: {data}")
                
                # 发送通知
                self.notification.send_notification(
                    title="下单失败",
                    message=f"股票 {stock_code} {direction} 订单提交失败: {data}",
                    level="ERROR"
                )
                
                return None
            
            # 获取订单号
            futu_order_id = data['order_id'][0]
            
            # 记录订单信息
            order_info = {
                "id": order_id,
                "futu_order_id": futu_order_id,
                "stock_code": stock_code,
                "direction": direction,
                "quantity": quantity,
                "price": price,
                "order_type": order_type,
                "trade_env": trade_env,
                "market": market,
                "status": "SUBMITTED",
                "strategy_name": strategy_name,
                "create_time": datetime.now(),
                "update_time": datetime.now()
            }
            
            self.orders.append(order_info)
            
            self.logger.info(f"订单提交成功: {stock_code} {direction} {quantity}股 @ {price}")
            
            # 发送通知
            self.notification.send_notification(
                title="订单提交成功",
                message=f"股票 {stock_code} {direction} {quantity}股 @ {price} 订单已提交",
                level="INFO"
            )
            
            return order_info
        except Exception as e:
            self.logger.error(f"下单时出错: {e}")
            
            # 发送通知
            self.notification.send_notification(
                title="下单出错",
                message=f"股票 {stock_code} {direction} 订单提交出错: {e}",
                level="ERROR"
            )
            
            return None
    
    def cancel_order(self, order_id, trade_env=ft.TrdEnv.SIMULATE):
        """取消订单
        
        Args:
            order_id: 订单ID
            trade_env: 交易环境
            
        Returns:
            bool: 是否成功取消
        """
        # 查找订单
        order_info = None
        for order in self.orders:
            if order["id"] == order_id:
                order_info = order
                break
        
        if not order_info:
            self.logger.error(f"未找到订单 {order_id}")
            return False
        
        # 获取交易上下文
        trade_ctx = self.connection.get_trade_ctx(trade_env=trade_env)
        if not trade_ctx:
            self.logger.error("获取交易上下文失败，无法取消订单")
            return False
        
        try:
            # 取消订单
            ret, data = trade_ctx.modify_order(
                modify_order_op=ft.ModifyOrderOp.CANCEL,
                order_id=order_info["futu_order_id"],
                qty=0,
                price=0,
                trd_env=trade_env
            )
            
            if ret != ft.RET_OK:
                self.logger.error(f"取消订单失败: {data}")
                return False
            
            # 更新订单状态
            order_info["status"] = "CANCELLED"
            order_info["update_time"] = datetime.now()
            
            self.logger.info(f"订单 {order_id} 已取消")
            
            # 发送通知
            self.notification.send_notification(
                title="订单已取消",
                message=f"股票 {order_info['stock_code']} {order_info['direction']} 订单已取消",
                level="INFO"
            )
            
            return True
        except Exception as e:
            self.logger.error(f"取消订单时出错: {e}")
            return False
    
    def get_order_status(self, order_id, trade_env=ft.TrdEnv.SIMULATE):
        """获取订单状态
        
        Args:
            order_id: 订单ID
            trade_env: 交易环境
            
        Returns:
            dict: 订单状态信息
        """
        # 查找订单
        order_info = None
        for order in self.orders:
            if order["id"] == order_id:
                order_info = order
                break
        
        if not order_info:
            self.logger.error(f"未找到订单 {order_id}")
            return None
        
        # 获取交易上下文
        trade_ctx = self.connection.get_trade_ctx(trade_env=trade_env)
        if not trade_ctx:
            self.logger.error("获取交易上下文失败，无法查询订单状态")
            return None
        
        try:
            # 查询订单状态
            ret, data = trade_ctx.order_list_query(
                order_id=order_info["futu_order_id"],
                trd_env=trade_env
            )
            
            if ret != ft.RET_OK:
                self.logger.error(f"查询订单状态失败: {data}")
                return None
            
            if len(data) == 0:
                self.logger.warning(f"未找到订单 {order_id} 的状态信息")
                return None
            
            # 更新订单状态
            status = data['order_status'][0]
            dealt_qty = data['dealt_qty'][0]
            dealt_avg_price = data['dealt_avg_price'][0]
            
            order_info["status"] = status
            order_info["dealt_qty"] = dealt_qty
            order_info["dealt_avg_price"] = dealt_avg_price
            order_info["update_time"] = datetime.now()
            
            return order_info
        except Exception as e:
            self.logger.error(f"获取订单状态时出错: {e}")
            return None
    
    def get_position(self, stock_code=None, trade_env=ft.TrdEnv.SIMULATE):
        """获取持仓信息
        
        Args:
            stock_code: 股票代码，如果为None则返回所有持仓
            trade_env: 交易环境
            
        Returns:
            dict: 持仓信息
        """
        # 获取交易上下文
        trade_ctx = self.connection.get_trade_ctx(trade_env=trade_env)
        if not trade_ctx:
            self.logger.error("获取交易上下文失败，无法查询持仓")
            return None
        
        try:
            # 查询持仓
            ret, data = trade_ctx.position_list_query(
                code=stock_code,
                trd_env=trade_env
            )
            
            if ret != ft.RET_OK:
                self.logger.error(f"查询持仓失败: {data}")
                return None
            
            # 确保market_val字段存在且为数值类型
            if data is not None and len(data) > 0:
                # 如果market_val不存在，尝试使用其他字段计算
                if 'market_val' not in data.columns:
                    if 'qty' in data.columns and 'market_price' in data.columns:
                        data['market_val'] = data['qty'] * data['market_price']
                    elif 'qty' in data.columns and 'last_price' in data.columns:
                        data['market_val'] = data['qty'] * data['last_price']
                    else:
                        data['market_val'] = 0.0
                else:
                    # 确保market_val为数值类型
                    data['market_val'] = pd.to_numeric(data['market_val'], errors='coerce').fillna(0.0)
                
                # 确保cost_price存在
                if 'cost_price' not in data.columns:
                    data['cost_price'] = 0.0
                else:
                    data['cost_price'] = pd.to_numeric(data['cost_price'], errors='coerce').fillna(0.0)
                
                # 确保qty存在
                if 'qty' not in data.columns:
                    data['qty'] = 0
                else:
                    data['qty'] = pd.to_numeric(data['qty'], errors='coerce').fillna(0).astype(int)
            
            return data
        except Exception as e:
            self.logger.error(f"获取持仓信息时出错: {e}")
            return None
    
    def get_account_info(self, trade_env=ft.TrdEnv.SIMULATE):
        """获取账户信息
        
        Args:
            trade_env: 交易环境
            
        Returns:
            dict: 账户信息
        """
        # 获取交易上下文
        trade_ctx = self.connection.get_trade_ctx(trade_env=trade_env)
        if not trade_ctx:
            self.logger.error("获取交易上下文失败，无法查询账户信息")
            return None
        
        try:
            # 获取账户列表
            ret, acc_list = trade_ctx.get_acc_list()
            if ret != ft.RET_OK:
                self.logger.error(f"获取账户列表失败: {acc_list}")
                return None
            
            if len(acc_list) == 0:
                self.logger.error("没有可用的交易账户")
                return None
            
            # 获取第一个账户的信息
            acc_id = acc_list['acc_id'][0]
            acc_type = acc_list['acc_type'][0] if 'acc_type' in acc_list.columns else acc_list['trd_env'][0]
            
            # 查询账户资金
            ret, data = trade_ctx.accinfo_query(trd_env=trade_env)
            
            if ret != ft.RET_OK:
                self.logger.error(f"查询账户资金失败: {data}")
                return None
            
            # 添加账户ID和账户类型到数据中
            data['acc_id'] = [acc_id]
            data['acc_type'] = [acc_type]
            
            # 处理货币字段，如果为N/A则使用默认值
            if 'currency' in data.columns and str(data['currency'].iloc[0]) == 'N/A':
                # 根据市场类型设置默认货币
                if 'HK' in str(acc_type).upper():
                    data['currency'] = ['HKD']
                elif 'US' in str(acc_type).upper():
                    data['currency'] = ['USD']
                elif 'CN' in str(acc_type).upper():
                    data['currency'] = ['CNY']
                else:
                    data['currency'] = ['HKD']
            
            return data
        except Exception as e:
            self.logger.error(f"获取账户信息时出错: {e}")
            return None
    
    def _risk_check(self, stock_code, direction, quantity, price):
        """风险控制检查
        
        Args:
            stock_code: 股票代码
            direction: 交易方向
            quantity: 数量
            price: 价格
            
        Returns:
            bool: 是否通过风险控制检查
        """
        # 如果没有设置风险控制，直接通过
        if not self.risk_control:
            return True
        
        try:
            # 获取行情上下文
            quote_ctx = self.connection.get_quote_ctx()
            if not quote_ctx:
                self.logger.error("获取行情上下文失败，无法进行风险控制检查")
                return False
            
            # 如果是市价单，获取当前价格
            if price is None or price == 0:
                ret, data = quote_ctx.get_market_snapshot([stock_code])
                if ret != ft.RET_OK:
                    self.logger.error(f"获取市场快照失败: {data}")
                    return False
                
                price = data['last_price'][0]
            
            # 计算订单金额
            order_value = price * quantity
            
            # 检查单笔订单金额限制
            max_single_order_value = self.risk_control.get("max_single_order_value", float('inf'))
            if order_value > max_single_order_value:
                self.logger.warning(f"订单金额 {order_value} 超过单笔订单限制 {max_single_order_value}")
                
                # 发送通知
                self.notification.send_notification(
                    title="风险控制提醒",
                    message=f"股票 {stock_code} {direction} 订单金额 {order_value} 超过单笔订单限制 {max_single_order_value}",
                    level="WARNING"
                )
                
                return False
            
            # 如果是买入，检查账户资金
            if direction == "BUY":
                # 获取账户信息
                account_info = self.get_account_info()
                if not account_info:
                    return False
                
                # 检查可用资金
                cash = account_info['cash'][0]
                if order_value > cash:
                    self.logger.warning(f"订单金额 {order_value} 超过可用资金 {cash}")
                    
                    # 发送通知
                    self.notification.send_notification(
                        title="风险控制提醒",
                        message=f"股票 {stock_code} 买入订单金额 {order_value} 超过可用资金 {cash}",
                        level="WARNING"
                    )
                    
                    return False
                
                # 检查持仓限制
                max_position_value = self.risk_control.get("max_position_value", float('inf'))
                
                # 获取当前持仓
                position_data = self.get_position()
                if position_data is not None and len(position_data) > 0:
                    current_position_value = position_data['market_val'].sum()
                    
                    # 计算买入后的总持仓价值
                    new_position_value = current_position_value + order_value
                    
                    if new_position_value > max_position_value:
                        self.logger.warning(f"买入后持仓价值 {new_position_value} 超过最大持仓限制 {max_position_value}")
                        
                        # 发送通知
                        self.notification.send_notification(
                            title="风险控制提醒",
                            message=f"股票 {stock_code} 买入后持仓价值 {new_position_value} 超过最大持仓限制 {max_position_value}",
                            level="WARNING"
                        )
                        
                        return False
            
            return True
        except Exception as e:
            self.logger.error(f"风险控制检查时出错: {e}")
            return False