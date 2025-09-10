# 杰哥自动化交易系统使用指南

## 目录

1. [系统简介](#系统简介)
2. [安装说明](#安装说明)
3. [配置说明](#配置说明)
4. [启动系统](#启动系统)
5. [使用命令行界面](#使用命令行界面)
6. [使用Web界面](#使用web界面)
7. [股票监控功能](#股票监控功能)
8. [提醒规则设置](#提醒规则设置)
9. [自动交易功能](#自动交易功能)
10. [交易策略说明](#交易策略说明)
11. [常见问题](#常见问题)
12. [故障排除](#故障排除)

## 系统简介

杰哥自动化交易系统是一个由杰哥开发的基于富途API的自动化股票监控和交易工具，提供以下核心功能：

- 实时股票行情监控
- 自定义价格、涨跌幅、成交量等提醒规则
- 多种交易策略支持（价格突破、均线交叉、RSI指标等）
- 自动化交易执行
- 风险控制管理
- 命令行和Web两种操作界面

本系统适用于需要自动化监控股票行情并执行交易策略的投资者，可以帮助您在不需要时刻盯盘的情况下，及时把握市场机会。

## 安装说明

### 系统要求

- Python 3.6 或更高版本
- 富途牛牛客户端（OpenD）
- 富途证券账户

### 安装步骤

1. 克隆或下载本项目到本地

2. 运行安装脚本：

```bash
python install.py
```

安装脚本将自动创建必要的目录结构，并安装所需的依赖包。

### 手动安装

如果您希望手动安装，可以按照以下步骤操作：

1. 安装依赖包：

```bash
pip install -r requirements.txt
```

2. 确保富途牛牛客户端（OpenD）已安装并运行

## 配置说明

系统的主要配置文件为`config.json`，您需要根据自己的情况修改以下配置项：

### API连接配置

```json
"api": {
  "host": "127.0.0.1",
  "port": 11111,
  "unlock_password": "your_password",
  "security_firm": "FUTUSECURITIES"
}
```

- `host`：富途API服务器地址，本地连接通常为127.0.0.1
- `port`：富途API服务器端口，默认为11111
- `unlock_password`：交易解锁密码
- `security_firm`：证券公司，可选值为FUTUSECURITIES（富途证券）或FUTUINC（富途证券国际）

### 账户配置

```json
"account": {
  "account_id": "your_account_id",
  "trade_env": "REAL",
  "market": "HK"
}
```

- `account_id`：交易账户ID
- `trade_env`：交易环境，可选值为REAL（实盘）或SIMULATE（模拟盘）
- `market`：交易市场，可选值为HK（香港）、US（美国）、CN（中国）等

### 监控股票配置

```json
"stocks": [
  {"code": "HK.00700", "name": "腾讯控股"},
  {"code": "HK.09988", "name": "阿里巴巴-SW"}
]
```

添加您希望监控的股票代码和名称。股票代码格式为：市场.代码，例如：
- 港股：HK.00700
- 美股：US.AAPL
- A股：SH.600000 或 SZ.000001

### 提醒规则配置

```json
"alerts": {
  "price": [
    {"stock": "HK.00700", "condition": "above", "value": 400},
    {"stock": "HK.00700", "condition": "below", "value": 380}
  ],
  "percent": [
    {"stock": "HK.09988", "condition": "above", "value": 3},
    {"stock": "HK.09988", "condition": "below", "value": -3}
  ]
}
```

您可以设置多种类型的提醒规则：
- `price`：价格提醒
- `percent`：涨跌幅提醒
- `volume`：成交量提醒
- `ma_cross`：均线交叉提醒

### 交易策略配置

```json
"strategies": {
  "price_breakout": {
    "enabled": true,
    "stocks": ["HK.00700", "HK.09988"],
    "breakout_percentage": 3.0,
    "volume_multiplier": 1.5
  },
  "moving_average_cross": {
    "enabled": true,
    "stocks": ["HK.00700"],
    "short_period": 5,
    "long_period": 20
  }
}
```

系统支持多种交易策略，您可以根据需要启用或禁用。

### 风险控制配置

```json
"risk_control": {
  "max_position_percent": 30,
  "max_daily_loss_percent": 5,
  "max_single_order_amount": 100000
}
```

设置风险控制参数，保障交易安全。

### 通知配置

```json
"notification": {
  "email": {
    "enabled": true,
    "smtp_server": "smtp.example.com",
    "smtp_port": 587,
    "username": "your_email@example.com",
    "password": "your_password",
    "recipients": ["recipient@example.com"]
  },
  "desktop": {
    "enabled": true
  }
}
```

配置通知方式，支持邮件和桌面通知。

## 启动系统

系统提供两种界面：命令行界面和Web界面。

### 启动命令行界面

```bash
python run.py --cli
```

### 启动Web界面

```bash
python run.py --web
```

默认Web端口为8080，可以通过`--port`参数指定：

```bash
python run.py --web --port 9090
```

### 指定配置文件

```bash
python run.py --cli --config my_config.json
```

## 使用命令行界面

命令行界面提供以下命令：

### 系统控制

- `status`：查看系统状态
- `start`：启动所有组件
- `stop`：停止所有组件
- `exit`：退出系统

### API连接

- `connect`：连接富途API
- `disconnect`：断开富途API连接

### 股票监控

- `monitor start`：启动股票监控
- `monitor stop`：停止股票监控
- `stocks list`：列出监控的股票
- `stocks add <code> <name>`：添加监控股票
- `stocks remove <code>`：移除监控股票
- `quote <code>`：获取股票实时行情

### 提醒规则

- `alerts list`：列出提醒规则
- `alerts add <type> <stock> <condition> <value>`：添加提醒规则
- `alerts remove <id>`：移除提醒规则
- `alerts enable <id>`：启用提醒规则
- `alerts disable <id>`：禁用提醒规则

### 自动交易

- `trading start`：启动自动交易
- `trading stop`：停止自动交易
- `orders list`：列出订单
- `orders place <stock> <direction> <price> <quantity>`：手动下单
- `orders cancel <order_id>`：取消订单
- `positions`：查看持仓
- `account`：查看账户信息

### 交易策略

- `strategies list`：列出交易策略
- `strategies enable <id>`：启用交易策略
- `strategies disable <id>`：禁用交易策略

## 使用Web界面

启动Web界面后，在浏览器中访问`http://localhost:8080`（或您指定的端口）。

Web界面提供直观的图形化操作，包括：

- 系统状态监控
- 股票行情查看
- 提醒规则管理
- 交易策略配置
- 订单和持仓管理
- 账户信息查看

## 股票监控功能

系统会实时监控配置的股票行情，包括：

- 实时价格
- 涨跌幅
- 成交量
- 买卖盘
- K线数据

当满足提醒条件时，系统会通过配置的通知方式发送提醒。

## 提醒规则设置

系统支持多种提醒规则：

### 价格提醒

当股票价格高于或低于设定值时触发提醒。

### 涨跌幅提醒

当股票涨跌幅高于或低于设定百分比时触发提醒。

### 成交量提醒

当股票成交量高于设定值时触发提醒。

### 均线交叉提醒

当短期均线上穿或下穿长期均线时触发提醒。

## 自动交易功能

系统可以根据配置的交易策略自动执行交易，也支持手动下单。

### 自动交易流程

1. 系统监控股票行情
2. 根据交易策略分析行情数据
3. 生成交易信号
4. 执行风险控制检查
5. 发送交易订单
6. 监控订单状态

### 风险控制

系统内置多重风险控制机制：

- 单笔订单金额限制
- 持仓比例限制
- 每日亏损限制
- 交易频率限制

## 交易策略说明

系统内置多种交易策略：

### 价格突破策略

当股票价格突破前期高点或低点，且成交量放大时，产生买入或卖出信号。

参数：
- `breakout_percentage`：突破百分比
- `volume_multiplier`：成交量倍数

### 均线交叉策略

当短期均线上穿长期均线时产生买入信号，下穿时产生卖出信号。

参数：
- `short_period`：短期均线周期
- `long_period`：长期均线周期

### RSI策略

基于RSI指标的超买超卖策略，RSI低于超卖线时买入，高于超买线时卖出。

参数：
- `rsi_period`：RSI计算周期
- `oversold_threshold`：超卖阈值
- `overbought_threshold`：超买阈值

## 常见问题

### 1. 如何确保API连接安全？

富途API连接默认只允许本地连接，确保您的OpenD客户端正常运行，并且配置文件中的连接参数正确。

### 2. 系统支持哪些市场？

系统支持富途API支持的所有市场，包括港股、美股、A股等。

### 3. 如何添加自定义交易策略？

您可以在`trading/strategy.py`文件中添加自定义策略类，继承`BaseStrategy`类并实现相应的方法。

### 4. 系统是否支持回测？

当前版本不支持策略回测，未来版本可能会添加此功能。

### 5. 如何确保交易安全？

系统内置多重风险控制机制，您也可以通过配置文件调整风险控制参数。建议先在模拟盘环境测试策略，确认无误后再在实盘环境使用。

## 故障排除

### API连接失败

- 检查富途牛牛客户端（OpenD）是否正常运行
- 确认API连接参数是否正确
- 检查网络连接是否正常

### 订单提交失败

- 检查账户余额是否充足
- 确认交易时间是否在市场交易时段
- 检查订单参数是否符合市场规则

### 提醒规则不触发

- 确认提醒规则是否启用
- 检查提醒条件是否合理
- 确认通知配置是否正确

### 日志查看

系统日志存放在`logs`目录下，可以查看日志了解详细的运行情况和错误信息。