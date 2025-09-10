# 富途自动化交易系统测试指南

本目录包含富途自动化交易系统的测试用例和测试工具。

## 测试内容

测试套件包括以下几个部分：

1. **基本功能测试** (`test_basic.py`)
   - API连接功能
   - 股票监控功能
   - 提醒功能

2. **交易功能测试** (`test_trading.py`)
   - 订单管理
   - 交易策略
   - 交易执行器

3. **用户界面测试** (`test_ui.py`)
   - 命令行界面
   - Web界面

## 运行测试

### 运行所有测试

```bash
python run_tests.py
```

### 运行特定类型的测试

```bash
# 运行基本功能测试
python run_tests.py --type basic

# 运行交易功能测试
python run_tests.py --type trading

# 运行用户界面测试
python run_tests.py --type ui
```

### 显示详细测试信息

```bash
python run_tests.py --verbose
```

## 测试配置

测试使用 `test_config.json` 作为配置文件，该文件包含测试环境的配置参数。在运行测试前，您可以根据需要修改此配置文件。

## 注意事项

1. 测试使用模拟对象（Mock）替代真实的API调用，不会实际连接富途API或执行真实交易。

2. 如果您想在真实环境中测试，请修改测试代码中的模拟部分，并确保您了解相关风险。

3. 在添加新功能后，请同时更新或添加相应的测试用例。

## 故障排除

如果测试失败，请检查以下几点：

1. 确保您已安装所有依赖包：
   ```bash
   pip install -r ../requirements.txt
   ```

2. 检查测试配置文件 `test_config.json` 是否正确。

3. 查看测试日志以获取详细错误信息。