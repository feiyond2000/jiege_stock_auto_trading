#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
富途API连接模块

负责与富途OpenAPI建立连接并管理连接状态。
"""

import time
import logging
from datetime import datetime

# 导入富途API
import futu as ft


class FutuConnection:
    """富途API连接管理类"""

    class FutuQuoteHandler(ft.SysNotifyHandlerBase):
        def __init__(self, connection_instance):
            super().__init__()
            self.connection_instance = connection_instance

        def on_recv_rsp(self, rsp_str):
            ret_code, data = super(FutuQuoteHandler, self).on_recv_rsp(rsp_str)
            if ret_code != ft.RET_OK:
                self.connection_instance.logger.error(f"SysNotifyTest: error, msg: {data}")
                return ft.RET_ERROR, data

            notify_type, sub_type, msg = data
            self.connection_instance.logger.debug(f"收到系统通知: {notify_type}, {sub_type}, {msg}")  # 新增调试日志
            if notify_type == ft.SysNotifyType.CONN_STATUS:
                qot_connected = msg.get('qot_logined', False)
                self.connection_instance.logger.info(f"行情连接状态变化: {qot_connected} (类型: {type(qot_connected)})")  # 增强状态日志
                # 仅当状态明确为False时才标记断开
                if qot_connected is False:
                    self.connection_instance.logger.warning(f"行情上下文连接断开: {msg}. connected = False")
                    self.connection_instance.logger.debug(f"self.connected 从 {self.connection_instance.connected} 变为 False (FutuQuoteHandler.on_recv_rsp)")
                    self.connection_instance.connected = False
                elif qot_connected is True:
                    self.connection_instance.logger.info(f"行情上下文连接恢复: {msg}. connected = True")
                    self.connection_instance.logger.debug(f"self.connected 从 {self.connection_instance.connected} 变为 True (FutuQuoteHandler.on_recv_rsp)")
                    self.connection_instance.connected = True
            return ft.RET_OK, data

    def __init__(self, host="127.0.0.1", port=11111, timeout=15, retry_count=3, logger=None):
        """初始化富途API连接
        
        Args:
            host: FutuOpenD主机地址
            port: FutuOpenD端口
            timeout: 连接超时时间(秒)
            retry_count: 重试次数
            logger: 日志记录器
        """
        self.host = host
        self.port = port
        self.timeout = timeout
        self.retry_count = retry_count
        self.logger = logger or logging.getLogger("futu_trader")
        
        # 行情和交易上下文
        self.quote_ctx = None
        self.trade_ctx = None
        
        # 连接状态
        self.connected = False
        self.logger.debug(f"self.connected 初始化为 False (FutuConnection.__init__)")
    
    def is_connected(self):
        """检查是否已连接
        
        Returns:
            bool: 是否已连接
        """
        return self.connected
    
    def connect(self):
        """连接富途API
        
        Returns:
            bool: 连接是否成功
        """
        if self.connected and self.quote_ctx and self.check_connection():
            self.logger.info("富途API已连接且行情上下文可用")
            return True
        
        # 尝试连接
        for attempt in range(self.retry_count):
            try:
                self.logger.info(f"尝试连接富途API (尝试 {attempt+1}/{self.retry_count})...")

                # 每次重试都重新创建行情上下文
                if self.quote_ctx:
                    self.quote_ctx.close()
                    self.quote_ctx = None
                
                # 创建行情上下文
                self.quote_ctx = ft.OpenQuoteContext(host=self.host, port=self.port)
                self.quote_ctx.set_handler(self.FutuQuoteHandler(self))
                time.sleep(0.5)
                
                # 检查连接状态
                ret, data = self.quote_ctx.get_global_state()
                if ret == ft.RET_OK:
                    qot_logined_state = data.get('qot_logined')
                    self.logger.info(f"FutuOpenD全局状态: qot_logined={qot_logined_state} (类型: {type(qot_logined_state)})")
                    # 同时支持布尔值和字符串类型的True判断
                    if str(qot_logined_state).lower() == 'true':
                        self.logger.info("富途API连接成功，设置connected为True并返回")
                        self.logger.debug(f"self.connected 从 {self.connected} 变为 True (connect)")
                        self.connected = True
                        return True
                
                # 重试逻辑
                self.logger.warning("连接失败，等待重试...")
                # 指数退避重试
                time.sleep(2 ** attempt)
            except Exception as e:
                self.logger.error(f"连接失败: {e}")
                if self.quote_ctx:
                    self.quote_ctx.close()
                    self.quote_ctx = None
                self.logger.debug(f"self.connected 从 {self.connected} 变为 False (connect except)")
                self.connected = False # 确保在异常情况下也更新连接状态
                time.sleep(2)
        
        self.logger.error("多次尝试后连接失败")
        self.logger.debug(f"self.connected 从 {self.connected} 变为 False (connect end)")
        self.connected = False
        return False
    
    def disconnect(self):
        """断开富途API连接
        
        Returns:
            bool: 断开连接是否成功
        """
        try:
            if self.quote_ctx:
                self.logger.info("关闭行情上下文...")
                self.quote_ctx.close()
                self.quote_ctx = None
            
            if self.trade_ctx:
                self.logger.info("关闭交易上下文...")
                self.trade_ctx.close()
                self.trade_ctx = None
            
            self.logger.debug(f"self.connected 从 {self.connected} 变为 False (disconnect)")
            self.connected = False
            self.logger.info("富途API连接已断开")
            return True
        except Exception as e:
            self.logger.error(f"断开富途API连接失败: {e}")
            return False
    
    def get_quote_ctx(self):
        """获取行情上下文

        Returns:
            ft.OpenQuoteContext: 行情上下文对象
        """
        if not self.connected or not self.quote_ctx or not self.check_connection():
            if not self.connect():
                return None
        return self.quote_ctx
    
    def get_trade_ctx(self, trade_env=ft.TrdEnv.SIMULATE, market=ft.Market.HK):
        """获取交易上下文
        
        Args:
            trade_env: 交易环境，SIMULATE为模拟环境，REAL为真实环境
            market: 交易市场，如港股、美股等
            
        Returns:
            ft.OpenHKTradeContext: 港股交易上下文对象
        """
        if not self.connected:
            if not self.connect():
                return None
        
        if not self.connected:
            self.logger.error("连接失败，无法获取交易上下文")
            return None
        
        if self.trade_ctx is None:
            try:
                self.logger.info(f"创建交易上下文 (环境: {trade_env}, 市场: {market})...")
                # 根据市场选择对应的交易上下文
                if market == ft.Market.HK:
                    self.trade_ctx = ft.OpenHKTradeContext(host=self.host, port=self.port)
                elif market == ft.Market.US:
                    self.trade_ctx = ft.OpenUSTradeContext(host=self.host, port=self.port)
                elif market == ft.Market.SG:
                    self.trade_ctx = ft.OpenSecTradeContext(host=self.host, port=self.port)
                else:
                    self.logger.error(f"不支持的市场类型: {market}")
                    return None
                
                # 检查交易上下文是否连接成功
                ret, data = self.trade_ctx.get_acc_list()
                if ret != ft.RET_OK:
                    self.logger.error(f"获取账户列表失败: {data}")
                    self.trade_ctx.close()
                    self.trade_ctx = None
                    return None
                
                self.logger.info(f"交易上下文创建成功，可用账户: {data}")
            except Exception as e:
                self.logger.error(f"创建交易上下文失败: {e}")
                if self.trade_ctx:
                    self.trade_ctx.close()
                    self.trade_ctx = None
                return None
        
        return self.trade_ctx
    
    def check_connection(self):
        """检查连接状态
        
        Returns:
            bool: 连接是否正常
        """
        if not self.connected or not self.quote_ctx:
            self.logger.debug(f"check_connection: self.connected={self.connected}, self.quote_ctx={self.quote_ctx}. 返回 False")
            return False
        try:
            ret, data = self.quote_ctx.get_global_state()
            if ret == ft.RET_OK:
                qot_logined_state = data.get('qot_logined')
                trade_logined_state = data.get('trd_logined')

                self.logger.info(f"FutuOpenD全局状态: qot_logined={qot_logined_state}, trd_logined={trade_logined_state}")
                if str(qot_logined_state).lower() == 'true':
                    self.logger.info("富途API连接成功")
                    self.logger.debug(f"self.connected 从 {self.connected} 变为 True (check_connection)")
                    self.connected = True
                    return True # Successfully connected, exit connect()
                else:
                    self.logger.warning(f"连接状态检查失败: FutuOpenD行情登录状态未连接: {data}")
                    self.logger.debug(f"self.connected 从 {self.connected} 变为 False (check_connection - qot_logined_state false)")
                    self.connected = False
                    return False
            else:
                self.logger.warning(f"连接状态检查失败: 获取全局状态失败: {data}")
                self.logger.debug(f"self.connected 从 {self.connected} 变为 False (check_connection - get_global_state failed)")
                self.connected = False
                return False
        except Exception as e:
            self.logger.warning(f"连接状态检查失败: {e}")
            self.logger.debug(f"self.connected 从 {self.connected} 变为 False (check_connection except)")
            self.connected = False
            return False
    
    def reconnect(self):
        """重新连接富途API
        
        Returns:
            bool: 重连是否成功
        """
        self.logger.info("尝试重新连接富途API...")
        self.disconnect()
        time.sleep(1)
        return self.connect()