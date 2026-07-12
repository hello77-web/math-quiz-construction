/* 实验5：成绩页面JS */
(function() {
    'use strict';

    const sessionInput = document.getElementById('session-id-input');
    const btnLoad = document.getElementById('btn-load-result');
    const resultContent = document.getElementById('result-content');
    const errorMsg = document.getElementById('error-msg');

    btnLoad.addEventListener('click', loadResult);

    // 页面加载时自动获取结果（如果有session_id）
    if (sessionInput.value) {
        loadResult();
    }

    function showError(msg) {
        errorMsg.textContent = msg;
        errorMsg.style.display = 'block';
        setTimeout(() => { errorMsg.style.display = 'none'; }, 5000);
    }

    function loadResult() {
        const sessionId = sessionInput.value.trim();
        if (!sessionId) {
            showError('请输入会话ID');
            return;
        }

        fetch(`/api/practice/result/${sessionId}`)
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    renderResult(data.result);
                } else {
                    showError(data.error);
                }
            })
            .catch(() => showError('网络错误'));
    }

    function renderResult(result) {
        const correctPct = result.accuracy;
        const wrongPct = 100 - correctPct;

        let html = `
            <div class="stats-grid">
                <div class="stat-item">
                    <div class="stat-value">${result.score}</div>
                    <div class="stat-label">得分</div>
                </div>
                <div class="stat-item">
                    <div class="stat-value">${result.correct_count}</div>
                    <div class="stat-label">正确数</div>
                </div>
                <div class="stat-item">
                    <div class="stat-value">${result.wrong_count}</div>
                    <div class="stat-label">错误数</div>
                </div>
                <div class="stat-item">
                    <div class="stat-value">${result.accuracy}%</div>
                    <div class="stat-label">正确率</div>
                </div>
                <div class="stat-item">
                    <div class="stat-value" style="font-size:1.8em">${result.grade}</div>
                    <div class="stat-label">等级</div>
                </div>
            </div>
        `;

        if (result.wrong_answers && result.wrong_answers.length > 0) {
            html += '<h3 style="margin:15px 0 10px;">错题列表</h3>';
            html += '<div class="questions-grid">';
            result.wrong_answers.forEach((a, i) => {
                html += `<div class="question-item" style="border-left-color:#e74c3c">
                    ${a.operand1} ${a.operator} ${a.operand2} = ${a.correct_answer}
                    <br><small style="color:#e74c3c">你的答案: ${a.user_answer}</small>
                </div>`;
            });
            html += '</div>';
        } else if (result.is_perfect) {
            html += '<p style="text-align:center;color:#11998e;font-size:1.3em;margin:15px 0;">全部正确！</p>';
        }

        resultContent.innerHTML = html;
    }
})();
