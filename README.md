# 杰哥自动化交易系统

这是一个基于富途证券API的自动化股票提醒和交易程序，由杰哥开发和维护。系统可以实时监控股票行情，根据自定义条件发送提醒，并支持自动化交易策略执行。

## 功能特点

- 自动连接富途证券API
- 实时监控股票行情
- 根据自定义条件发送股票价格提醒
- 自动执行股票交易（买入/卖出）
- 支持多种交易策略（价格突破、均线交叉、RSI策略等）
- 提供命令行和Web用户界面
- 风险控制机制
- 多种通知方式（控制台、邮件、桌面通知）

## 系统要求

- Python 3.6+
- FutuOpenD (富途证券的网关程序)
- 富途证券账户

## 安装

1. 克隆本仓库：

```bash
git clone https://github.com/yourusername/futu-trader.git
cd futu-trader
```

2. 安装FutuOpenD网关程序（从[富途官网](https://www.futunn.com/download/openAPI)下载）

3. 运行安装脚本：

```bash
python install.py
```

或者手动安装Python依赖：

```bash
pip install -r requirements.txt
```

## 使用方法

1. 启动FutuOpenD并登录您的富途证券账户

2. 配置`config.json`文件（根据您的需求修改配置）

3. 运行程序（两种方式）：

   - 命令行界面：

   ```bash
   python run.py --ui cli
   ```

   - Web界面：

   ```bash
   python run.py --ui web --port 8080
   ```

4. 查看使用指南获取详细操作说明：

   ```bash
   # 打开使用指南
   cat docs/user_guide.md
   ```

## 配置说明

在`config.json`文件中，您可以设置以下参数：

### API连接
```json
"api": {
    "host": "127.0.0.1",
    "port": 11111,
    "timeout": 15,
    "retry_count": 3
}
```

### 账户设置
```json
"account": {
    "trade_env": "SIMULATE",  // SIMULATE或REAL
    "trade_market": "HK",     // HK, US, CN等
    "acc_id": 0
}
```

### 股票监控
```json
"monitor": {
    "stocks": [
        {
            "code": "HK.00700",
            "name": "腾讯控股",
            "alerts": [...]
        }
    ],
    "refresh_interval": 60,
    "notification_methods": ["console", "email"]
}
```

### 交易策略
```json
"trading": {
    "strategies": [...],
    "risk_control": {
        "max_position_value": 100000,
        "max_single_order_value": 10000,
        "daily_loss_limit_percent": 2.0
    }
}
```

### 通知设置
```json
"notification": {
    "email": {
        "enabled": false,
        "smtp_server": "smtp.example.com",
        "smtp_port": 587,
        "username": "your_email@example.com",
        "password": "",
        "recipients": ["your_email@example.com"]
    }
}
```

### 日志设置
```json
"logging": {
    "level": "INFO",
    "file": "futu_trader.log",
    "max_size": 10485760,
    "backup_count": 5
}
```

## 项目结构

```
├── main.py                 # 主程序入口
├── run.py                  # 启动脚本
├── install.py              # 安装脚本
├── config.json             # 配置文件
├── requirements.txt        # 依赖列表
├── README.md               # 项目说明
├── docs/                   # 文档目录
│   └── user_guide.md       # 用户指南
├── examples/               # 示例代码
│   ├── basic_usage.py      # 基本使用示例
│   └── strategy_example.py # 策略示例
├── futu_api/               # API连接模块
│   ├── __init__.py
│   ├── connection.py       # API连接管理
│   └── auth.py             # 认证相关
├── market_monitor/         # 市场监控模块
│   ├── __init__.py
│   ├── stock_monitor.py    # 股票监控
│   └── alert.py            # 提醒功能
├── trading/                # 交易模块
│   ├── __init__.py
│   ├── order.py            # 订单管理
│   ├── strategy.py         # 交易策略
│   └── executor.py         # 交易执行器
├── ui/                     # 用户界面
│   ├── cli.py              # 命令行界面
│   └── web.py              # Web界面
├── templates/              # Web模板
│   └── index.html          # 主页模板
├── static/                 # 静态资源
│   ├── css/                # CSS样式
│   │   └── custom.css      # 自定义样式
│   └── js/                 # JavaScript
│       └── app.js          # 应用脚本
└── utils/                  # 工具函数
    ├── __init__.py
    ├── logger.py           # 日志工具
    └── notification.py     # 通知工具
```

## 注意事项

- 使用前请确保您了解股票交易的风险
- 建议先在模拟环境中测试系统功能
- 本程序不对任何投资损失负责
- 请遵守当地的证券交易法规
- 确保您的富途账户有足够的权限进行交易

## 常见问题

### 连接问题

如果无法连接到富途API，请检查：

1. FutuOpenD是否正常运行
2. 网络连接是否正常
3. 防火墙设置是否允许连接
4. 配置文件中的API地址和端口是否正确

### 交易问题

如果交易执行失败，请检查：

1. 账户是否有足够的资金
2. 交易时间是否在市场开放时间内
3. 交易品种是否受到限制

## 贡献指南

欢迎贡献代码或提出建议！请遵循以下步骤：

1. Fork本仓库
2. 创建您的特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交您的更改 (`git commit -m 'Add some amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 打开一个Pull Request

## 许可证

MIT