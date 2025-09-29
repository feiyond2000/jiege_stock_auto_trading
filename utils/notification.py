#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
通知工具模块

提供多种通知方式，包括控制台、邮件等。
"""

import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from notifypy import Notify
import time
import json
import os

# 桌面通知支持
try:
    from plyer import notification as desktop_notification
    DESKTOP_NOTIFY_AVAILABLE = True
except ImportError:
    DESKTOP_NOTIFY_AVAILABLE = False

# 邮件支持
try:
    import smtplib
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
    from email.header import Header
    EMAIL_AVAILABLE = True
except ImportError:
    EMAIL_AVAILABLE = False


class NotificationManager:
    """通知管理器，处理各种类型的通知"""
    
    def __init__(self, config, logger=None):
        """初始化通知管理器
        
        Args:
            config: 通知配置
            logger: 日志记录器
        """
        self.config = config
        self.logger = logger or logging.getLogger("futu_trader")
        self.notification_methods = []
        
        # 初始化通知方法
        self._init_notification_methods()
    
    def _init_notification_methods(self):
        """初始化通知方法"""
        # 控制台通知总是启用
        self.notification_methods.append(self._console_notify)
        
        # 邮件通知
        if self.config.get("email", {}).get("enabled", False):
            self.notification_methods.append(self._email_notify)
        
        # 桌面通知
        self.notification_methods.append(self._desktop_notify)
    
    def send_notification(self, title, message, level="INFO"):
        """发送通知
        
        Args:
            title: 通知标题
            message: 通知内容
            level: 通知级别 (INFO, WARNING, ERROR)
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # 确保标题中的中文字符正确编码
        formatted_title = f"{title} [{timestamp}]"
        
        for method in self.notification_methods:
            try:
                method(formatted_title, message, level)
            except Exception as e:
                self.logger.error(f"发送通知失败: {e}")
    
    def _console_notify(self, title, message, level):
        """控制台通知
        
        Args:
            title: 通知标题
            message: 通知内容
            level: 通知级别
        """
        log_method = getattr(self.logger, level.lower(), self.logger.info)
        log_method(f"{title}: {message}")
    
    def _email_notify(self, title, message, level):
        """邮件通知
        
        Args:
            title: 通知标题
            message: 通知内容
            level: 通知级别
        """
        email_config = self.config.get("email", {})
        
        if not email_config.get("enabled", False):
            return
        
        # 验证必要配置
        required_fields = ["smtp_server", "username", "password", "recipients"]
        for field in required_fields:
            if not email_config.get(field):
                self.logger.warning(f"邮件配置缺少必要字段: {field}")
                return
        
        # 检查收件人列表
        recipients = email_config.get("recipients", [])
        if not recipients:
            self.logger.warning("邮件收件人列表为空")
            return
        
        max_retries = 2
        retry_delay = 1
        
        for attempt in range(max_retries + 1):
            try:
                smtp_server = email_config.get("smtp_server")
                smtp_port = email_config.get("smtp_port", 587)
                username = email_config.get("username")
                password = email_config.get("password")
                
                self.logger.debug(f"尝试连接SMTP服务器: {smtp_server}:{smtp_port}")
                
                # 验证邮箱地址格式
                if not username.endswith(('@qq.com', '@163.com', '@gmail.com', '@outlook.com')):
                    self.logger.warning(f"邮箱地址格式可能不正确: {username}")
                
                # 根据端口选择连接方式
                if smtp_server == "smtp.qq.com":
                    # QQ邮箱特殊处理
                    if smtp_port == 465:
                        server = smtplib.SMTP_SSL(smtp_server, smtp_port, timeout=30)
                    else:
                        server = smtplib.SMTP(smtp_server, smtp_port, timeout=30)
                        server.starttls()
                else:
                    # 其他邮箱的标准处理
                    if smtp_port == 465:
                        server = smtplib.SMTP_SSL(smtp_server, smtp_port, timeout=30)
                    else:
                        server = smtplib.SMTP(smtp_server, smtp_port, timeout=30)
                        if smtp_port in [587, 25]:
                            server.starttls()
                
                # 登录并发送
                self.logger.debug("尝试登录SMTP服务器")
                server.login(username, password)
                
                # 创建邮件
                msg = MIMEMultipart()
                msg["From"] = username
                msg["To"] = ", ".join(recipients)
                msg["Subject"] = Header(title, 'utf-8')
                
                # 添加正文 - 使用UTF-8编码
                body = f"""{message}

---
Automated Trading System
Sent at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Configuration Notes:
- If you receive this email, SMTP configuration is correct
- If you received this after previous failures, check network connection
- If failures persist, verify email authorization code
"""
                msg.attach(MIMEText(body, "plain", "utf-8"))
                
                # 发送邮件
                server.send_message(msg)
                server.quit()
                
                self.logger.info(f"邮件通知已发送: {title}")
                return  # 成功发送后退出
                
            except smtplib.SMTPAuthenticationError as e:
                self.logger.error(f"邮件认证失败，请检查用户名和授权码: {e}")
                self.logger.error("QQ邮箱请使用授权码而非邮箱密码")
                return  # 认证失败不重试
            except smtplib.SMTPResponseException as e:
                error_msg = f"SMTP服务器响应错误: {e.smtp_code} {e.smtp_error.decode('utf-8', errors='ignore') if isinstance(e.smtp_error, bytes) else e.smtp_error}"
                if e.smtp_code == 502:
                    self.logger.error(f"{error_msg}")
                    self.logger.error("可能原因：1) 邮箱未开启SMTP服务 2) 授权码错误 3) 邮箱地址格式错误")
                else:
                    self.logger.error(f"{error_msg}")
                return  # SMTP响应错误不重试
            except (smtplib.SMTPConnectError, smtplib.SMTPServerDisconnected) as e:
                if attempt < max_retries:
                    self.logger.warning(f"SMTP连接失败，{retry_delay}秒后重试({attempt+1}/{max_retries}): {e}")
                    time.sleep(retry_delay)
                    retry_delay *= 2  # 指数退避
                else:
                    self.logger.error(f"SMTP连接最终失败: {e}")
                    self.logger.error("请检查：1) 网络连接 2) SMTP服务器地址和端口 3) 防火墙设置")
            except Exception as e:
                self.logger.error(f"发送邮件通知失败: {e}")
                self.logger.error("建议：检查邮箱配置或联系邮箱服务商")
                return  # 其他错误不重试
    
    def _desktop_notify(self, title, message, level):
        """桌面通知
        
        Args:
            title: 通知标题
            message: 通知内容
            level: 通知级别
        """
        try:
            notification = Notify()
            notification.title = title
            notification.message = message
            notification.send()
            self.logger.debug(f"桌面通知已发送: {title}")
        except Exception as e:
            self.logger.error(f"发送桌面通知失败: {e}")