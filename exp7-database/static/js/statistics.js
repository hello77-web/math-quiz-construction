/* ============================================================
   实验7：统计分析 JavaScript
   ============================================================ */

// 页面加载完成后获取所有统计数据
document.addEventListener('DOMContentLoaded', function() {
    loadOverview();
    loadErrorRate();
    loadRanking();
    loadOperatorStats();
    loadClassStats();
    loadStudentsForTrend();
});

function loadOverview() {
    fetch('/api/statistics/overview')
        .then(r => r.json())
        .then(data => {
            if (data.success) {
                const o = data.overview;
                const grid = document.getElementById('overviewStats');
                grid.innerHTML = `
                    <div class="stat-card"><div class="stat-number">${o.student_count}</div><div class="stat-label">学生</div></div>
                    <div class="stat-card"><div class="stat-number">${o.question_count}</div><div class="stat-label">题目</div></div>
                    <div class="stat-card"><div class="stat-number">${o.answer_count}</div><div class="stat-label">答题记录</div></div>
                    <div class="stat-card"><div class="stat-number">${o.avg_score}</div><div class="stat-label">平均分</div></div>
                `;
            }
        });
}

function loadErrorRate() {
    fetch('/api/statistics/error-rate')
        .then(r => r.json())
        .then(data => {
            if (data.success && data.data.length > 0) {
                const body = document.getElementById('errorRateBody');
                body.innerHTML = data.data.map((item, i) => `
                    <tr>
                        <td>${i + 1}</td>
                        <td>${item.operand1} ${item.operator} ${item.operand2}</td>
                        <td>${item.answer}</td>
                        <td>${item.total_answers}</td>
                        <td>${item.wrong_count}</td>
                        <td><span style="color:${item.error_rate > 50 ? '#e53e3e' : '#d69e2e'};font-weight:600;">${item.error_rate}%</span></td>
                    </tr>
                `).join('');
            } else {
                document.getElementById('errorRateBody').innerHTML =
                    '<tr><td colspan="6" class="loading">暂无答题数据</td></tr>';
            }
        });
}

function loadRanking() {
    fetch('/api/statistics/ranking')
        .then(r => r.json())
        .then(data => {
            if (data.success && data.data.length > 0) {
                const body = document.getElementById('rankingBody');
                body.innerHTML = data.data.map((item, i) => `
                    <tr>
                        <td>${i + 1}</td>
                        <td>${item.name}</td>
                        <td>${item.class_name || '-'}</td>
                        <td>${item.exercise_count || 0}</td>
                        <td>${item.avg_score || '-'}</td>
                        <td>${item.best_score || '-'}</td>
                        <td>${item.worst_score || '-'}</td>
                    </tr>
                `).join('');
            } else {
                document.getElementById('rankingBody').innerHTML =
                    '<tr><td colspan="7" class="loading">暂无成绩数据</td></tr>';
            }
        });
}

function loadOperatorStats() {
    fetch('/api/statistics/operator')
        .then(r => r.json())
        .then(data => {
            if (data.success && data.data.length > 0) {
                const container = document.getElementById('operatorStats');
                container.innerHTML = data.data.map(item => {
                    const opName = item.operator === '+' ? '加法' : '减法';
                    const color = item.accuracy >= 80 ? '#38a169' : item.accuracy >= 60 ? '#d69e2e' : '#e53e3e';
                    return `
                        <div class="operator-card">
                            <h4>${opName}</h4>
                            <div style="font-size:28px;font-weight:700;color:${color}">${item.accuracy}%</div>
                            <div style="color:#888;margin-top:4px;">正确 ${item.correct_count} / 总 ${item.total_answers}</div>
                            <div class="accuracy-bar">
                                <div class="accuracy-fill" style="width:${item.accuracy}%;background:${color}"></div>
                            </div>
                        </div>
                    `;
                }).join('');
            } else {
                document.getElementById('operatorStats').innerHTML = '<p class="loading">暂无数据</p>';
            }
        });
}

function loadClassStats() {
    fetch('/api/statistics/class')
        .then(r => r.json())
        .then(data => {
            if (data.success && data.data.length > 0) {
                const body = document.getElementById('classBody');
                body.innerHTML = data.data.map(item => `
                    <tr>
                        <td>${item.class_name}</td>
                        <td>${item.student_count}</td>
                        <td>${item.avg_score || '-'}</td>
                        <td>${item.total_questions || 0}</td>
                    </tr>
                `).join('');
            } else {
                document.getElementById('classBody').innerHTML =
                    '<tr><td colspan="4" class="loading">暂无班级数据</td></tr>';
            }
        });
}

function loadStudentsForTrend() {
    fetch('/api/students')
        .then(r => r.json())
        .then(data => {
            if (data.success) {
                const select = document.getElementById('trendStudentSelect');
                data.students.forEach(s => {
                    const opt = document.createElement('option');
                    opt.value = s.id;
                    opt.textContent = `${s.name} (${s.class_name})`;
                    select.appendChild(opt);
                });
            }
        });
}

function loadTrend() {
    const studentId = document.getElementById('trendStudentSelect').value;
    if (!studentId) {
        alert('请选择学生');
        return;
    }

    fetch(`/api/statistics/trend/${studentId}`)
        .then(r => r.json())
        .then(data => {
            if (data.success && data.data.length > 0) {
                const area = document.getElementById('trendArea');
                let barsHtml = '<div class="trend-chart">';
                data.data.forEach((item, i) => {
                    const height = item.score;
                    barsHtml += `
                        <div class="trend-bar" style="height:${height}%">
                            <span class="score">${item.score}</span>
                            <span class="label">#${i + 1}</span>
                        </div>
                    `;
                });
                barsHtml += '</div>';
                area.innerHTML = `<p>共 ${data.data.length} 次练习</p>` + barsHtml;
            } else {
                document.getElementById('trendArea').innerHTML = '<p class="loading">暂无成绩记录</p>';
            }
        });
}
