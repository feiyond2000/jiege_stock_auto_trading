// 富途自动化交易系统 - 前端交互脚本

// 页面加载完成后执行
document.addEventListener('DOMContentLoaded', function() {
    // 初始化系统状态
    updateSystemStatus();
    
    // 初始化事件监听器
    initEventListeners();
    
    // 初始化数据刷新
    initDataRefresh();
});

// 更新系统状态
function updateSystemStatus() {
    fetch('/api/status')
        .then(response => response.json())
        .then(data => {
            document.getElementById('api-status').textContent = data.api_connected ? '已连接' : '未连接';
            document.getElementById('api-status').className = data.api_connected ? 'text-success' : 'text-danger';
            
            document.getElementById('monitor-status').textContent = data.monitor_running ? '运行中' : '已停止';
            document.getElementById('monitor-status').className = data.monitor_running ? 'text-success' : 'text-danger';
            
            document.getElementById('trading-status').textContent = data.trading_running ? '运行中' : '已停止';
            document.getElementById('trading-status').className = data.trading_running ? 'text-success' : 'text-danger';
            
            // 更新市场状态
            if (data.market_state) {
                const marketStateElement = document.getElementById('market-state');
                marketStateElement.textContent = getMarketStateText(data.market_state);
                marketStateElement.className = getMarketStateClass(data.market_state);
            }
        })
        .catch(error => {
            console.error('获取系统状态失败:', error);
            showNotification('获取系统状态失败', 'danger');
        });
}

// 初始化事件监听器
function initEventListeners() {
    // API连接按钮
    document.getElementById('connect-api-btn').addEventListener('click', connectApi);
    document.getElementById('disconnect-api-btn').addEventListener('click', disconnectApi);
    
    // 股票监控按钮
    document.getElementById('start-monitor-btn').addEventListener('click', startMonitor);
    document.getElementById('stop-monitor-btn').addEventListener('click', stopMonitor);
    document.getElementById('add-stock-btn').addEventListener('click', showAddStockModal);
    
    // 交易按钮
    document.getElementById('start-trading-btn').addEventListener('click', startTrading);
    document.getElementById('stop-trading-btn').addEventListener('click', stopTrading);
    document.getElementById('place-order-btn').addEventListener('click', showPlaceOrderModal);
    
    // 提醒规则按钮
    document.getElementById('add-alert-btn').addEventListener('click', showAddAlertModal);
    
    // 策略按钮
    document.getElementById('add-strategy-btn').addEventListener('click', showAddStrategyModal);
    
    // 系统控制按钮
    document.getElementById('start-all-btn').addEventListener('click', startAll);
    document.getElementById('stop-all-btn').addEventListener('click', stopAll);
    
    // 表单提交事件
    setupFormSubmitEvents();
}

// 设置表单提交事件
function setupFormSubmitEvents() {
    // 添加股票表单
    const addStockForm = document.getElementById('add-stock-form');
    if (addStockForm) {
        addStockForm.addEventListener('submit', function(e) {
            e.preventDefault();
            const stockCode = document.getElementById('stock-code').value;
            const stockName = document.getElementById('stock-name').value;
            
            addStock(stockCode, stockName);
            
            // 关闭模态框
            const modal = bootstrap.Modal.getInstance(document.getElementById('add-stock-modal'));
            modal.hide();
        });
    }
    
    // 下单表单
    const placeOrderForm = document.getElementById('place-order-form');
    if (placeOrderForm) {
        placeOrderForm.addEventListener('submit', function(e) {
            e.preventDefault();
            const stockCode = document.getElementById('order-stock-code').value;
            const orderType = document.getElementById('order-type').value;
            const orderPrice = document.getElementById('order-price').value;
            const orderQuantity = document.getElementById('order-quantity').value;
            
            placeOrder(stockCode, orderType, orderPrice, orderQuantity);
            
            // 关闭模态框
            const modal = bootstrap.Modal.getInstance(document.getElementById('place-order-modal'));
            modal.hide();
        });
    }
    
    // 添加提醒规则表单
    const addAlertForm = document.getElementById('add-alert-form');
    if (addAlertForm) {
        addAlertForm.addEventListener('submit', function(e) {
            e.preventDefault();
            const stockCode = document.getElementById('alert-stock-code').value;
            const alertType = document.getElementById('alert-type').value;
            const alertValue = document.getElementById('alert-value').value;
            
            addAlert(stockCode, alertType, alertValue);
            
            // 关闭模态框
            const modal = bootstrap.Modal.getInstance(document.getElementById('add-alert-modal'));
            modal.hide();
        });
    }
    
    // 添加策略表单
    const addStrategyForm = document.getElementById('add-strategy-form');
    if (addStrategyForm) {
        addStrategyForm.addEventListener('submit', function(e) {
            e.preventDefault();
            const strategyType = document.getElementById('strategy-type').value;
            const strategyParams = {};
            
            // 获取策略参数
            document.querySelectorAll('.strategy-param').forEach(input => {
                strategyParams[input.name] = input.value;
            });
            
            addStrategy(strategyType, strategyParams);
            
            // 关闭模态框
            const modal = bootstrap.Modal.getInstance(document.getElementById('add-strategy-modal'));
            modal.hide();
        });
    }
}

// 初始化数据刷新
function initDataRefresh() {
    // 定期刷新系统状态
    setInterval(updateSystemStatus, 10000);
    
    // 定期刷新股票列表
    setInterval(loadStockList, 30000);
    
    // 定期刷新订单列表
    setInterval(loadOrderList, 15000);
    
    // 定期刷新持仓信息
    setInterval(loadPositions, 30000);
    
    // 定期刷新提醒历史
    setInterval(loadAlertHistory, 60000);
    
    // 初始加载数据
    loadStockList();
    loadOrderList();
    loadPositions();
    loadAlertHistory();
    loadStrategyList();
}

// API连接相关函数
function connectApi() {
    fetch('/api/connect', {
        method: 'POST'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification('API连接成功', 'success');
            updateSystemStatus();
        } else {
            showNotification('API连接失败: ' + data.message, 'danger');
        }
    })
    .catch(error => {
        console.error('API连接请求失败:', error);
        showNotification('API连接请求失败', 'danger');
    });
}

function disconnectApi() {
    fetch('/api/disconnect', {
        method: 'POST'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification('API断开连接成功', 'success');
            updateSystemStatus();
        } else {
            showNotification('API断开连接失败: ' + data.message, 'danger');
        }
    })
    .catch(error => {
        console.error('API断开连接请求失败:', error);
        showNotification('API断开连接请求失败', 'danger');
    });
}

// 股票监控相关函数
function startMonitor() {
    fetch('/api/monitor/start', {
        method: 'POST'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification('股票监控已启动', 'success');
            updateSystemStatus();
        } else {
            showNotification('启动股票监控失败: ' + data.message, 'danger');
        }
    })
    .catch(error => {
        console.error('启动股票监控请求失败:', error);
        showNotification('启动股票监控请求失败', 'danger');
    });
}

function stopMonitor() {
    fetch('/api/monitor/stop', {
        method: 'POST'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification('股票监控已停止', 'success');
            updateSystemStatus();
        } else {
            showNotification('停止股票监控失败: ' + data.message, 'danger');
        }
    })
    .catch(error => {
        console.error('停止股票监控请求失败:', error);
        showNotification('停止股票监控请求失败', 'danger');
    });
}

function loadStockList() {
    fetch('/api/stocks')
    .then(response => response.json())
    .then(data => {
        const stockListElement = document.getElementById('stock-list');
        stockListElement.innerHTML = '';
        
        data.stocks.forEach(stock => {
            const row = document.createElement('tr');
            
            // 设置价格涨跌样式
            const priceChangeClass = stock.price_change > 0 ? 'price-up' : 
                                   stock.price_change < 0 ? 'price-down' : 'price-unchanged';
            
            row.innerHTML = `
                <td>${stock.code}</td>
                <td>${stock.name}</td>
                <td class="${priceChangeClass}">${stock.current_price}</td>
                <td class="${priceChangeClass}">${stock.price_change}%</td>
                <td>${stock.volume}</td>
                <td>
                    <button class="btn btn-sm btn-outline-info view-stock-btn" data-stock-code="${stock.code}">详情</button>
                    <button class="btn btn-sm btn-outline-danger remove-stock-btn" data-stock-code="${stock.code}">移除</button>
                </td>
            `;
            
            stockListElement.appendChild(row);
        });
        
        // 添加事件监听器
        document.querySelectorAll('.view-stock-btn').forEach(btn => {
            btn.addEventListener('click', function() {
                const stockCode = this.getAttribute('data-stock-code');
                viewStockDetail(stockCode);
            });
        });
        
        document.querySelectorAll('.remove-stock-btn').forEach(btn => {
            btn.addEventListener('click', function() {
                const stockCode = this.getAttribute('data-stock-code');
                removeStock(stockCode);
            });
        });
    })
    .catch(error => {
        console.error('获取股票列表失败:', error);
        showNotification('获取股票列表失败', 'danger');
    });
}

function addStock(code, name) {
    fetch('/api/stocks/add', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            code: code,
            name: name
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification(`已添加股票: ${code} ${name}`, 'success');
            loadStockList();
        } else {
            showNotification('添加股票失败: ' + data.message, 'danger');
        }
    })
    .catch(error => {
        console.error('添加股票请求失败:', error);
        showNotification('添加股票请求失败', 'danger');
    });
}

function removeStock(code) {
    if (confirm(`确定要移除股票 ${code} 吗？`)) {
        fetch(`/api/stocks/remove/${code}`, {
            method: 'POST'
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                showNotification(`已移除股票: ${code}`, 'success');
                loadStockList();
            } else {
                showNotification('移除股票失败: ' + data.message, 'danger');
            }
        })
        .catch(error => {
            console.error('移除股票请求失败:', error);
            showNotification('移除股票请求失败', 'danger');
        });
    }
}

function viewStockDetail(code) {
    fetch(`/api/stocks/detail/${code}`)
    .then(response => response.json())
    .then(data => {
        // 显示股票详情模态框
        const modal = new bootstrap.Modal(document.getElementById('stock-detail-modal'));
        
        // 填充数据
        document.getElementById('detail-stock-code').textContent = data.code;
        document.getElementById('detail-stock-name').textContent = data.name;
        document.getElementById('detail-current-price').textContent = data.current_price;
        document.getElementById('detail-open-price').textContent = data.open_price;
        document.getElementById('detail-high-price').textContent = data.high_price;
        document.getElementById('detail-low-price').textContent = data.low_price;
        document.getElementById('detail-volume').textContent = data.volume;
        document.getElementById('detail-turnover').textContent = data.turnover;
        
        // 设置价格涨跌样式
        const priceChangeClass = data.price_change > 0 ? 'price-up' : 
                               data.price_change < 0 ? 'price-down' : 'price-unchanged';
        document.getElementById('detail-price-change').textContent = data.price_change + '%';
        document.getElementById('detail-price-change').className = priceChangeClass;
        
        modal.show();
    })
    .catch(error => {
        console.error('获取股票详情失败:', error);
        showNotification('获取股票详情失败', 'danger');
    });
}

// 交易相关函数
function startTrading() {
    fetch('/api/trading/start', {
        method: 'POST'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification('自动交易已启动', 'success');
            updateSystemStatus();
        } else {
            showNotification('启动自动交易失败: ' + data.message, 'danger');
        }
    })
    .catch(error => {
        console.error('启动自动交易请求失败:', error);
        showNotification('启动自动交易请求失败', 'danger');
    });
}

function stopTrading() {
    fetch('/api/trading/stop', {
        method: 'POST'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification('自动交易已停止', 'success');
            updateSystemStatus();
        } else {
            showNotification('停止自动交易失败: ' + data.message, 'danger');
        }
    })
    .catch(error => {
        console.error('停止自动交易请求失败:', error);
        showNotification('停止自动交易请求失败', 'danger');
    });
}

function loadOrderList() {
    fetch('/api/orders')
    .then(response => response.json())
    .then(data => {
        const orderListElement = document.getElementById('order-list');
        orderListElement.innerHTML = '';
        
        data.orders.forEach(order => {
            const row = document.createElement('tr');
            
            // 设置订单状态样式
            const orderStatusClass = getOrderStatusClass(order.status);
            
            row.innerHTML = `
                <td>${order.order_id}</td>
                <td>${order.stock_code}</td>
                <td>${order.direction === 'BUY' ? '买入' : '卖出'}</td>
                <td>${order.price}</td>
                <td>${order.quantity}</td>
                <td>${order.filled_quantity}</td>
                <td class="${orderStatusClass}">${getOrderStatusText(order.status)}</td>
                <td>${order.create_time}</td>
                <td>
                    <button class="btn btn-sm btn-outline-danger cancel-order-btn" data-order-id="${order.order_id}" ${order.status === 'SUBMITTED' || order.status === 'FILLED_PART' ? '' : 'disabled'}>取消</button>
                </td>
            `;
            
            orderListElement.appendChild(row);
        });
        
        // 添加事件监听器
        document.querySelectorAll('.cancel-order-btn').forEach(btn => {
            btn.addEventListener('click', function() {
                const orderId = this.getAttribute('data-order-id');
                cancelOrder(orderId);
            });
        });
    })
    .catch(error => {
        console.error('获取订单列表失败:', error);
        showNotification('获取订单列表失败', 'danger');
    });
}

function loadPositions() {
    fetch('/api/positions')
    .then(response => response.json())
    .then(data => {
        // 更新持仓列表
        const positionListElement = document.getElementById('position-list');
        positionListElement.innerHTML = '';
        
        data.positions.forEach(position => {
            const row = document.createElement('tr');
            
            // 设置盈亏样式
            const profitLossClass = position.profit_loss > 0 ? 'price-up' : 
                                   position.profit_loss < 0 ? 'price-down' : 'price-unchanged';
            
            row.innerHTML = `
                <td>${position.stock_code}</td>
                <td>${position.stock_name}</td>
                <td>${position.quantity}</td>
                <td>${position.can_sell_quantity}</td>
                <td>${position.cost_price}</td>
                <td>${position.current_price}</td>
                <td class="${profitLossClass}">${position.profit_loss}</td>
                <td class="${profitLossClass}">${position.profit_loss_percent}%</td>
                <td>${position.market_value}</td>
            `;
            
            positionListElement.appendChild(row);
        });
        
        // 更新账户信息
        if (data.account) {
            document.getElementById('account-power').textContent = data.account.power;
            document.getElementById('account-total-assets').textContent = data.account.total_assets;
            document.getElementById('account-cash').textContent = data.account.cash;
            document.getElementById('account-market-value').textContent = data.account.market_value;
            document.getElementById('account-today-profit-loss').textContent = data.account.today_profit_loss;
            
            // 设置今日盈亏样式
            const todayProfitLossElement = document.getElementById('account-today-profit-loss');
            if (data.account.today_profit_loss > 0) {
                todayProfitLossElement.className = 'price-up';
            } else if (data.account.today_profit_loss < 0) {
                todayProfitLossElement.className = 'price-down';
            } else {
                todayProfitLossElement.className = 'price-unchanged';
            }
        }
    })
    .catch(error => {
        console.error('获取持仓信息失败:', error);
        showNotification('获取持仓信息失败', 'danger');
    });
}

function placeOrder(stockCode, orderType, price, quantity) {
    fetch('/api/orders/place', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            stock_code: stockCode,
            order_type: orderType,
            price: price,
            quantity: quantity
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification(`订单已提交: ${stockCode} ${orderType === 'BUY' ? '买入' : '卖出'} ${quantity}股`, 'success');
            loadOrderList();
        } else {
            showNotification('下单失败: ' + data.message, 'danger');
        }
    })
    .catch(error => {
        console.error('下单请求失败:', error);
        showNotification('下单请求失败', 'danger');
    });
}

function cancelOrder(orderId) {
    if (confirm(`确定要取消订单 ${orderId} 吗？`)) {
        fetch(`/api/orders/cancel/${orderId}`, {
            method: 'POST'
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                showNotification(`已取消订单: ${orderId}`, 'success');
                loadOrderList();
            } else {
                showNotification('取消订单失败: ' + data.message, 'danger');
            }
        })
        .catch(error => {
            console.error('取消订单请求失败:', error);
            showNotification('取消订单请求失败', 'danger');
        });
    }
}

// 提醒规则相关函数
function loadAlertHistory() {
    fetch('/api/alerts/history')
    .then(response => response.json())
    .then(data => {
        const alertHistoryElement = document.getElementById('alert-history');
        alertHistoryElement.innerHTML = '';
        
        data.alerts.forEach(alert => {
            const row = document.createElement('tr');
            
            row.innerHTML = `
                <td>${alert.time}</td>
                <td>${alert.stock_code}</td>
                <td>${alert.stock_name}</td>
                <td>${alert.alert_type}</td>
                <td>${alert.message}</td>
            `;
            
            alertHistoryElement.appendChild(row);
        });
    })
    .catch(error => {
        console.error('获取提醒历史失败:', error);
        showNotification('获取提醒历史失败', 'danger');
    });
    
    // 加载提醒规则列表
    fetch('/api/alerts/rules')
    .then(response => response.json())
    .then(data => {
        const alertRulesElement = document.getElementById('alert-rules');
        alertRulesElement.innerHTML = '';
        
        data.rules.forEach(rule => {
            const row = document.createElement('tr');
            
            row.innerHTML = `
                <td>${rule.id}</td>
                <td>${rule.stock_code}</td>
                <td>${rule.alert_type}</td>
                <td>${rule.value}</td>
                <td>${rule.enabled ? '启用' : '禁用'}</td>
                <td>
                    <button class="btn btn-sm btn-outline-${rule.enabled ? 'warning' : 'success'} toggle-rule-btn" data-rule-id="${rule.id}" data-enabled="${rule.enabled}">
                        ${rule.enabled ? '禁用' : '启用'}
                    </button>
                    <button class="btn btn-sm btn-outline-danger remove-rule-btn" data-rule-id="${rule.id}">删除</button>
                </td>
            `;
            
            alertRulesElement.appendChild(row);
        });
        
        // 添加事件监听器
        document.querySelectorAll('.toggle-rule-btn').forEach(btn => {
            btn.addEventListener('click', function() {
                const ruleId = this.getAttribute('data-rule-id');
                const enabled = this.getAttribute('data-enabled') === 'true';
                toggleAlertRule(ruleId, !enabled);
            });
        });
        
        document.querySelectorAll('.remove-rule-btn').forEach(btn => {
            btn.addEventListener('click', function() {
                const ruleId = this.getAttribute('data-rule-id');
                removeAlertRule(ruleId);
            });
        });
    })
    .catch(error => {
        console.error('获取提醒规则失败:', error);
        showNotification('获取提醒规则失败', 'danger');
    });
}

function addAlert(stockCode, alertType, value) {
    fetch('/api/alerts/add', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            stock_code: stockCode,
            alert_type: alertType,
            value: value
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification(`已添加提醒规则: ${stockCode} ${alertType}`, 'success');
            loadAlertHistory();
        } else {
            showNotification('添加提醒规则失败: ' + data.message, 'danger');
        }
    })
    .catch(error => {
        console.error('添加提醒规则请求失败:', error);
        showNotification('添加提醒规则请求失败', 'danger');
    });
}

function toggleAlertRule(ruleId, enabled) {
    fetch(`/api/alerts/toggle/${ruleId}`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            enabled: enabled
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification(`已${enabled ? '启用' : '禁用'}提醒规则: ${ruleId}`, 'success');
            loadAlertHistory();
        } else {
            showNotification(`${enabled ? '启用' : '禁用'}提醒规则失败: ` + data.message, 'danger');
        }
    })
    .catch(error => {
        console.error(`${enabled ? '启用' : '禁用'}提醒规则请求失败:`, error);
        showNotification(`${enabled ? '启用' : '禁用'}提醒规则请求失败`, 'danger');
    });
}

function removeAlertRule(ruleId) {
    if (confirm(`确定要删除提醒规则 ${ruleId} 吗？`)) {
        fetch(`/api/alerts/remove/${ruleId}`, {
            method: 'POST'
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                showNotification(`已删除提醒规则: ${ruleId}`, 'success');
                loadAlertHistory();
            } else {
                showNotification('删除提醒规则失败: ' + data.message, 'danger');
            }
        })
        .catch(error => {
            console.error('删除提醒规则请求失败:', error);
            showNotification('删除提醒规则请求失败', 'danger');
        });
    }
}

// 策略相关函数
function loadStrategyList() {
    fetch('/api/strategies')
    .then(response => response.json())
    .then(data => {
        const strategyListElement = document.getElementById('strategy-list');
        strategyListElement.innerHTML = '';
        
        data.strategies.forEach(strategy => {
            const row = document.createElement('tr');
            
            row.innerHTML = `
                <td>${strategy.id}</td>
                <td>${strategy.name}</td>
                <td>${strategy.type}</td>
                <td>${strategy.stocks.join(', ')}</td>
                <td>${strategy.enabled ? '启用' : '禁用'}</td>
                <td>
                    <button class="btn btn-sm btn-outline-${strategy.enabled ? 'warning' : 'success'} toggle-strategy-btn" data-strategy-id="${strategy.id}" data-enabled="${strategy.enabled}">
                        ${strategy.enabled ? '禁用' : '启用'}
                    </button>
                    <button class="btn btn-sm btn-outline-danger remove-strategy-btn" data-strategy-id="${strategy.id}">删除</button>
                </td>
            `;
            
            strategyListElement.appendChild(row);
        });
        
        // 添加事件监听器
        document.querySelectorAll('.toggle-strategy-btn').forEach(btn => {
            btn.addEventListener('click', function() {
                const strategyId = this.getAttribute('data-strategy-id');
                const enabled = this.getAttribute('data-enabled') === 'true';
                toggleStrategy(strategyId, !enabled);
            });
        });
        
        document.querySelectorAll('.remove-strategy-btn').forEach(btn => {
            btn.addEventListener('click', function() {
                const strategyId = this.getAttribute('data-strategy-id');
                removeStrategy(strategyId);
            });
        });
    })
    .catch(error => {
        console.error('获取策略列表失败:', error);
        showNotification('获取策略列表失败', 'danger');
    });
}

function addStrategy(type, params) {
    fetch('/api/strategies/add', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            type: type,
            params: params
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification(`已添加策略: ${type}`, 'success');
            loadStrategyList();
        } else {
            showNotification('添加策略失败: ' + data.message, 'danger');
        }
    })
    .catch(error => {
        console.error('添加策略请求失败:', error);
        showNotification('添加策略请求失败', 'danger');
    });
}

function toggleStrategy(strategyId, enabled) {
    fetch(`/api/strategies/toggle/${strategyId}`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            enabled: enabled
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification(`已${enabled ? '启用' : '禁用'}策略: ${strategyId}`, 'success');
            loadStrategyList();
        } else {
            showNotification(`${enabled ? '启用' : '禁用'}策略失败: ` + data.message, 'danger');
        }
    })
    .catch(error => {
        console.error(`${enabled ? '启用' : '禁用'}策略请求失败:`, error);
        showNotification(`${enabled ? '启用' : '禁用'}策略请求失败`, 'danger');
    });
}

function removeStrategy(strategyId) {
    if (confirm(`确定要删除策略 ${strategyId} 吗？`)) {
        fetch(`/api/strategies/remove/${strategyId}`, {
            method: 'POST'
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                showNotification(`已删除策略: ${strategyId}`, 'success');
                loadStrategyList();
            } else {
                showNotification('删除策略失败: ' + data.message, 'danger');
            }
        })
        .catch(error => {
            console.error('删除策略请求失败:', error);
            showNotification('删除策略请求失败', 'danger');
        });
    }
}

// 系统控制相关函数
function startAll() {
    fetch('/api/system/start', {
        method: 'POST'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification('系统已全部启动', 'success');
            updateSystemStatus();
        } else {
            showNotification('启动系统失败: ' + data.message, 'danger');
        }
    })
    .catch(error => {
        console.error('启动系统请求失败:', error);
        showNotification('启动系统请求失败', 'danger');
    });
}

function stopAll() {
    fetch('/api/system/stop', {
        method: 'POST'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification('系统已全部停止', 'success');
            updateSystemStatus();
        } else {
            showNotification('停止系统失败: ' + data.message, 'danger');
        }
    })
    .catch(error => {
        console.error('停止系统请求失败:', error);
        showNotification('停止系统请求失败', 'danger');
    });
}

// 辅助函数
function showNotification(message, type) {
    const alertPlaceholder = document.getElementById('notification-container');
    const wrapper = document.createElement('div');
    wrapper.innerHTML = `
        <div class="alert alert-${type} alert-dismissible fade show" role="alert">
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
        </div>
    `;
    alertPlaceholder.appendChild(wrapper);
    
    // 5秒后自动关闭
    setTimeout(() => {
        const alert = wrapper.querySelector('.alert');
        if (alert) {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }
    }, 5000);
}

function showAddStockModal() {
    const modal = new bootstrap.Modal(document.getElementById('add-stock-modal'));
    modal.show();
}

function showPlaceOrderModal() {
    const modal = new bootstrap.Modal(document.getElementById('place-order-modal'));
    modal.show();
}

function showAddAlertModal() {
    const modal = new bootstrap.Modal(document.getElementById('add-alert-modal'));
    modal.show();
}

function showAddStrategyModal() {
    const modal = new bootstrap.Modal(document.getElementById('add-strategy-modal'));
    
    // 根据策略类型显示不同的参数输入
    const strategyTypeSelect = document.getElementById('strategy-type');
    const strategyParamsContainer = document.getElementById('strategy-params-container');
    
    // 初始化参数容器
    updateStrategyParams(strategyTypeSelect.value);
    
    // 添加策略类型变更事件
    strategyTypeSelect.addEventListener('change', function() {
        updateStrategyParams(this.value);
    });
    
    modal.show();
}

function updateStrategyParams(strategyType) {
    const strategyParamsContainer = document.getElementById('strategy-params-container');
    strategyParamsContainer.innerHTML = '';
    
    // 根据策略类型显示不同的参数输入
    switch (strategyType) {
        case 'price_breakout':
            strategyParamsContainer.innerHTML = `
                <div class="mb-3">
                    <label for="stock-codes" class="form-label">股票代码（多个用逗号分隔）</label>
                    <input type="text" class="form-control strategy-param" name="stock_codes" id="stock-codes" required>
                </div>
                <div class="mb-3">
                    <label for="breakout-percentage" class="form-label">突破百分比</label>
                    <input type="number" class="form-control strategy-param" name="breakout_percentage" id="breakout-percentage" step="0.01" required>
                </div>
                <div class="mb-3">
                    <label for="volume-multiplier" class="form-label">成交量倍数</label>
                    <input type="number" class="form-control strategy-param" name="volume_multiplier" id="volume-multiplier" step="0.1" required>
                </div>
            `;
            break;
        case 'moving_average_cross':
            strategyParamsContainer.innerHTML = `
                <div class="mb-3">
                    <label for="stock-codes" class="form-label">股票代码（多个用逗号分隔）</label>
                    <input type="text" class="form-control strategy-param" name="stock_codes" id="stock-codes" required>
                </div>
                <div class="mb-3">
                    <label for="short-period" class="form-label">短期均线周期</label>
                    <input type="number" class="form-control strategy-param" name="short_period" id="short-period" required>
                </div>
                <div class="mb-3">
                    <label for="long-period" class="form-label">长期均线周期</label>
                    <input type="number" class="form-control strategy-param" name="long_period" id="long-period" required>
                </div>
            `;
            break;
        case 'rsi':
            strategyParamsContainer.innerHTML = `
                <div class="mb-3">
                    <label for="stock-codes" class="form-label">股票代码（多个用逗号分隔）</label>
                    <input type="text" class="form-control strategy-param" name="stock_codes" id="stock-codes" required>
                </div>
                <div class="mb-3">
                    <label for="rsi-period" class="form-label">RSI周期</label>
                    <input type="number" class="form-control strategy-param" name="rsi_period" id="rsi-period" required>
                </div>
                <div class="mb-3">
                    <label for="oversold-threshold" class="form-label">超卖阈值</label>
                    <input type="number" class="form-control strategy-param" name="oversold_threshold" id="oversold-threshold" required>
                </div>
                <div class="mb-3">
                    <label for="overbought-threshold" class="form-label">超买阈值</label>
                    <input type="number" class="form-control strategy-param" name="overbought_threshold" id="overbought-threshold" required>
                </div>
            `;
            break;
    }
}

function getMarketStateText(state) {
    switch (state) {
        case 'OPEN': return '交易中';
        case 'CLOSE': return '已收盘';
        case 'PRE_OPEN': return '盘前';
        case 'AFTER_HOURS': return '盘后';
        default: return '未知';
    }
}

function getMarketStateClass(state) {
    switch (state) {
        case 'OPEN': return 'market-open';
        case 'CLOSE': return 'market-closed';
        case 'PRE_OPEN': return 'market-pre-open';
        case 'AFTER_HOURS': return 'market-after-hours';
        default: return '';
    }
}

function getOrderStatusText(status) {
    switch (status) {
        case 'SUBMITTED': return '已提交';
        case 'FILLED_ALL': return '已成交';
        case 'FILLED_PART': return '部分成交';
        case 'CANCELLED': return '已取消';
        case 'FAILED': return '失败';
        default: return '未知';
    }
}

function getOrderStatusClass(status) {
    switch (status) {
        case 'SUBMITTED': return 'order-submitted';
        case 'FILLED_ALL': return 'order-filled-all';
        case 'FILLED_PART': return 'order-filled-part';
        case 'CANCELLED': return 'order-cancelled';
        case 'FAILED': return 'order-failed';
        default: return '';
    }
}