#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
富途自动化交易系统启动脚本
提供命令行和Web界面两种启动方式
"""

import argparse
import os
import sys


def main():
    parser = argparse.ArgumentParser(description='富途自动化交易系统')
    parser.add_argument('--web', action='store_true', help='启动Web界面')
    parser.add_argument('--cli', action='store_true', help='启动命令行界面')
    parser.add_argument('--ui', type=str, choices=['web', 'cli'], help='界面类型 (web 或 cli)')
    parser.add_argument('--config', type=str, default='config.json', help='配置文件路径')
    parser.add_argument('--log-level', type=str, default='INFO', 
                        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'],
                        help='日志级别')
    parser.add_argument('--port', type=int, default=8080, help='Web界面端口号')
    
    args = parser.parse_args()
    
    # 设置环境变量
    os.environ['FUTU_CONFIG_PATH'] = args.config
    os.environ['FUTU_LOG_LEVEL'] = args.log_level
    
    # 处理 --ui 参数
    if args.ui:
        if args.ui == 'web':
            args.web = True
            args.cli = False
        elif args.ui == 'cli':
            args.cli = True
            args.web = False
    
    # 如果没有指定界面类型，默认启动命令行界面
    if not (args.web or args.cli):
        args.cli = True
    
    # 启动相应的界面
    if args.web:
        from ui.web import main as web_main
        web_main(config=args.config, port=args.port, host='127.0.0.1', debug=False)
    elif args.cli:
        from ui.cli import main as cli_main
        cli_main()


if __name__ == '__main__':
    # 添加项目根目录到Python路径
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    main()