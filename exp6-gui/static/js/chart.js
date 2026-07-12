/**
 * 实验6：Canvas图表绘制
 *
 * 使用Canvas API手绘：
 *   1. 饼图 - 正确/错误比例
 *   2. 柱状图 - 每题用时
 */

const Chart = {
    /**
     * 绘制饼图（正确率分布）
     * @param {string} canvasId - canvas元素ID
     * @param {number} correct - 正确数
     * @param {number} wrong - 错误数
     */
    drawPieChart(canvasId, correct, wrong) {
        const canvas = document.getElementById(canvasId);
        if (!canvas) return;
        const ctx = canvas.getContext('2d');
        const cx = canvas.width / 2;
        const cy = canvas.height / 2;
        const radius = Math.min(cx, cy) - 20;

        // 清空画布
        ctx.clearRect(0, 0, canvas.width, canvas.height);

        const total = correct + wrong;
        if (total === 0) {
            ctx.fillStyle = '#ccc';
            ctx.beginPath();
            ctx.arc(cx, cy, radius, 0, Math.PI * 2);
            ctx.fill();
            ctx.fillStyle = '#666';
            ctx.font = '16px sans-serif';
            ctx.textAlign = 'center';
            ctx.fillText('暂无数据', cx, cy);
            return;
        }

        // 绘制正确部分（绿色）
        const correctAngle = (correct / total) * Math.PI * 2;
        ctx.fillStyle = '#38ef7d';
        ctx.beginPath();
        ctx.moveTo(cx, cy);
        ctx.arc(cx, cy, radius, -Math.PI / 2, -Math.PI / 2 + correctAngle);
        ctx.closePath();
        ctx.fill();

        // 绘制错误部分（红色）
        ctx.fillStyle = '#e74c3c';
        ctx.beginPath();
        ctx.moveTo(cx, cy);
        ctx.arc(cx, cy, radius, -Math.PI / 2 + correctAngle, -Math.PI / 2 + Math.PI * 2);
        ctx.closePath();
        ctx.fill();

        // 绘制中心白色圆（环形效果）
        ctx.fillStyle = '#fff';
        ctx.beginPath();
        ctx.arc(cx, cy, radius * 0.5, 0, Math.PI * 2);
        ctx.fill();

        // 中心文字
        const accuracy = Math.round((correct / total) * 100);
        ctx.fillStyle = '#333';
        ctx.font = 'bold 28px sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(accuracy + '%', cx, cy - 8);
        ctx.font = '12px sans-serif';
        ctx.fillStyle = '#888';
        ctx.fillText('正确率', cx, cy + 15);

        // 图例
        ctx.font = '13px sans-serif';
        ctx.textAlign = 'left';
        ctx.textBaseline = 'middle';
        ctx.fillStyle = '#38ef7d';
        ctx.fillRect(15, 15, 12, 12);
        ctx.fillStyle = '#333';
        ctx.fillText('正确 ' + correct, 32, 21);
        ctx.fillStyle = '#e74c3c';
        ctx.fillRect(15, 35, 12, 12);
        ctx.fillStyle = '#333';
        ctx.fillText('错误 ' + wrong, 32, 41);
    },

    /**
     * 绘制柱状图（每题用时）
     * @param {string} canvasId - canvas元素ID
     * @param {number[]} timeList - 每题用时列表
     */
    drawBarChart(canvasId, timeList) {
        const canvas = document.getElementById(canvasId);
        if (!canvas) return;
        const ctx = canvas.getContext('2d');
        const W = canvas.width;
        const H = canvas.height;

        // 清空画布
        ctx.clearRect(0, 0, W, H);

        if (!timeList || timeList.length === 0) {
            ctx.fillStyle = '#999';
            ctx.font = '16px sans-serif';
            ctx.textAlign = 'center';
            ctx.fillText('暂无数据', W / 2, H / 2);
            return;
        }

        // 边距
        const padding = { top: 20, right: 20, bottom: 40, left: 50 };
        const chartW = W - padding.left - padding.right;
        const chartH = H - padding.top - padding.bottom;

        const maxTime = Math.max(...timeList, 1);
        const barWidth = Math.max(chartW / timeList.length * 0.7, 8);
        const barGap = chartW / timeList.length;

        // 绘制Y轴
        ctx.strokeStyle = '#ddd';
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(padding.left, padding.top);
        ctx.lineTo(padding.left, H - padding.bottom);
        ctx.lineTo(W - padding.right, H - padding.bottom);
        ctx.stroke();

        // 绘制Y轴刻度
        ctx.fillStyle = '#999';
        ctx.font = '10px sans-serif';
        ctx.textAlign = 'right';
        for (let i = 0; i <= 4; i++) {
            const y = H - padding.bottom - (chartH / 4) * i;
            const val = (maxTime / 4 * i).toFixed(1);
            ctx.fillText(val + 's', padding.left - 5, y + 3);
            // 网格线
            ctx.strokeStyle = '#eee';
            ctx.beginPath();
            ctx.moveTo(padding.left, y);
            ctx.lineTo(W - padding.right, y);
            ctx.stroke();
        }

        // 绘制柱子
        timeList.forEach((time, i) => {
            const barH = (time / maxTime) * chartH;
            const x = padding.left + i * barGap + (barGap - barWidth) / 2;
            const y = H - padding.bottom - barH;

            // 渐变色柱子
            const gradient = ctx.createLinearGradient(x, y, x, H - padding.bottom);
            gradient.addColorStop(0, '#667eea');
            gradient.addColorStop(1, '#764ba2');
            ctx.fillStyle = gradient;

            // 圆角矩形
            this._roundRect(ctx, x, y, barWidth, barH, 4);
            ctx.fill();

            // X轴标签
            ctx.fillStyle = '#999';
            ctx.font = '10px sans-serif';
            ctx.textAlign = 'center';
            ctx.fillText(i + 1, x + barWidth / 2, H - padding.bottom + 15);

            // 顶部数值
            if (barH > 20) {
                ctx.fillStyle = '#fff';
                ctx.font = 'bold 10px sans-serif';
                ctx.fillText(time.toFixed(1), x + barWidth / 2, y + 14);
            }
        });

        // X轴标题
        ctx.fillStyle = '#888';
        ctx.font = '11px sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText('题号', W / 2, H - 5);

        // Y轴标题
        ctx.save();
        ctx.translate(12, H / 2);
        ctx.rotate(-Math.PI / 2);
        ctx.fillText('用时（秒）', 0, 0);
        ctx.restore();
    },

    /**
     * 绘制圆角矩形（辅助方法）
     */
    _roundRect(ctx, x, y, w, h, r) {
        if (w < 2 * r) r = w / 2;
        if (h < 2 * r) r = h / 2;
        ctx.beginPath();
        ctx.moveTo(x + r, y);
        ctx.arcTo(x + w, y, x + w, y + h, r);
        ctx.arcTo(x + w, y + h, x, y + h, r);
        ctx.arcTo(x, y + h, x, y, r);
        ctx.arcTo(x, y, x + w, y, r);
        ctx.closePath();
    }
};
