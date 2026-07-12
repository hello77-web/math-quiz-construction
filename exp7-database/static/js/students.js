/* ============================================================
   实验7：学生管理 JavaScript
   ============================================================ */

function addStudent() {
    const name = document.getElementById('newName').value.trim();
    const className = document.getElementById('newClass').value.trim();
    const msgEl = document.getElementById('addMsg');

    if (!name) {
        msgEl.innerHTML = '<span class="error">请输入学生姓名</span>';
        return;
    }

    fetch('/api/students/register', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({name: name, class_name: className})
    })
    .then(r => r.json())
    .then(data => {
        if (data.success) {
            msgEl.innerHTML = '<span class="success">' + data.message + '</span>';
            setTimeout(() => location.reload(), 1000);
        } else {
            msgEl.innerHTML = '<span class="error">' + data.error + '</span>';
        }
    })
    .catch(err => msgEl.innerHTML = '<span class="error">请求失败</span>');
}

function deleteStudent(studentId) {
    if (!confirm('确定删除该学生？相关答题记录将一并删除。')) return;

    fetch(`/api/students/${studentId}`, {method: 'DELETE'})
        .then(r => r.json())
        .then(data => {
            if (data.success) {
                location.reload();
            } else {
                alert('删除失败: ' + data.error);
            }
        });
}

function viewStats(studentId) {
    fetch(`/api/students/${studentId}/stats`)
        .then(r => r.json())
        .then(data => {
            if (data.success) {
                const stats = data.stats;
                const wrong = data.wrong_answers || [];
                const trend = data.trend || [];

                let html = `
                    <div class="stats-grid">
                        <div class="stat-card">
                            <div class="stat-number">${stats.total_answers}</div>
                            <div class="stat-label">总答题数</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-number">${stats.correct}</div>
                            <div class="stat-label">正确数</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-number">${stats.wrong}</div>
                            <div class="stat-label">错误数</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-number">${stats.avg_score}</div>
                            <div class="stat-label">平均分</div>
                        </div>
                    </div>
                `;

                if (wrong.length > 0) {
                    html += '<h4 style="margin:16px 0 8px;">错题记录</h4>';
                    wrong.forEach(w => {
                        html += `<div class="wrong-item">${w.operand1} ${w.operator} ${w.operand2} = ${w.user_answer}（正确：${w.correct_answer}）</div>`;
                    });
                }

                if (trend.length > 0) {
                    html += '<h4 style="margin:16px 0 8px;">成绩趋势</h4>';
                    html += '<div class="trend-chart">';
                    trend.forEach((t, i) => {
                        html += `
                            <div class="trend-bar" style="height:${t.score}%">
                                <span class="score">${t.score}</span>
                                <span class="label">#${i + 1}</span>
                            </div>
                        `;
                    });
                    html += '</div>';
                }

                document.getElementById('statsContent').innerHTML = html;
                document.getElementById('statsModal').style.display = 'flex';
            } else {
                alert(data.error || '获取数据失败');
            }
        });
}

function closeModal() {
    document.getElementById('statsModal').style.display = 'none';
}
