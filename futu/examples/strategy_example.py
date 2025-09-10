#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
富途自动化交易系统 - 交易策略示例

本示例展示了如何使用系统的交易策略功能：
1. 创建和配置不同类型的交易策略
2. 使用策略管理器管理多个策略
3. 模拟策略分析和交易信号生成
"""

import os
import sys
import time
import json
import logging
from datetime import datetime, timedelta
import random

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入系统模块
from futu_api.connection import FutuConnection
from market_monitor.stock_monitor import StockMonitor
from trading.strategy import StrategyManager, PriceBreakoutStrategy, MovingAverageCrossStrategy, RSIStrategy
from trading.order import OrderManager
from utils.logger import setup_logger
from utils.notification import NotificationManager


# 设置日志
logger = setup_logger('strategy_example', level=logging.INFO)


def load_config(config_file='config.json'):
    """加载配置文件"""
    config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), config_file)
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"加载配置文件失败: {e}")
        sys.exit(1)


def generate_mock_data(stock_code, days=30):
    """生成模拟历史数据用于策略测试"""
    today = datetime.now()
    data = []
    
    # 生成基础价格和成交量
    base_price = random.uniform(50, 200)
    base_volume = random.uniform(1000000, 5000000)
    
    # 生成趋势
    trend = random.choice([-1, 1])  # -1为下跌趋势，1为上涨趋势
    trend_strength = random.uniform(0.1, 0.3)  # 趋势强度
    
    # 生成每日数据
    for i in range(days):
        date = today - timedelta(days=days-i-1)
        date_str = date.strftime('%Y-%m-%d')
        
        # 添加趋势和随机波动
        price_change = trend * trend_strength * (i / days) + random.uniform(-0.05, 0.05)
        price = base_price * (1 + price_change)
        
        # 确保价格为正
        price = max(price, 1.0)
        
        # 生成当日K线数据
        open_price = price * (1 + random.uniform(-0.01, 0.01))
        high_price = price * (1 + random.uniform(0, 0.02))
        low_price = price * (1 - random.uniform(0, 0.02))
        close_price = price * (1 + random.uniform(-0.01, 0.01))
        
        # 确保high是最高价，low是最低价
        high_price = max(high_price, open_price, close_price)
        low_price = min(low_price, open_price, close_price)
        
        # 生成成交量，趋势转折点成交量放大
        volume_multiplier = 1.0
        if i > 0 and i < days - 1:
            prev_change = data[i-1]['close'] - (data[i-1]['open'] if i > 1 else data[i-1]['close'])
            curr_change = close_price - open_price
            if prev_change * curr_change < 0:  # 趋势转折
                volume_multiplier = random.uniform(1.5, 3.0)
        
        volume = base_volume * (1 + random.uniform(-0.3, 0.3)) * volume_multiplier
        
        data.append({
            'code': stock_code,
            'time_key': date_str,
            'open': round(open_price, 2),
            'high': round(high_price, 2),
            'low': round(low_price, 2),
            'close': round(close_price, 2),
            'volume': int(volume),
            'turnover': round(volume * price, 2),
            'change_rate': round((close_price / (data[i-1]['close'] if i > 0 else base_price) - 1) * 100, 2)
        })
    
    return data


def example_price_breakout_strategy(stock_code, kline_data):
    """价格突破策略示例"""
    logger.info("=== 价格突破策略示例 ===")
    
    # 创建价格突破策略
    strategy = PriceBreakoutStrategy(
        stock_codes=[stock_code],
        breakout_percentage=2.0,
        volume_multiplier=1.5
    )
    
    # 模拟策略分析
    logger.info(f"分析股票 {stock_code} 的价格突破情况")
    
    # 获取最近的数据点
    current_data = kline_data[-1]
    previous_data = kline_data[-2]
    
    # 计算价格变化百分比
    price_change_percent = ((current_data['close'] - previous_data['close']) / previous_data['close']) * 100
    volume_change_ratio = current_data['volume'] / previous_data['volume']
    
    logger.info(f"当前价格: {current_data['close']}, 前一日价格: {previous_data['close']}")
    logger.info(f"价格变化: {price_change_percent:.2f}%, 成交量变化比例: {volume_change_ratio:.2f}")
    
    # 检查是否满足突破条件
    is_breakout = abs(price_change_percent) >= strategy.breakout_percentage and volume_change_ratio >= strategy.volume_multiplier
    
    if is_breakout:
        signal_type = 'BUY' if price_change_percent > 0 else 'SELL'
        logger.info(f"检测到价格突破信号: {signal_type}")
        logger.info(f"价格变化 ({price_change_percent:.2f}%) >= 阈值 ({strategy.breakout_percentage}%)")
        logger.info(f"成交量变化 ({volume_change_ratio:.2f}) >= 阈值 ({strategy.volume_multiplier})")
    else:
        logger.info("未检测到价格突破信号")
    
    return strategy, is_breakout


def example_moving_average_cross_strategy(stock_code, kline_data):
    """均线交叉策略示例"""
    logger.info("\n=== 均线交叉策略示例 ===")
    
    # 创建均线交叉策略
    strategy = MovingAverageCrossStrategy(
        stock_codes=[stock_code],
        short_period=5,
        long_period=10
    )
    
    # 模拟策略分析
    logger.info(f"分析股票 {stock_code} 的均线交叉情况")
    
    # 计算短期均线
    short_ma_data = kline_data[-strategy.short_period:]
    short_ma = sum(d['close'] for d in short_ma_data) / len(short_ma_data)
    
    # 计算长期均线
    long_ma_data = kline_data[-strategy.long_period:]
    long_ma = sum(d['close'] for d in long_ma_data) / len(long_ma_data)
    
    # 计算前一日的均线
    prev_short_ma_data = kline_data[-(strategy.short_period+1):-1]
    prev_short_ma = sum(d['close'] for d in prev_short_ma_data) / len(prev_short_ma_data)
    
    prev_long_ma_data = kline_data[-(strategy.long_period+1):-1]
    prev_long_ma = sum(d['close'] for d in prev_long_ma_data) / len(prev_long_ma_data)
    
    logger.info(f"当前短期均线 ({strategy.short_period}日): {short_ma:.2f}")
    logger.info(f"当前长期均线 ({strategy.long_period}日): {long_ma:.2f}")
    logger.info(f"前一日短期均线: {prev_short_ma:.2f}")
    logger.info(f"前一日长期均线: {prev_long_ma:.2f}")
    
    # 检查是否发生均线交叉
    prev_diff = prev_short_ma - prev_long_ma
    curr_diff = short_ma - long_ma
    
    cross_up = prev_diff <= 0 and curr_diff > 0
    cross_down = prev_diff >= 0 and curr_diff < 0
    
    if cross_up:
        logger.info("检测到金叉信号 (短期均线上穿长期均线)")
        logger.info(f"信号类型: BUY")
    elif cross_down:
        logger.info("检测到死叉信号 (短期均线下穿长期均线)")
        logger.info(f"信号类型: SELL")
    else:
        logger.info("未检测到均线交叉信号")
    
    return strategy, cross_up or cross_down


def example_rsi_strategy(stock_code, kline_data):
    """RSI策略示例"""
    logger.info("\n=== RSI策略示例 ===")
    
    # 创建RSI策略
    strategy = RSIStrategy(
        stock_codes=[stock_code],
        rsi_period=14,
        oversold_threshold=30,
        overbought_threshold=70
    )
    
    # 模拟策略分析
    logger.info(f"分析股票 {stock_code} 的RSI情况")
    
    # 简化的RSI计算
    def calculate_rsi(data, period):
        if len(data) < period + 1:
            return 50  # 默认值
        
        gains = 0
        losses = 0
        
        for i in range(1, period + 1):
            change = data[-i]['close'] - data[-i-1]['close']
            if change >= 0:
                gains += change
            else:
                losses -= change
        
        if losses == 0:
            return 100
        
        rs = gains / losses
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    # 计算当前RSI
    rsi = calculate_rsi(kline_data, strategy.rsi_period)
    
    logger.info(f"当前RSI ({strategy.rsi_period}日): {rsi:.2f}")
    logger.info(f"超卖阈值: {strategy.oversold_threshold}")
    logger.info(f"超买阈值: {strategy.overbought_threshold}")
    
    # 检查是否满足RSI条件
    is_oversold = rsi <= strategy.oversold_threshold
    is_overbought = rsi >= strategy.overbought_threshold
    
    if is_oversold:
        logger.info(f"检测到超卖信号 (RSI <= {strategy.oversold_threshold})")
        logger.info(f"信号类型: BUY")
    elif is_overbought:
        logger.info(f"检测到超买信号 (RSI >= {strategy.overbought_threshold})")
        logger.info(f"信号类型: SELL")
    else:
        logger.info(f"RSI在正常范围内，未检测到交易信号")
    
    return strategy, is_oversold or is_overbought


def example_strategy_manager(stock_code, kline_data):
    """策略管理器示例"""
    logger.info("\n=== 策略管理器示例 ===")
    
    # 创建策略管理器
    manager = StrategyManager()
    
    # 创建各种策略
    price_strategy = PriceBreakoutStrategy(
        stock_codes=[stock_code],
        breakout_percentage=2.0,
        volume_multiplier=1.5
    )
    
    ma_strategy = MovingAverageCrossStrategy(
        stock_codes=[stock_code],
        short_period=5,
        long_period=10
    )
    
    rsi_strategy = RSIStrategy(
        stock_codes=[stock_code],
        rsi_period=14,
        oversold_threshold=30,
        overbought_threshold=70
    )
    
    # 添加策略到管理器
    manager.add_strategy('price_breakout', price_strategy)
    manager.add_strategy('ma_cross', ma_strategy)
    manager.add_strategy('rsi', rsi_strategy)
    
    # 列出所有策略
    strategies = manager.list_strategies()
    logger.info(f"已添加 {len(strategies)} 个策略:")
    for name, strategy in strategies.items():
        logger.info(f"- {name}: {strategy.__class__.__name__}")
    
    # 模拟运行所有策略
    logger.info("\n运行所有策略分析:")
    signals = {}
    
    for name, strategy in strategies.items():
        logger.info(f"\n运行策略: {name}")
        
        # 根据策略类型调用不同的分析方法
        if isinstance(strategy, PriceBreakoutStrategy):
            current_data = kline_data[-1]
            previous_data = kline_data[-2]
            
            price_change_percent = ((current_data['close'] - previous_data['close']) / previous_data['close']) * 100
            volume_change_ratio = current_data['volume'] / previous_data['volume']
            
            is_breakout = abs(price_change_percent) >= strategy.breakout_percentage and volume_change_ratio >= strategy.volume_multiplier
            signal_type = 'BUY' if price_change_percent > 0 and is_breakout else 'SELL' if price_change_percent < 0 and is_breakout else None
            
            if signal_type:
                signals[name] = signal_type
                logger.info(f"策略 {name} 产生 {signal_type} 信号")
            else:
                logger.info(f"策略 {name} 未产生信号")
                
        elif isinstance(strategy, MovingAverageCrossStrategy):
            # 计算短期均线
            short_ma_data = kline_data[-strategy.short_period:]
            short_ma = sum(d['close'] for d in short_ma_data) / len(short_ma_data)
            
            # 计算长期均线
            long_ma_data = kline_data[-strategy.long_period:]
            long_ma = sum(d['close'] for d in long_ma_data) / len(long_ma_data)
            
            # 计算前一日的均线
            prev_short_ma_data = kline_data[-(strategy.short_period+1):-1]
            prev_short_ma = sum(d['close'] for d in prev_short_ma_data) / len(prev_short_ma_data)
            
            prev_long_ma_data = kline_data[-(strategy.long_period+1):-1]
            prev_long_ma = sum(d['close'] for d in prev_long_ma_data) / len(prev_long_ma_data)
            
            prev_diff = prev_short_ma - prev_long_ma
            curr_diff = short_ma - long_ma
            
            cross_up = prev_diff <= 0 and curr_diff > 0
            cross_down = prev_diff >= 0 and curr_diff < 0
            
            signal_type = 'BUY' if cross_up else 'SELL' if cross_down else None
            
            if signal_type:
                signals[name] = signal_type
                logger.info(f"策略 {name} 产生 {signal_type} 信号")
            else:
                logger.info(f"策略 {name} 未产生信号")
                
        elif isinstance(strategy, RSIStrategy):
            # 简化的RSI计算
            def calculate_rsi(data, period):
                if len(data) < period + 1:
                    return 50  # 默认值
                
                gains = 0
                losses = 0
                
                for i in range(1, period + 1):
                    change = data[-i]['close'] - data[-i-1]['close']
                    if change >= 0:
                        gains += change
                    else:
                        losses -= change
                
                if losses == 0:
                    return 100
                
                rs = gains / losses
                rsi = 100 - (100 / (1 + rs))
                return rsi
            
            # 计算当前RSI
            rsi = calculate_rsi(kline_data, strategy.rsi_period)
            
            is_oversold = rsi <= strategy.oversold_threshold
            is_overbought = rsi >= strategy.overbought_threshold
            
            signal_type = 'BUY' if is_oversold else 'SELL' if is_overbought else None
            
            if signal_type:
                signals[name] = signal_type
                logger.info(f"策略 {name} 产生 {signal_type} 信号")
            else:
                logger.info(f"策略 {name} 未产生信号")
    
    # 汇总信号
    buy_signals = sum(1 for signal in signals.values() if signal == 'BUY')
    sell_signals = sum(1 for signal in signals.values() if signal == 'SELL')
    
    logger.info(f"\n信号汇总: {len(signals)} 个信号中，{buy_signals} 个买入信号，{sell_signals} 个卖出信号")
    
    # 根据多数策略决定最终信号
    final_signal = None
    if buy_signals > sell_signals:
        final_signal = 'BUY'
    elif sell_signals > buy_signals:
        final_signal = 'SELL'
    
    if final_signal:
        logger.info(f"最终交易信号: {final_signal}")
    else:
        logger.info("无明确交易信号，保持观望")
    
    return manager, signals


def main():
    """主函数"""
    logger.info("富途自动化交易系统 - 交易策略示例")
    logger.info(f"当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 加载配置
    config = load_config()
    
    # 选择一个股票作为示例
    stock_code = config.get('stocks', [{'code': 'HK.00700'}])[0]['code']
    
    # 生成模拟历史数据
    logger.info(f"生成股票 {stock_code} 的模拟历史数据")
    kline_data = generate_mock_data(stock_code, days=30)
    
    # 显示最近的数据
    logger.info("最近5天的K线数据:")
    for day_data in kline_data[-5:]:
        logger.info(f"日期: {day_data['time_key']}, 开盘: {day_data['open']}, 最高: {day_data['high']}, "
                   f"最低: {day_data['low']}, 收盘: {day_data['close']}, 成交量: {day_data['volume']}")
    
    # 运行价格突破策略示例
    price_strategy, price_signal = example_price_breakout_strategy(stock_code, kline_data)
    
    # 运行均线交叉策略示例
    ma_strategy, ma_signal = example_moving_average_cross_strategy(stock_code, kline_data)
    
    # 运行RSI策略示例
    rsi_strategy, rsi_signal = example_rsi_strategy(stock_code, kline_data)
    
    # 运行策略管理器示例
    strategy_manager, signals = example_strategy_manager(stock_code, kline_data)
    
    logger.info("\n策略示例运行完成")


if __name__ == '__main__':
    main()