#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
测试运行脚本

用于运行富途自动化交易系统的所有测试用例。
"""

import os
import sys
import unittest
import argparse

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


def run_tests(test_type=None, verbose=False):
    """运行测试用例
    
    Args:
        test_type: 测试类型，可选值为 'basic', 'trading', 'ui', 'all'
        verbose: 是否显示详细信息
    
    Returns:
        bool: 测试是否全部通过
    """
    # 创建测试加载器
    loader = unittest.TestLoader()
    
    # 根据测试类型加载测试用例
    if test_type == 'basic' or test_type == 'all':
        print("\n运行基本功能测试...")
        basic_tests = loader.discover(os.path.dirname(__file__), pattern='test_basic.py')
        result_basic = unittest.TextTestRunner(verbosity=2 if verbose else 1).run(basic_tests)
        
        if test_type == 'basic':
            return result_basic.wasSuccessful()
    
    if test_type == 'trading' or test_type == 'all':
        print("\n运行交易功能测试...")
        trading_tests = loader.discover(os.path.dirname(__file__), pattern='test_trading.py')
        result_trading = unittest.TextTestRunner(verbosity=2 if verbose else 1).run(trading_tests)
        
        if test_type == 'trading':
            return result_trading.wasSuccessful()
    
    if test_type == 'ui' or test_type == 'all':
        print("\n运行用户界面测试...")
        ui_tests = loader.discover(os.path.dirname(__file__), pattern='test_ui.py')
        result_ui = unittest.TextTestRunner(verbosity=2 if verbose else 1).run(ui_tests)
        
        if test_type == 'ui':
            return result_ui.wasSuccessful()
    
    if test_type == 'all':
        return result_basic.wasSuccessful() and result_trading.wasSuccessful() and result_ui.wasSuccessful()
    
    # 默认运行所有测试
    print("\n运行所有测试...")
    all_tests = loader.discover(os.path.dirname(__file__), pattern='test_*.py')
    result = unittest.TextTestRunner(verbosity=2 if verbose else 1).run(all_tests)
    return result.wasSuccessful()


def main():
    """主函数"""
    # 解析命令行参数
    parser = argparse.ArgumentParser(description='运行富途自动化交易系统测试')
    parser.add_argument('--type', choices=['basic', 'trading', 'ui', 'all'], default='all',
                        help='测试类型: basic(基本功能), trading(交易功能), ui(用户界面), all(所有测试)')
    parser.add_argument('--verbose', '-v', action='store_true', help='显示详细测试信息')
    args = parser.parse_args()
    
    # 运行测试
    success = run_tests(args.type, args.verbose)
    
    # 返回测试结果
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()