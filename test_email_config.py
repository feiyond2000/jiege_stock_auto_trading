#!/usr/bin/env python3
"""
杰哥自动化交易系统 - 邮件配置测试脚本
用于验证QQ邮箱SMTP配置是否正确
"""

import smtplib
import json
import os
import sys
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_qq_mail_config():
    """测试QQ邮箱配置"""
    print("=" * 50)
    print("杰哥自动化交易系统 - 邮件配置测试")
    print("=" * 50)
    
    # 加载配置
    config_path = "config.json"
    if not os.path.exists(config_path):
        print("❌ 配置文件不存在: config.json")
        return False
    
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
    except Exception as e:
        print(f"❌ 加载配置文件失败: {e}")
        return False
    
    email_config = config.get("email", {})
    if not email_config.get("enabled", False):
        print("⚠️  邮件通知未启用")
        return False
    
    # 检查必要配置
    required_fields = ["smtp_server", "username", "password", "recipients"]
    missing_fields = []
    for field in required_fields:
        if not email_config.get(field):
            missing_fields.append(field)
    
    if missing_fields:
        print(f"❌ 缺少必要配置: {', '.join(missing_fields)}")
        return False
    
    # 获取配置
    smtp_server = email_config["smtp_server"]
    smtp_port = email_config.get("smtp_port", 587)
    username = email_config["username"]
    password = email_config["password"]
    recipients = email_config["recipients"]
    
    print(f"📧 邮箱配置:")
    print(f"   SMTP服务器: {smtp_server}:{smtp_port}")
    print(f"   用户名: {username}")
    print(f"   收件人: {recipients}")
    
    # 验证邮箱格式
    if not username.endswith('@qq.com'):
        print("⚠️  警告：用户名格式可能不正确，QQ邮箱应以@qq.com结尾")
    
    # 测试SMTP连接
    print("\n🔍 测试SMTP连接...")
    
    try:
        if smtp_server == "smtp.qq.com":
            if smtp_port == 465:
                print("   使用SSL连接 (端口465)")
                server = smtplib.SMTP_SSL(smtp_server, smtp_port, timeout=30)
            else:
                print("   使用STARTTLS连接 (端口587)")
                server = smtplib.SMTP(smtp_server, smtp_port, timeout=30)
                server.starttls()
        else:
            if smtp_port == 465:
                server = smtplib.SMTP_SSL(smtp_server, smtp_port, timeout=30)
            else:
                server = smtplib.SMTP(smtp_server, smtp_port, timeout=30)
                if smtp_port in [587, 25]:
                    server.starttls()
        
        print("   ✅ SMTP连接成功")
        
        # 测试登录
        print("   测试登录...")
        server.login(username, password)
        print("   ✅ 登录成功")
        
        # 发送测试邮件
        print("   发送测试邮件...")
        
        msg = MIMEMultipart()
        msg["From"] = username
        msg["To"] = ", ".join(recipients)
        msg["Subject"] = "杰哥自动化交易系统 - 邮件配置测试"
        
        body = f"""亲爱的用户，

这是杰哥自动化交易系统的邮件配置测试。

如果收到此邮件，说明您的邮箱配置完全正确！

系统信息：
- 测试时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- SMTP服务器：{smtp_server}:{smtp_port}
- 用户名：{username}

配置建议：
1. 请确保使用QQ邮箱的授权码，而不是邮箱密码
2. 推荐端口：587 (STARTTLS) 或 465 (SSL)
3. 如持续失败，请检查网络连接和防火墙设置

祝您交易顺利！
杰哥自动化交易系统"""
        
        msg.attach(MIMEText(body, "plain"))
        
        server.send_message(msg)
        server.quit()
        
        print("   ✅ 测试邮件发送成功！")
        print("\n🎉 邮件配置测试完成，请检查收件箱确认")
        return True
        
    except smtplib.SMTPAuthenticationError as e:
        print(f"   ❌ 认证失败: {e}")
        print("   💡 请确认：")
        print("      - 使用的是QQ邮箱授权码，不是邮箱密码")
        print("      - 授权码是否正确")
        return False
        
    except smtplib.SMTPResponseException as e:
        print(f"   ❌ SMTP响应错误: {e.smtp_code} {e.smtp_error}")
        if e.smtp_code == 502:
            print("   💡 可能原因：")
            print("      - 邮箱未开启SMTP服务")
            print("      - 授权码错误")
            print("      - 邮箱地址格式错误")
        return False
        
    except Exception as e:
        print(f"   ❌ 连接失败: {e}")
        print("   💡 建议：")
        print("      - 检查网络连接")
        print("      - 确认SMTP服务器地址和端口")
        print("      - 检查防火墙设置")
        return False

def print_qq_mail_guide():
    """打印QQ邮箱配置指南"""
    print("\n" + "=" * 50)
    print("QQ邮箱配置详细步骤")
    print("=" * 50)
    print("1. 登录QQ邮箱网页版 (mail.qq.com)")
    print("2. 点击右上角设置图标 → 设置")
    print("3. 选择 账户 → 找到 POP3/IMAP/SMTP/Exchange/CardDAV/CalDAV服务")
    print("4. 开启 SMTP服务")
    print("5. 生成授权码（重要：不是邮箱密码！）")
    print("6. 将授权码填入 config.json 的 password 字段")
    print("\n推荐配置：")
    print("   SMTP服务器: smtp.qq.com")
    print("   端口: 587 (STARTTLS) 或 465 (SSL)")
    print("   用户名: 完整QQ邮箱地址，如 123456@qq.com")

if __name__ == "__main__":
    print_qq_mail_guide()
    
    # 询问是否进行测试
    response = input("\n是否开始邮件配置测试？(y/n): ").strip().lower()
    if response == 'y':
        test_qq_mail_config()
    else:
        print("测试已取消")