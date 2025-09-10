#!/usr/bin/env python3
"""
杰哥自动化交易系统 - 快速邮件测试
只需将下面的密码替换为您的QQ邮箱授权码即可测试
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# QQ邮箱配置 - 请修改这里
QQ_EMAIL = "61407619@qq.com"
QQ_AUTH_CODE = "请在这里填写您的QQ邮箱授权码"  # 重要：不是邮箱密码！
RECIPIENT = "61407619@qq.com"

def test_qq_email():
    """测试QQ邮箱发送"""
    print("🧪 开始测试QQ邮箱SMTP...")
    
    if QQ_AUTH_CODE == "请在这里填写您的QQ邮箱授权码":
        print("❌ 请先替换QQ_AUTH_CODE为您的QQ邮箱授权码")
        print("📋 获取授权码步骤：")
        print("   1. 登录QQ邮箱网页版")
        print("   2. 设置 → 账户 → 开启SMTP服务")
        print("   3. 生成授权码")
        return False
    
    try:
        # 创建邮件
        msg = MIMEMultipart()
        msg['From'] = QQ_EMAIL
        msg['To'] = RECIPIENT
        msg['Subject'] = '杰哥自动化交易系统 - 测试邮件'
        
        body = f"""这是测试邮件！
        
如果您收到这封邮件，说明您的QQ邮箱配置完全正确。
        
测试时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
SMTP服务器：smtp.qq.com:587
        
接下来您可以将这个授权码填入 config.json 文件：
        
```json
"email": {{
    "enabled": true,
    "smtp_server": "smtp.qq.com",
    "smtp_port": 587,
    "username": "{QQ_EMAIL}",
    "password": "{QQ_AUTH_CODE}",
    "recipients": ["{RECIPIENT}"]
}}
```
        
祝交易顺利！
        
—— 杰哥自动化交易系统"""
        
        msg.attach(MIMEText(body, 'plain'))
        
        # 发送邮件
        server = smtplib.SMTP('smtp.qq.com', 587)
        server.starttls()
        server.login(QQ_EMAIL, QQ_AUTH_CODE)
        server.send_message(msg)
        server.quit()
        
        print("✅ 测试邮件发送成功！")
        print("📧 请检查您的邮箱确认收到测试邮件")
        return True
        
    except Exception as e:
        print(f"❌ 发送失败: {e}")
        print("💡 常见解决方法：")
        print("   - 确认使用的是授权码，不是邮箱密码")
        print("   - 检查邮箱是否开启SMTP服务")
        print("   - 确认网络连接正常")
        return False

if __name__ == "__main__":
    test_qq_email()