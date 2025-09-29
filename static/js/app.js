// 富途自动化交易系统 - 前端交互脚本

// 全局函数定义 - 解决函数未定义问题
function getMarketStateText(state) {
    if (!state) return '未知';
    
    const stateStr = String(state).toUpperCase();
    
    switch (stateStr) {
        case 'OPEN':
        case 'TRADING':
        case 'MORNING':
        case 'AFTERNOON':
        case 'FUTURE_DAY_OPEN':
        case 'FUTURE_OPEN':
        case 'FUTURE_BREAK_OVER':
        case 'NIGHT_OPEN':
            return '交易中';
        case 'CLOSE':
        case 'CLOSED':
            return '已收盘';
        case 'PRE_OPEN':
        case 'PREOPEN':
            return '盘前';
        case 'AFTER_HOURS':
        case 'AFTERHOURS':
            return '盘后';
        case 'BREAK':
            return '休市中';
        case 'AUCTION':
            return '竞价中';
        case 'UNKNOWN':
        case 'UNAVAILABLE':
        default:
            return '未知';
    }
}

function getMarketStateClass(state) {
    if (!state) return '';
    
    const stateStr = String(state).toUpperCase();
    
    switch (stateStr) {
        case 'OPEN':
        case 'TRADING':
        case 'MORNING':
        case 'AFTERNOON':
        case 'FUTURE_DAY_OPEN':
        case 'FUTURE_OPEN':
        case 'FUTURE_BREAK_OVER':
        case 'NIGHT_OPEN':
            return 'text-success';
        case 'CLOSE':
        case 'CLOSED':
            return 'text-danger';
        case 'PRE_OPEN':
        case 'PREOPEN':
            return 'text-warning';
        case 'AFTER_HOURS':
        case 'AFTERHOURS':
            return 'text-info';
        case 'BREAK':
            return 'text-secondary';
        case 'AUCTION':
            return 'text-primary';
        case 'UNKNOWN':
        case 'UNAVAILABLE':
        default:
            return 'text-muted';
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

function getAlertTypeText(type) {
    switch (type) {
        case 'price': return '价格';
        case 'volume': return '成交量';
        case 'change': return '涨跌幅';
        default: return type;
    }
}

function getAlertConditionText(condition) {
    switch (condition) {
        case 'above': return '高于';
        case 'below': return '低于';
        case 'equal': return '等于';
        default: return condition;
    }
}

// 显示通知消息
function showNotification(message, type = 'success') {
    const toastContainer = document.querySelector('.toast-container') || document.body;
    const toastId = 'toast-' + Date.now();
    const bgClass = type === 'success' ? 'bg-success' : type === 'error' ? 'bg-danger' : 'bg-warning';
    
    const toast = document.createElement('div');
    toast.id = toastId;
    toast.className = `toast ${bgClass} text-white`;
    toast.setAttribute('role', 'alert');
    toast.innerHTML = `
         <div class="toast-header">
             <strong class="me-auto">${type === 'success' ? '成功' : type === 'error' ? '错误' : '警告'}</strong>
             <button type="button" class="btn-close" data-bs-dismiss="toast" aria-label="Close"></button>
         </div>
         <div class="toast-body">
             ${message}
         </div>
      `;
    
    toastContainer.appendChild(toast);
    
    // 使用Bootstrap的Toast
    if (typeof bootstrap !== 'undefined') {
        const bsToast = new bootstrap.Toast(toast, { delay: 5000 });
        bsToast.show();
    }
    
    // 自动移除
    setTimeout(() => {
        if (toast.parentNode) {
            toast.parentNode.removeChild(toast);
        }
    }, 5000);
}

// 页面加载完成后执行
document.addEventListener('DOMContentLoaded', function() {
    console.log('页面加载完成，开始初始化...');
    
    // 检查必要的DOM元素是否存在
    const requiredElements = [
        'api-status', 'monitor-status', 'trade-status', 
        'account-info', 'btn-connect', 'btn-disconnect'
    ];
    
    let allElementsExist = true;
    requiredElements.forEach(id => {
        if (!document.getElementById(id)) {
            console.warn(`元素 ${id} 不存在`);
            allElementsExist = false;
        }
    });
    
    if (allElementsExist) {
        // 初始化系统状态
        updateSystemStatus();
        
        // 初始化事件监听器
        initEventListeners();
        
        // 初始化数据刷新
        initDataRefresh();
        
        console.log('系统初始化完成');
    } else {
        console.warn('部分DOM元素缺失，等待后续加载...');
        // 延迟初始化
        setTimeout(() => {
            updateSystemStatus();
            initEventListeners();
            initDataRefresh();
        }, 1000);
    }
});

// 更新系统状态
function updateSystemStatus() {
    const apiStatus = document.getElementById('api-status');
    const monitorStatus = document.getElementById('monitor-status');
    const tradeStatus = document.getElementById('trade-status');
    const accountInfo = document.getElementById('account-info');
    
    if (!apiStatus || !monitorStatus || !tradeStatus) {
        console.warn('系统状态元素未找到，跳过更新');
        return;
    }
    
    fetch('/api/status')
        .then(response => {
            if (!response.ok) {
                throw new Error('网络响应错误');
            }
            return response.json();
        })
        .then(data => {
            if (data.success) {
                // 更新API状态
                if (apiStatus) {
                    apiStatus.textContent = data.data.api_connected ? '已连接' : '未连接';
                    apiStatus.className = data.data.api_connected ? 'badge bg-success' : 'badge bg-danger';
                }
                
                // 更新监控状态
                if (monitorStatus) {
                    monitorStatus.textContent = data.data.monitor_running ? '运行中' : '未运行';
                    monitorStatus.className = data.data.monitor_running ? 'badge bg-success' : 'badge bg-danger';
                }
                
                // 更新交易状态
                if (tradeStatus) {
                    tradeStatus.textContent = data.data.trade_running ? '运行中' : '未运行';
                    tradeStatus.className = data.data.trade_running ? 'badge bg-success' : 'badge bg-danger';
                }
                
                // 更新账户信息
                if (accountInfo && data.data.account) {
                    const account = data.data.account;
                    accountInfo.innerHTML = `
                         <table class="table table-sm">
                             <tr><td>账户ID</td><td>${account.acc_id || '-'}</td></tr>
                             <tr><td>账户类型</td><td>${account.acc_type || '-'}</td></tr>
                             <tr><td>现金余额</td><td>${account.cash ? account.cash.toFixed(2) : '-'} ${account.currency || ''}</td></tr>
                             <tr><td>总资产</td><td>${account.total_assets ? account.total_assets.toFixed(2) : '-'} ${account.currency || ''}</td></tr>
                         </table>
                      `;
                }
                
                // 更新按钮状态
                updateButtonStates(data.data);
            }
        })
        .catch(error => {
            console.error('获取系统状态失败:', error);
            showNotification('获取系统状态失败: ' + error.message, 'error');
        });
}

// 更新按钮状态
function updateButtonStates(data) {
    const connectBtn = document.getElementById('btn-connect');
    const disconnectBtn = document.getElementById('btn-disconnect');
    const startMonitorBtn = document.getElementById('btn-start-monitor');
    const stopMonitorBtn = document.getElementById('btn-stop-monitor');
    const startTradeBtn = document.getElementById('btn-start-trade');
    const stopTradeBtn = document.getElementById('btn-stop-trade');
    
    if (connectBtn && disconnectBtn) {
        connectBtn.disabled = data.api_connected;
        disconnectBtn.disabled = !data.api_connected;
    }
    
    if (startMonitorBtn && stopMonitorBtn) {
        startMonitorBtn.disabled = data.monitor_running;
        stopMonitorBtn.disabled = !data.monitor_running;
    }
    
    if (startTradeBtn && stopTradeBtn) {
        startTradeBtn.disabled = data.trade_running;
        stopTradeBtn.disabled = !data.trade_running;
    }
}

// 初始化事件监听器
function initEventListeners() {
    // 确保所有按钮都存在
    const connectBtn = document.getElementById('btn-connect');
    const disconnectBtn = document.getElementById('btn-disconnect');
    const startMonitorBtn = document.getElementById('btn-start-monitor');
    const stopMonitorBtn = document.getElementById('btn-stop-monitor');
    const startTradeBtn = document.getElementById('btn-start-trade');
    const stopTradeBtn = document.getElementById('btn-stop-trade');
    
    if (connectBtn) connectBtn.addEventListener('click', connectApiHandler);
    if (disconnectBtn) disconnectBtn.addEventListener('click', disconnectApiHandler);
    if (startMonitorBtn) startMonitorBtn.addEventListener('click', startMonitorHandler);
    if (stopMonitorBtn) stopMonitorBtn.addEventListener('click', stopMonitorHandler);
    if (startTradeBtn) startTradeBtn.addEventListener('click', startTradeHandler);
    if (stopTradeBtn) stopTradeBtn.addEventListener('click', stopTradeHandler);
}

// API连接处理函数
function connectApiHandler() {
    const btn = document.getElementById('btn-connect');
    if (btn) btn.disabled = true;
    
    fetch('/api/connect', { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                showNotification('API连接成功', 'success');
                updateSystemStatus();
            } else {
                showNotification('API连接失败: ' + (data.message || '未知错误'), 'error');
            }
        })
        .catch(error => {
            console.error('API连接请求失败:', error);
            showNotification('API连接请求失败', 'error');
        })
        .finally(() => {
            if (btn) btn.disabled = false;
        });
}

function disconnectApiHandler() {
    fetch('/api/disconnect', { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                showNotification('API已断开', 'success');
                updateSystemStatus();
            } else {
                showNotification('API断开失败: ' + (data.message || '未知错误'), 'error');
            }
        })
        .catch(error => {
            console.error('API断开请求失败:', error);
            showNotification('API断开请求失败', 'error');
        });
}

function startMonitorHandler() {
    fetch('/api/monitor/start', { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                showNotification('监控已启动', 'success');
                updateSystemStatus();
            } else {
                showNotification('监控启动失败: ' + (data.message || '未知错误'), 'error');
            }
        })
        .catch(error => {
            console.error('监控启动请求失败:', error);
            showNotification('监控启动请求失败', 'error');
        });
}

function stopMonitorHandler() {
    fetch('/api/monitor/stop', { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                showNotification('监控已停止', 'success');
                updateSystemStatus();
            } else {
                showNotification('监控停止失败: ' + (data.message || '未知错误'), 'error');
            }
        })
        .catch(error => {
            console.error('监控停止请求失败:', error);
            showNotification('监控停止请求失败', 'error');
        });
}

function startTradeHandler() {
    fetch('/api/trade/start', { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                showNotification('交易已启动', 'success');
                updateSystemStatus();
            } else {
                showNotification('交易启动失败: ' + (data.message || '未知错误'), 'error');
            }
        })
        .catch(error => {
            console.error('交易启动请求失败:', error);
            showNotification('交易启动请求失败', 'error');
        });
}

function stopTradeHandler() {
    fetch('/api/trade/stop', { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                showNotification('交易已停止', 'success');
                updateSystemStatus();
            } else {
                showNotification('交易停止失败: ' + (data.message || '未知错误'), 'error');
            }
        })
        .catch(error => {
            console.error('交易停止请求失败:', error);
            showNotification('交易停止请求失败', 'error');
        });
}

// 初始化数据刷新
function initDataRefresh() {
    // 定期刷新系统状态
    setInterval(updateSystemStatus, 5000);
    
    // 初始加载数据
    updateSystemStatus();
}

// 兼容性检查
if (typeof window !== 'undefined') {
    window.addEventListener('load', function() {
        console.log('页面完全加载，执行兼容性检查...');
        
        // 创建toast容器（如果不存在）
        if (!document.querySelector('.toast-container')) {
            const container = document.createElement('div');
            container.className = 'toast-container';
            document.body.appendChild(container);
        }
    });
}