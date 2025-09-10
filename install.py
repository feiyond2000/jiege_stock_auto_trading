#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
富途自动化交易系统安装脚本
自动安装所需依赖并创建必要的目录结构
"""

import os
import subprocess
import sys
import platform


def print_step(message):
    """打印安装步骤信息"""
    print(f"\n{'=' * 60}")
    print(f" {message}")
    print(f"{'=' * 60}\n")


def run_command(command):
    """运行命令并打印输出"""
    print(f"执行: {' '.join(command)}")
    process = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        universal_newlines=True
    )
    
    for line in process.stdout:
        print(line, end='')
        
    process.wait()
    if process.returncode != 0:
        print(f"命令执行失败，退出码: {process.returncode}")
        sys.exit(1)


def create_directories():
    """创建必要的目录结构"""
    print_step("创建目录结构")
    
    directories = [
        'futu_api',
        'market_monitor',
        'trading',
        'utils',
        'ui',
        'templates',
        'static/css',
        'static/js',
        'logs'
    ]
    
    for directory in directories:
        dir_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), directory)
        if not os.path.exists(dir_path):
            print(f"创建目录: {directory}")
            os.makedirs(dir_path, exist_ok=True)


def install_dependencies():
    """安装依赖包"""
    print_step("安装依赖包")
    
    requirements_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'requirements.txt')
    if not os.path.exists(requirements_file):
        print("错误: requirements.txt 文件不存在")
        sys.exit(1)
    
    # 使用pip安装依赖
    run_command([sys.executable, '-m', 'pip', 'install', '-r', requirements_file])


def check_python_version():
    """检查Python版本"""
    print_step("检查Python版本")
    
    python_version = sys.version_info
    print(f"当前Python版本: {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 6):
        print("错误: 需要Python 3.6或更高版本")
        sys.exit(1)
    
    print("Python版本检查通过")


def check_futu_api():
    """检查富途API是否可用"""
    print_step("检查富途API")
    
    try:
        import futu
        print(f"富途API版本: {futu.__version__}")
    except ImportError:
        print("警告: 未找到富途API，将尝试安装")
        run_command([sys.executable, '-m', 'pip', 'install', 'futu-api'])
        try:
            import futu
            print(f"富途API安装成功，版本: {futu.__version__}")
        except ImportError:
            print("错误: 富途API安装失败")
            sys.exit(1)


def setup_permissions():
    """设置文件权限"""
    print_step("设置文件权限")
    
    # 仅在Unix系统上设置权限
    if platform.system() != 'Windows':
        script_files = ['run.py']
        for script in script_files:
            script_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), script)
            if os.path.exists(script_path):
                print(f"设置执行权限: {script}")
                os.chmod(script_path, 0o755)


def main():
    """主函数"""
    print("\n富途自动化交易系统 - 安装程序\n")
    
    # 检查Python版本
    check_python_version()
    
    # 创建目录结构
    create_directories()
    
    # 安装依赖
    install_dependencies()
    
    # 检查富途API
    check_futu_api()
    
    # 设置文件权限
    setup_permissions()
    
    print("\n安装完成！可以通过以下命令启动系统:")
    print("  命令行界面: python run.py --cli")
    print("  Web界面: python run.py --web")
    print("\n祝您交易愉快！\n")


if __name__ == '__main__':
    main()