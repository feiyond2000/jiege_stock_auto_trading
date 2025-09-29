#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试邮件编码问题
"""

import sys
import os
import logging

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header

def debug_email():
    """调试邮件编码问题"""
    
    # 加载配置
    config_path = "config.json"
    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    email_config = config.get('notification', {}).get('email', {})
    
    # 获取配置
    username = email_config.get('username')
    recipients = email_config.get('recipients', [])
    
    print(f"用户名: {repr(username)}")
    print(f"收件人: {recipients}")
    
    # 测试字符串
    test_title = "测试通知"
    test_message = "测试内容"
    
    try:
        # 创建邮件内容
        msg = MIMEMultipart()
        msg["From"] = username
        msg["To"] = ", ".join(recipients)
        msg["Subject"] = Header(test_title, 'utf-8')
        
        body = "测试邮件"
        text_part = MIMEText(body, "plain", "utf-8")
        msg.attach(text_part)
        
        print("邮件创建成功")
        
    except Exception as e:
        print(f"错误: {e}")

if __name__ == "__main__":
    debug_email()