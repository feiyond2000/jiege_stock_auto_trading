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
        if self.connected:
            self.logger.info("已经连接到富途API")
            return True
        
        # 尝试连接
        for attempt in range(self.retry_count):
            try:
                self.logger.info(f"尝试连接富途API (尝试 {attempt+1}/{self.retry_count})...")
                
                # 创建行情上下文
                if self.quote_ctx is None:
                    # 替换现有的连接检查逻辑
                    try:
                        self.quote_ctx = ft.OpenQuoteContext(host=self.host, port=self.port)
                        # 简单的连接测试而不是状态检查
                        ret, data = self.quote_ctx.get_market_snapshot(['HK.00700'])
                        if ret == ft.RET_OK:
                            self.logger.info("富途API连接成功")
                            self.connected = True
                            return True
                        else:
                            self.logger.error(f"连接测试失败: {data}")
                    except Exception as e:
                        self.logger.error(f"连接富途API失败: {e}")
                
                # 检查连接状态
                ret, data = self.quote_ctx.get_global_state()
                if ret != ft.RET_OK:
                    self.logger.error(f"获取全局状态失败: {data}")
                    time.sleep(1)
                    continue
                
                # 检查FutuOpenD状态
                if data['quote_ctx_connected'][0] != 1 or data['trade_ctx_connected'][0] != 1:
                    self.logger.warning("FutuOpenD未完全连接，等待重试...")
                    time.sleep(2)
                    continue
                
                self.logger.info("富途API连接成功")
                self.connected = True
                return True
                
            except Exception as e:
                self.logger.error(f"连接富途API失败: {e}")
                if self.quote_ctx:
                    self.quote_ctx.close()
                    self.quote_ctx = None
                time.sleep(2)
        
        self.logger.error(f"连接富途API失败，已尝试 {self.retry_count} 次")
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
        if not self.connected:
            self.connect()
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
            self.connect()
        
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
            return False
        
        try:
            ret, data = self.quote_ctx.get_global_state()
            if ret != ft.RET_OK:
                self.logger.warning(f"连接状态检查失败: {data}")
                return False
            
            # 检查响应数据格式，增加容错处理
            if not isinstance(data, dict):
                self.logger.warning("API响应格式异常")
                return False
                
            # 安全地检查连接状态
            quote_connected = data.get('quote_ctx_connected')
            if quote_connected is None or (isinstance(quote_connected, (list, tuple)) and len(quote_connected) > 0 and quote_connected[0] != 1):
                self.logger.warning("行情上下文连接异常")
                return False
            
            return True
        except Exception as e:
            self.logger.error(f"检查连接状态时出错: {e}")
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