#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试邮件UTF-8编码支持
"""

import sys
import os
import logging

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.notification import NotificationManager
import json

def test_email_utf8():
    """测试邮件UTF-8编码"""
    
    # 设置日志
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # 加载配置
    config_path = "config.json"
    if not os.path.exists(config_path):
        print("请先创建config.json配置文件")
        return
    
    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    # 创建通知管理器
    notification = NotificationManager(config.get('notification', {}))
    
    # 测试包含中文字符的通知
    test_title = "测试通知 - 杰哥自动化交易系统"
    test_message = """
    这是测试邮件，包含中文字符：
    - 系统名称：杰哥自动化交易系统
    - 测试内容：UTF-8编码支持
    - 特殊字符：中文测试 123 !@#
    """
    
    print(f"测试标题: {test_title}")
    print(f"测试内容: {test_message}")
    
    try:
        notification._email_notify(test_title, test_message, "INFO")
        print("邮件发送成功！")
    except Exception as e:
        print(f"邮件发送失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_email_utf8()