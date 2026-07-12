/* ============================================================
   实验8：Canvas图表绘制（柱状图 + 饼图）

   使用原生Canvas API绘制，不依赖第三方库。
   ============================================================ */

document.addEventListener('DOMContentLoaded', function() {
    loadChartData();
});

function loadChartData() {
    fetch('/api/charts')
        .then(r => r.json())
        .then(data => {
            if (data.success) {
                drawBarChart(data.bar_chart);
                drawPieChart(data.pie_chart);
                drawOperatorChart(data.operator_comparison);
            }
        });
}

// ==================== 柱状图：各题正确率 ====================
function drawBarChart(chartData) {
    const canvas = document.getElementById('barChart');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    const W = canvas.width;
    const H = canvas.height;

    // 清空
    ctx.clearRect(0, 0, W, H);

    const labels = chartData.labels;
    const data = chartData.data;
    const padding = { top: 30, right: 20, bottom: 50, left: 50 };
    const chartW = W - padding.left - padding.right;
    const chartH = H - padding.top - padding.bottom;
    const barWidth = chartW / data.length * 0.6;
    const barGap = chartW / data.length * 0.4;

    // 绘制标题
    ctx.fillStyle = '#333';
    ctx.font = 'bold 16px sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText(chartData.title, W / 2, 20);

    // 绘制Y轴刻度（0-100）
    ctx.strokeStyle = '#ddd';
    ctx.fillStyle = '#888';
    ctx.font = '11px sans-serif';
    ctx.textAlign = 'right';
    for (let i = 0; i <= 10; i++) {
        const y = padding.top + chartH - (chartH * i / 10);
        const value = i * 10;
        ctx.beginPath();
        ctx.moveTo(padding.left, y);
        ctx.lineTo(W - padding.right, y);
        ctx.strokeStyle = i === 0 ? '#999' : '#eee';
        ctx.stroke();
        ctx.fillText(value + '%', padding.left - 8, y + 4);
    }

    // 绘制柱子
    data.forEach((value, i) => {
        const x = padding.left + i * (barWidth + barGap) + barGap / 2;
        const barH = (value / 100) * chartH;
        const y = padding.top + chartH - barH;

        // 渐变色
        const gradient = ctx.createLinearGradient(0, y, 0, y + barH);
        if (value >= 80) {
            gradient.addColorStop(0, '#48bb78');
            gradient.addColorStop(1, '#38a169');
        } else if (value >= 60) {
            gradient.addColorStop(0, '#ecc94b');
            gradient.addColorStop(1, '#d69e2e');
        } else {
            gradient.addColorStop(0, '#f56565');
            gradient.addColorStop(1, '#e53e3e');
        }

        ctx.fillStyle = gradient;
        ctx.fillRect(x, y, barWidth, barH);

        // 数值标签
        ctx.fillStyle = '#333';
        ctx.font = 'bold 11px sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText(value + '%', x + barWidth / 2, y - 5);

        // X轴标签
        ctx.fillStyle = '#888';
        ctx.font = '11px sans-serif';
        ctx.fillText(labels[i], x + barWidth / 2, H - padding.bottom + 20);
    });
}

// ==================== 饼图：整体正确率 ====================
function drawPieChart(chartData) {
    const canvas = document.getElementById('pieChart');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    const W = canvas.width;
    const H = canvas.height;
    const cx = W / 2;
    const cy = H / 2;
    const radius = Math.min(W, H) / 2 - 40;

    ctx.clearRect(0, 0, W, H);

    // 标题
    ctx.fillStyle = '#333';
    ctx.font = 'bold 16px sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText(chartData.title, W / 2, 20);

    const correct = chartData.correct;
    const wrong = chartData.wrong;

    // 正确部分（绿色）
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.arc(cx, cy, radius, -Math.PI / 2, -Math.PI / 2 + (correct / 100) * Math.PI * 2);
    ctx.closePath();
    ctx.fillStyle = '#48bb78';
    ctx.fill();

    // 错误部分（红色）
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.arc(cx, cy, radius, -Math.PI / 2 + (correct / 100) * Math.PI * 2, -Math.PI / 2 + Math.PI * 2);
    ctx.closePath();
    ctx.fillStyle = '#f56565';
    ctx.fill();

    // 中心白色圆（环形效果）
    ctx.beginPath();
    ctx.arc(cx, cy, radius * 0.5, 0, Math.PI * 2);
    ctx.fillStyle = '#fff';
    ctx.fill();

    // 中心文字
    ctx.fillStyle = '#333';
    ctx.font = 'bold 28px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(correct + '%', cx, cy - 5);
    ctx.font = '12px sans-serif';
    ctx.fillStyle = '#888';
    ctx.fillText('正确率', cx, cy + 20);
    ctx.textBaseline = 'alphabetic';

    // 图例
    ctx.fillStyle = '#48bb78';
    ctx.fillRect(20, H - 40, 12, 12);
    ctx.fillStyle = '#333';
    ctx.font = '13px sans-serif';
    ctx.textAlign = 'left';
    ctx.fillText('正确 ' + correct + '%', 38, H - 30);

    ctx.fillStyle = '#f56565';
    ctx.fillRect(W - 80, H - 40, 12, 12);
    ctx.fillStyle = '#333';
    ctx.fillText('错误 ' + wrong + '%', W - 62, H - 30);
}

// ==================== 柱状图：运算类型对比 ====================
function drawOperatorChart(operatorData) {
    const canvas = document.getElementById('operatorChart');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    const W = canvas.width;
    const H = canvas.height;

    ctx.clearRect(0, 0, W, H);

    // 标题
    ctx.fillStyle = '#333';
    ctx.font = 'bold 16px sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('运算类型正确率对比', W / 2, 20);

    const padding = { top: 50, bottom: 40, left: 40, right: 40 };
    const chartH = H - padding.top - padding.bottom;
    const barWidth = 80;
    const gap = (W - padding.left - padding.right - barWidth * 2) / 3;

    operatorData.forEach((item, i) => {
        const x = padding.left + gap * (i + 1) + barWidth * i;
        const barH = (item.accuracy / 100) * chartH;
        const y = padding.top + chartH - barH;

        // 渐变
        const gradient = ctx.createLinearGradient(0, y, 0, y + barH);
        gradient.addColorStop(0, item.color);
        gradient.addColorStop(1, item.color + '88');

        ctx.fillStyle = gradient;
        // 圆角矩形
        roundRect(ctx, x, y, barWidth, barH, 8);
        ctx.fill();

        // 数值
        ctx.fillStyle = '#333';
        ctx.font = 'bold 18px sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText(item.accuracy + '%', x + barWidth / 2, y - 8);

        // 标签
        ctx.fillStyle = '#666';
        ctx.font = '14px sans-serif';
        ctx.fillText(item.label, x + barWidth / 2, H - padding.bottom + 25);
    });
}

// 工具函数：绘制圆角矩形
function roundRect(ctx, x, y, w, h, r) {
    if (h < 2 * r) r = h / 2;
    if (w < 2 * r) r = w / 2;
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
}
