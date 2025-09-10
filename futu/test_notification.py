#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试邮件通知功能
"""

import sys
import os
import json
import logging

# 添加项目路径
sys.path.insert(0, '/Users/pengwujie/code/futu')

from utils.notification import NotificationManager

# 设置日志
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def test_notification():
    """测试通知功能"""
    print("=== 杰哥自动化交易系统 - 通知功能测试 ===")
    
    # 加载配置
    config_path = '/Users/pengwujie/code/futu/config.json'
    if not os.path.exists(config_path):
        print(f"配置文件不存在: {config_path}")
        return
    
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        # 获取通知配置
        notification_config = config.get('notification', {})
        email_config = notification_config.get('email', {})
        
        print("当前邮件配置:")
        print(f"  启用状态: {email_config.get('enabled', False)}")
        print(f"  SMTP服务器: {email_config.get('smtp_server', '未设置')}")
        print(f"  端口: {email_config.get('smtp_port', '未设置')}")
        print(f"  用户名: {email_config.get('username', '未设置')}")
        print(f"  收件人: {email_config.get('recipients', [])}")
        
        # 创建通知管理器
        logger = logging.getLogger('test_notification')
        nm = NotificationManager(notification_config, logger)
        
        print("\n测试控制台通知...")
        nm.send_notification('测试通知', '这是来自杰哥自动化交易系统的测试消息', 'INFO')
        
        print("\n测试邮件通知...")
        if email_config.get('enabled', False):
            nm.send_notification(
                '邮件测试 - 杰哥自动化交易系统',
                '这是一封测试邮件，如果您收到此邮件，说明邮件通知功能正常工作！\n\n系统状态：\n- 股票价格监控：正常\n- 提醒功能：正常\n- 邮件通知：正常',
                'INFO'
            )
            print("邮件通知已发送，请检查您的邮箱")
        else:
            print("邮件通知未启用，跳过邮件测试")
            
        print("\n=== 测试完成 ===")
        
    except Exception as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_notification()