/**
 * 实验4：成绩页面脚本
 */

// 页面加载时检查是否有最近会话
document.addEventListener('DOMContentLoaded', () => {
    const lastSessionId = sessionStorage.getItem('lastSessionId');
    if (lastSessionId) {
        document.getElementById('session-id-input').value = lastSessionId;
        loadResult();
    }
});

async function loadResult() {
    const sessionId = document.getElementById('session-id-input').value.trim();
    if (!sessionId) {
        alert('请输入会话ID');
        return;
    }

    const resultDisplay = document.getElementById('result-display');
    const emptyState = document.getElementById('empty-state');

    try {
        const resp = await fetch(`/api/practice/result/${sessionId}`);
        const data = await resp.json();

        if (!data.success) {
            resultDisplay.style.display = 'block';
            emptyState.style.display = 'none';
            resultDisplay.innerHTML =
                `<div class="card"><div class="message-box message-error">查询失败: ${data.error}</div></div>`;
            return;
        }

        const r = data.result;
        emptyState.style.display = 'none';
        resultDisplay.style.display = 'block';

        // 头部
        document.getElementById('result-header-content').innerHTML = `
            <div style="font-size:3rem;">${r.is_perfect ? '🎉' : (r.score >= 80 ? '👍' : '📚')}</div>
            <div class="result-score">${r.score}分</div>
            <div class="result-grade">等级：${r.grade}</div>
        `;

        // 统计
        document.getElementById('result-stats-content').innerHTML = `
            <div class="stat-item"><div class="stat-value">${r.total}</div><div class="stat-label">总题数</div></div>
            <div class="stat-item"><div class="stat-value" style="color:#11998e;">${r.correct_count}</div><div class="stat-label">正确</div></div>
            <div class="stat-item"><div class="stat-value" style="color:#c23152;">${r.wrong_count}</div><div class="stat-label">错误</div></div>
            <div class="stat-item"><div class="stat-value">${r.accuracy}%</div><div class="stat-label">正确率</div></div>
        `;

        // 详情
        let html = '<h4 style="margin-bottom:12px;color:#444;">答题详情</h4>';
        html += '<table class="result-table">';
        html += '<tr><th>题号</th><th>题目</th><th>正确答案</th><th>你的答案</th><th>结果</th></tr>';
        r.answers.forEach((a, i) => {
            const cls = a.is_correct ? 'correct-row' : 'wrong-row';
            const badge = a.is_correct
                ? '<span class="correct-badge">正确</span>'
                : '<span class="wrong-badge">错误</span>';
            html += `<tr class="${cls}">
                <td>${i + 1}</td><td>${a.operand1} ${a.operator} ${a.operand2}=</td>
                <td>${a.correct_answer}</td><td>${a.user_answer}</td><td>${badge}</td>
            </tr>`;
        });
        html += '</table>';

        if (r.wrong_answers.length > 0) {
            html += '<h4 style="margin-top:16px;color:#c23152;">需要复习的题目：</h4>';
            html += '<table class="result-table"><tr><th>题目</th><th>正确答案</th><th>你的答案</th></tr>';
            r.wrong_answers.forEach(w => {
                html += `<tr class="wrong-row">
                    <td>${w.operand1} ${w.operator} ${w.operand2}=</td>
                    <td style="color:#11998e;font-weight:700;">${w.correct_answer}</td>
                    <td style="color:#c23152;">${w.user_answer}</td>
                </tr>`;
            });
            html += '</table>';
        }

        document.getElementById('result-details-content').innerHTML = html;

    } catch (e) {
        resultDisplay.style.display = 'block';
        resultDisplay.innerHTML =
            '<div class="card"><div class="message-box message-error">查询失败: ' + e.message + '</div></div>';
    }
}
