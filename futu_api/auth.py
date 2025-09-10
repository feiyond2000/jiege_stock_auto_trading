#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
富途API认证模块

负责处理富途API的账户认证和权限验证。
"""

import logging
import futu as ft


class FutuAuth:
    """富途API认证类"""
    
    def __init__(self, connection, logger=None):
        """初始化认证模块
        
        Args:
            connection: FutuConnection实例
            logger: 日志记录器
        """
        self.connection = connection
        self.logger = logger or logging.getLogger("futu_trader")
        self.account_info = None
    
    def check_quote_permission(self, stock_code):
        """检查行情权限
        
        Args:
            stock_code: 股票代码
            
        Returns:
            bool: 是否有权限
        """
        if not self.connection.connected:
            self.logger.error("未连接到富途API，无法检查行情权限")
            return False
        
        quote_ctx = self.connection.get_quote_ctx()
        if not quote_ctx:
            return False
        
        try:
            ret, data = quote_ctx.query_subscription()
            if ret != ft.RET_OK:
                self.logger.error(f"查询订阅信息失败: {data}")
                return False
            
            # 检查是否已订阅该股票
            is_subscribed = False
            for sub_type, sub_stocks in data.items():
                if stock_code in sub_stocks:
                    is_subscribed = True
                    break
            
            if not is_subscribed:
                # 尝试订阅该股票的基本行情
                ret, data = quote_ctx.subscribe([stock_code], [ft.SubType.QUOTE])
                if ret != ft.RET_OK:
                    self.logger.error(f"订阅股票 {stock_code} 行情失败: {data}")
                    return False
                self.logger.info(f"成功订阅股票 {stock_code} 行情")
            
            return True
        except Exception as e:
            self.logger.error(f"检查行情权限时出错: {e}")
            return False
    
    def get_account_info(self, trade_env=ft.TrdEnv.SIMULATE, refresh=False):
        """获取账户信息
        
        Args:
            trade_env: 交易环境
            refresh: 是否强制刷新
            
        Returns:
            dict: 账户信息
        """
        if self.account_info is not None and not refresh:
            return self.account_info
        
        trade_ctx = self.connection.get_trade_ctx(trade_env=trade_env)
        if not trade_ctx:
            self.logger.error("获取交易上下文失败，无法获取账户信息")
            return None
        
        try:
            # 获取账户列表
            ret, data = trade_ctx.get_acc_list()
            if ret != ft.RET_OK:
                self.logger.error(f"获取账户列表失败: {data}")
                return None
            
            if len(data) == 0:
                self.logger.error("没有可用的交易账户")
                return None
            
            # 选择第一个账户
            acc_id = data['acc_id'][0]
            trd_env = data['trd_env'][0]
            
            # 设置交易账户
            ret, data = trade_ctx.set_acc_id(trd_env=trd_env, acc_id=acc_id)
            if ret != ft.RET_OK:
                self.logger.error(f"设置交易账户失败: {data}")
                return None
            
            # 获取账户资金
            ret, data = trade_ctx.accinfo_query(trd_env=trd_env, acc_id=acc_id)
            if ret != ft.RET_OK:
                self.logger.error(f"查询账户资金失败: {data}")
                return None
            
            self.account_info = {
                'acc_id': acc_id,
                'trd_env': trd_env,
                'power': data['power'][0],  # 购买力
                'total_assets': data['total_assets'][0],  # 总资产
                'cash': data['cash'][0],  # 现金
                'market_val': data['market_val'][0]  # 市值
            }
            
            self.logger.info(f"获取账户信息成功: {self.account_info}")
            return self.account_info
        except Exception as e:
            self.logger.error(f"获取账户信息时出错: {e}")
            return None
    
    def check_trade_permission(self, trade_env=ft.TrdEnv.SIMULATE):
        """检查交易权限
        
        Args:
            trade_env: 交易环境
            
        Returns:
            bool: 是否有交易权限
        """
        account_info = self.get_account_info(trade_env=trade_env)
        if not account_info:
            return False
        
        # 检查账户状态
        trade_ctx = self.connection.get_trade_ctx(trade_env=trade_env)
        if not trade_ctx:
            return False
        
        try:
            # 尝试获取持仓来验证交易权限
            ret, data = trade_ctx.position_list_query(
                trd_env=account_info['trd_env'],
                acc_id=account_info['acc_id']
            )
            
            if ret != ft.RET_OK:
                self.logger.error(f"查询持仓失败: {data}")
                return False
            
            return True
        except Exception as e:
            self.logger.error(f"检查交易权限时出错: {e}")
            return False