#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
富途证券自动化交易系统主程序

这个程序是富途证券自动化交易系统的入口点，负责初始化各个模块并启动系统。
"""

import json
import os
import sys
import time
import signal
import logging
from logging.handlers import RotatingFileHandler

# 导入自定义模块
from futu_api.connection import FutuConnection
from market_monitor.stock_monitor import StockMonitor
from trading.strategy import StrategyManager
from trading.order import OrderManager # 导入 OrderManager
from utils.logger import setup_logger
from utils.notification import NotificationManager


class FutuTrader:
    """富途证券自动化交易系统主类"""
    
    def __init__(self, config_path="config.json"):
        """初始化交易系统
        
        Args:
            config_path: 配置文件路径
        """
        self.running = False
        self.config = self._load_config(config_path)
        self.logger = setup_logger(self.config["logging"])
        self.logger.info("富途证券自动化交易系统启动中...")
        
        # 初始化API连接
        self.connection = FutuConnection(
            host=self.config["api"]["host"],
            port=self.config["api"]["port"],
            timeout=self.config["api"]["timeout"],
            retry_count=self.config["api"]["retry_count"],
            logger=self.logger
        )
        
        # 初始化通知管理器
        self.notification = NotificationManager(
            config=self.config["notification"],
            logger=self.logger
        )
        
        # 初始化订单管理器
        self.order_manager = OrderManager( # 初始化 OrderManager
            connection=self.connection,
            config=self.config["trading"],
            notification=self.notification,
            logger=self.logger
        )

        # 初始化股票监控器
        self.monitor = StockMonitor(
            connection=self.connection,
            config=self.config["monitor"],
            notification=self.notification,
            logger=self.logger
        )
        
        # 初始化交易策略管理器
        self.strategy_manager = StrategyManager(
            connection=self.connection,
            order_manager=self.order_manager, # 传递 order_manager 实例
            config=self.config["trading"],
            notification=self.notification,
            logger=self.logger
        )
        
        # 设置信号处理
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _load_config(self, config_path):
        """加载配置文件
        
        Args:
            config_path: 配置文件路径
            
        Returns:
            dict: 配置信息
        """
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"加载配置文件失败: {e}")
            sys.exit(1)
    
    def _signal_handler(self, signum, frame):
        """处理终止信号"""
        self.logger.info(f"接收到信号 {signum}，准备关闭系统...")
        self.stop()
    
    def start(self):
        """启动交易系统"""
        try:
            self.logger.info("正在连接富途API...")
            if not self.connection.connect():
                self.logger.error("连接富途API失败，系统退出")
                return False
            
            self.logger.info("启动股票监控...")
            self.monitor.start()
            
            self.logger.info("启动交易策略管理器...")
            self.strategy_manager.run_strategies() # 将 start() 改为 run_strategies()
            
            self.running = True
            self.logger.info("富途证券自动化交易系统已启动")
            
            # 主循环
            while self.running:
                time.sleep(1)
                
            return True
        except Exception as e:
            self.logger.error(f"系统启动失败: {e}")
            self.stop()
            return False
    
    def stop(self):
        """停止交易系统"""
        self.running = False
        
        if hasattr(self, 'strategy_manager'):
            self.logger.info("停止交易策略管理器...")
            self.strategy_manager.stop_strategies() # 将 stop() 改为 stop_strategies()
        
        if hasattr(self, 'monitor'):
            self.logger.info("停止股票监控...")
            self.monitor.stop()
        
        if hasattr(self, 'connection'):
            self.logger.info("断开富途API连接...")
            self.connection.disconnect()
        
        self.logger.info("富途证券自动化交易系统已停止")


def main():
    """主函数"""
    trader = FutuTrader()
    trader.start()


if __name__ == "__main__":
    main()