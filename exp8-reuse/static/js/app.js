/* ============================================================
   实验8：通用JavaScript
   ============================================================ */

// 通用工具函数
function fetchJSON(url, options) {
    return fetch(url, options).then(r => r.json());
}

// 显示消息
function showMessage(elementId, message, type) {
    const el = document.getElementById(elementId);
    if (el) {
        el.innerHTML = `<span class="${type}">${message}</span>`;
    }
}
