#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
日志工具模块

提供日志记录功能，支持控制台和文件输出。
"""

import logging
import os
from logging.handlers import RotatingFileHandler
from colorama import init, Fore, Style

# 初始化colorama
init(autoreset=True)


class ColoredFormatter(logging.Formatter):
    """自定义彩色日志格式化器"""
    
    COLORS = {
        'DEBUG': Fore.CYAN,
        'INFO': Fore.GREEN,
        'WARNING': Fore.YELLOW,
        'ERROR': Fore.RED,
        'CRITICAL': Fore.RED + Style.BRIGHT
    }
    
    def format(self, record):
        levelname = record.levelname
        if levelname in self.COLORS:
            record.levelname = f"{self.COLORS[levelname]}{levelname}{Style.RESET_ALL}"
            record.msg = f"{self.COLORS[levelname]}{record.msg}{Style.RESET_ALL}"
        return super().format(record)


def setup_logger(name_or_config="futu_trader", level=logging.INFO, log_file=None):
    """设置日志记录器
    
    Args:
        name_or_config: 日志记录器名称或配置字典
        level: 日志级别（当name_or_config为字符串时使用）
        log_file: 日志文件路径（当name_or_config为字符串时使用）
        
    Returns:
        logging.Logger: 配置好的日志记录器
    """
    # 处理不同的调用方式
    if isinstance(name_or_config, dict):
        # 新的配置字典方式
        config = name_or_config
        name = "futu_trader"
        log_level = getattr(logging, config.get("level", "INFO"))
        log_file = config.get("file", "futu_trader.log")
        max_size = config.get("max_size", 10 * 1024 * 1024)  # 默认10MB
        backup_count = config.get("backup_count", 5)
    else:
        # 旧的参数方式
        name = name_or_config
        log_level = level
        log_file = log_file or "futu_trader.log"
        max_size = 10 * 1024 * 1024  # 默认10MB
        backup_count = 5
    
    # 创建日志记录器
    logger = logging.getLogger(name)
    logger.setLevel(log_level)
    
    # 清除已有的处理器
    if logger.handlers:
        logger.handlers.clear()
    
    # 创建控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    
    # 设置控制台格式
    console_format = "%(asctime)s - %(levelname)s - %(message)s"
    console_formatter = ColoredFormatter(console_format, datefmt="%Y-%m-%d %H:%M:%S")
    console_handler.setFormatter(console_formatter)
    
    # 添加控制台处理器
    logger.addHandler(console_handler)
    
    # 创建文件处理器
    try:
        # 确保日志目录存在
        log_dir = os.path.dirname(log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)
            
        file_handler = RotatingFileHandler(
            log_file, 
            maxBytes=max_size, 
            backupCount=backup_count,
            encoding='utf-8'
        )
        file_handler.setLevel(log_level)
        
        # 设置文件格式
        file_format = "%(asctime)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s"
        file_formatter = logging.Formatter(file_format, datefmt="%Y-%m-%d %H:%M:%S")
        file_handler.setFormatter(file_formatter)
        
        # 添加文件处理器
        logger.addHandler(file_handler)
    except Exception as e:
        logger.error(f"设置日志文件失败: {e}")
    
    return logger