#!/usr/bin/env python3
"""
调试脚本：查看富途API返回的数据结构
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from futu_api.connection import FutuConnection
import futu as ft
import pandas as pd

def test_data_structures():
    """测试数据结构"""
    print("正在测试富途API数据结构...")
    
    # 创建连接
    connection = FutuConnection()
    
    # 连接API
    if not connection.connect():
        print("连接失败")
        return
    
    print("连接成功")
    
    # 获取交易上下文
    trade_ctx = connection.get_trade_ctx(trade_env=ft.TrdEnv.SIMULATE)
    if not trade_ctx:
        print("获取交易上下文失败")
        return
    
    print("获取交易上下文成功")
    
    # 测试账户信息数据结构
    print("\n=== 账户信息数据结构 ===")
    ret, account_data = trade_ctx.accinfo_query(trd_env=ft.TrdEnv.SIMULATE)
    if ret == ft.RET_OK:
        print("账户信息数据类型:", type(account_data))
        print("账户信息列名:", list(account_data.columns) if hasattr(account_data, 'columns') else "无columns属性")
        if hasattr(account_data, 'iloc') and len(account_data) > 0:
            print("第一行数据:")
            print(account_data.iloc[0].to_dict())
        else:
            print("数据内容:", account_data)
    else:
        print("获取账户信息失败:", account_data)
    
    # 测试持仓信息数据结构
    print("\n=== 持仓信息数据结构 ===")
    ret, position_data = trade_ctx.position_list_query(trd_env=ft.TrdEnv.SIMULATE)
    if ret == ft.RET_OK:
        print("持仓信息数据类型:", type(position_data))
        print("持仓信息列名:", list(position_data.columns) if hasattr(position_data, 'columns') else "无columns属性")
        if hasattr(position_data, 'iloc') and len(position_data) > 0:
            print("第一行数据:")
            print(position_data.iloc[0].to_dict())
        else:
            print("数据内容:", position_data)
    else:
        print("获取持仓信息失败:", position_data)
    
    # 断开连接
    connection.disconnect()

if __name__ == "__main__":
    test_data_structures()