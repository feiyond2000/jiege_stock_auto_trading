# QQ邮箱SMTP配置指南 - 杰哥自动化交易系统

## 📧 概述
本指南将帮助您配置QQ邮箱SMTP服务，用于接收系统通知和交易提醒。

## 🔑 步骤1：获取QQ邮箱授权码

### 1.1 登录QQ邮箱
- 访问 [mail.qq.com](https://mail.qq.com)
- 使用您的QQ账号登录

### 1.2 开启SMTP服务
1. 点击右上角的 **设置图标** → **设置**
2. 在左侧菜单选择 **账户**
3. 找到 **POP3/IMAP/SMTP/Exchange/CardDAV/CalDAV服务**
4. 点击 **开启** SMTP服务
5. 按照提示验证身份（可能需要手机验证）

### 1.3 生成授权码
1. 在SMTP服务设置页面，点击 **生成授权码**
2. 系统会发送短信验证码到您的手机
3. 输入验证码后，系统会显示16位的授权码
4. **重要**：请保存好这个授权码，它就是SMTP的密码

## ⚙️ 步骤2：配置config.json

### 2.1 打开配置文件
找到项目根目录下的 `config.json` 文件

### 2.2 修改邮件配置
将邮件配置部分修改为：

```json
{
  "email": {
    "enabled": true,
    "smtp_server": "smtp.qq.com",
    "smtp_port": 587,
    "username": "您的QQ邮箱地址",
    "password": "您的16位授权码",
    "recipients": ["接收通知的邮箱地址"],
    "level": "info"
  }
}
```

### 2.3 配置示例
```json
{
  "email": {
    "enabled": true,
    "smtp_server": "smtp.qq.com",
    "smtp_port": 587,
    "username": "61407619@qq.com",
    "password": "abcdefghijklmnop",  // 替换为您的16位授权码
    "recipients": ["61407619@qq.com"],
    "level": "info"
  }
}
```

## 🧪 步骤3：测试配置

### 3.1 使用快速测试脚本
运行快速测试脚本验证配置：

```bash
python3 quick_email_test.py
```

**注意**：您需要先编辑 `quick_email_test.py` 文件，将 `QQ_AUTH_CODE` 替换为您的实际授权码。

### 3.2 使用详细测试脚本
运行详细配置测试：

```bash
python3 test_email_config.py
```

### 3.3 系统测试
启动系统测试邮件功能：

```bash
python3 test_notification.py
```

## 🔧 常见问题解决

### 问题1：502 Invalid input
**错误信息**：`502 Invalid input from xxx.xxx.xxx.xxx to newxmesmtplogicsvrsza56-0.qq.com`

**解决方法**：
1. 确认邮箱已开启SMTP服务
2. 检查用户名格式（应为完整邮箱地址：xxx@qq.com）
3. 确认使用的是授权码，不是邮箱密码
4. 检查网络连接

### 问题2：认证失败
**错误信息**：`SMTPAuthenticationError`

**解决方法**：
1. 确认授权码正确（16位字符）
2. 检查用户名是否为完整邮箱地址
3. 重新生成授权码
4. 检查是否有多余的空格

### 问题3：连接超时
**错误信息**：`Connection timeout` 或 `Connection refused`

**解决方法**：
1. 检查网络连接
2. 确认端口设置（QQ邮箱支持587和465）
3. 检查防火墙设置
4. 尝试切换端口：587→465 或 465→587

### 问题4：端口选择
QQ邮箱支持以下端口：
- **587**：STARTTLS加密（推荐）
- **465**：SSL加密
- **25**：明文（不推荐）

## 📋 验证清单

在配置完成后，请检查以下项目：

- [ ] QQ邮箱已开启SMTP服务
- [ ] 已生成16位授权码
- [ ] config.json中的邮箱地址格式正确
- [ ] 使用的是授权码，不是邮箱密码
- [ ] 收件人邮箱地址有效
- [ ] 测试邮件发送成功

## 🚨 注意事项

1. **安全**：授权码相当于密码，请妥善保管
2. **有效期**：授权码长期有效，除非手动撤销
3. **多设备**：一个授权码可以在多个设备使用
4. **撤销**：如需撤销，可在QQ邮箱设置中删除授权码

## 📞 技术支持

如果以上步骤仍无法解决问题：
1. 检查QQ邮箱官方帮助文档
2. 联系QQ邮箱客服
3. 查看系统日志获取详细错误信息

祝您配置顺利！