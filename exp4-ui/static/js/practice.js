/**
 * 实验4：交互练习页面脚本
 *
 * 交互设计原则：
 *   - 简洁：清晰的题目展示和输入
 *   - 反馈：即时对错反馈 + 动画
 *   - 容错：空答案提示、重复提交检查
 */

let sessionId = null;
let currentQuestionData = null;
let questionNumber = 0;
let totalQuestions = 0;

// 获取DOM元素
const setupPanel = document.getElementById('setup-panel');
const practicePanel = document.getElementById('practice-panel');
const completionPanel = document.getElementById('completion-panel');
const answerInput = document.getElementById('answer-input');
const btnSubmit = document.getElementById('btn-submit');
const feedbackArea = document.getElementById('feedback-area');

/**
 * 开始新的交互练习
 */
async function startNewPractice() {
    // 检查是否有从生成页面传来的数据
    const practiceDataStr = sessionStorage.getItem('practiceData');
    let requestBody = {};

    if (practiceDataStr) {
        const practiceData = JSON.parse(practiceDataStr);
        requestBody = {
            questions: practiceData.questions.map(q => ({
                operand1: q.operand1,
                operand2: q.operand2,
                operator: q.operator
            }))
        };
        sessionStorage.removeItem('practiceData');
    } else {
        const type = document.getElementById('practice-type').value;
        const count = parseInt(document.getElementById('question-count').value);
        requestBody = { count, type };
    }

    const btnStart = document.getElementById('btn-start');
    btnStart.disabled = true;
    btnStart.textContent = '准备中...';

    try {
        const resp = await fetch('/api/practice/start', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(requestBody)
        });
        const data = await resp.json();

        if (!data.success) {
            alert('启动练习失败: ' + data.error);
            return;
        }

        sessionId = data.session_id;
        totalQuestions = data.state.total;

        // 切换到练习面板
        setupPanel.style.display = 'none';
        practicePanel.style.display = 'block';
        completionPanel.style.display = 'none';

        // 显示第一道题
        showQuestion(data.state);
        updateProgress(data.state);

    } catch (e) {
        alert('启动失败: ' + e.message);
    } finally {
        btnStart.disabled = false;
        btnStart.textContent = '开始练习';
    }
}

/**
 * 显示当前题目
 */
function showQuestion(state) {
    if (state.is_finished || !state.current_question) {
        finishPractice();
        return;
    }

    currentQuestionData = state.current_question;
    questionNumber = state.current_index + 1;

    document.getElementById('question-number').textContent =
        `第 ${questionNumber} 题 / 共 ${state.total} 题`;
    document.getElementById('question-text').textContent =
        `${currentQuestionData.operand1} ${currentQuestionData.operator} ${currentQuestionData.operand2} = ?`;

    // 清空输入框并聚焦
    answerInput.value = '';
    answerInput.focus();
    feedbackArea.style.display = 'none';

    // 更新分数显示
    if (state.correct_count > 0 || state.wrong_count > 0) {
        document.getElementById('score-display').textContent =
            `正确: ${state.correct_count} | 错误: ${state.wrong_count}`;
    }
}

/**
 * 更新进度条
 */
function updateProgress(state) {
    document.getElementById('progress-text').textContent = state.progress_text;
    document.getElementById('progress-fill').style.width = state.progress + '%';
}

/**
 * 提交答案
 */
async function submitAnswer() {
    if (!sessionId) return;

    const answer = answerInput.value.trim();

    // 交互设计：容错处理 - 空答案
    if (answer === '') {
        shakeElement(answerInput);
        answerInput.placeholder = '请先输入答案！';
        return;
    }

    btnSubmit.disabled = true;
    btnSubmit.textContent = '提交中...';
    answerInput.disabled = true;

    try {
        const resp = await fetch('/api/practice/submit', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ session_id: sessionId, answer: answer })
        });
        const data = await resp.json();

        if (!data.success) {
            alert('提交失败: ' + data.error);
            return;
        }

        // 显示反馈
        showFeedback(data);
        updateProgress(data.state);

        if (data.is_finished) {
            // 延迟后显示完成面板
            setTimeout(() => finishPractice(), 1500);
        } else {
            // 延迟后显示下一题
            setTimeout(() => {
                feedbackArea.style.display = 'none';
                answerInput.disabled = false;
                btnSubmit.disabled = false;
                btnSubmit.textContent = '确认提交';
                showQuestion(data.state);
            }, 1000);
        }

    } catch (e) {
        alert('提交失败: ' + e.message);
    } finally {
        if (!completionPanel.style.display || completionPanel.style.display === 'none') {
            btnSubmit.disabled = false;
            btnSubmit.textContent = '确认提交';
            answerInput.disabled = false;
        }
    }
}

/**
 * 显示答题反馈（动画）
 */
function showFeedback(data) {
    feedbackArea.style.display = 'block';
    const content = document.getElementById('feedback-content');

    if (data.is_correct) {
        content.innerHTML = `<div class="feedback-correct correct-animation">${data.feedback}</div>`;
    } else {
        content.innerHTML = `<div class="feedback-wrong wrong-animation">${data.feedback}</div>`;
    }
}

/**
 * 完成练习，显示结果
 */
async function finishPractice() {
    practicePanel.style.display = 'none';
    completionPanel.style.display = 'block';
    answerInput.disabled = true;
    btnSubmit.disabled = true;

    try {
        const resp = await fetch(`/api/practice/result/${sessionId}`);
        const data = await resp.json();

        if (!data.success) {
            document.getElementById('completion-panel').innerHTML =
                '<div class="message-box message-error">获取结果失败</div>';
            return;
        }

        const result = data.result;
        document.getElementById('final-score').textContent = result.score + '分';
        document.getElementById('final-grade').textContent = '等级：' + result.grade;

        if (result.is_perfect) {
            document.getElementById('result-icon').textContent = '🎉';
        } else if (result.score >= 80) {
            document.getElementById('result-icon').textContent = '👍';
        } else if (result.score >= 60) {
            document.getElementById('result-icon').textContent = '💪';
        } else {
            document.getElementById('result-icon').textContent = '📚';
        }

        // 统计
        document.getElementById('completion-stats').innerHTML = `
            <div class="stat-item"><div class="stat-value">${result.total}</div><div class="stat-label">总题数</div></div>
            <div class="stat-item"><div class="stat-value" style="color:#11998e;">${result.correct_count}</div><div class="stat-label">正确</div></div>
            <div class="stat-item"><div class="stat-value" style="color:#c23152;">${result.wrong_count}</div><div class="stat-label">错误</div></div>
            <div class="stat-item"><div class="stat-value">${result.accuracy}%</div><div class="stat-label">正确率</div></div>
        `;

        // 详情
        let detailsHtml = '<h4 style="margin-bottom:12px;color:#444;">答题详情</h4>';
        detailsHtml += '<table class="result-table">';
        detailsHtml += '<tr><th>题号</th><th>题目</th><th>正确答案</th><th>你的答案</th><th>结果</th></tr>';

        result.answers.forEach((a, i) => {
            const rowClass = a.is_correct ? 'correct-row' : 'wrong-row';
            const badge = a.is_correct
                ? '<span class="correct-badge">正确</span>'
                : '<span class="wrong-badge">错误</span>';
            detailsHtml += `<tr class="${rowClass}">
                <td>${i + 1}</td>
                <td>${a.operand1} ${a.operator} ${a.operand2}=</td>
                <td>${a.correct_answer}</td>
                <td>${a.user_answer}</td>
                <td>${badge}</td>
            </tr>`;
        });
        detailsHtml += '</table>';

        // 错误题目
        if (result.wrong_answers.length > 0) {
            detailsHtml += '<h4 style="margin-top:16px;color:#c23152;">需要复习的题目：</h4>';
            detailsHtml += '<table class="result-table">';
            detailsHtml += '<tr><th>题目</th><th>正确答案</th><th>你的答案</th></tr>';
            result.wrong_answers.forEach(w => {
                detailsHtml += `<tr class="wrong-row">
                    <td>${w.operand1} ${w.operator} ${w.operand2}=</td>
                    <td style="color:#11998e;font-weight:700;">${w.correct_answer}</td>
                    <td style="color:#c23152;">${w.user_answer}</td>
                </tr>`;
            });
            detailsHtml += '</table>';
        }

        document.getElementById('completion-details').innerHTML = detailsHtml;

        // 保存会话ID到sessionStorage供结果页面使用
        sessionStorage.setItem('lastSessionId', sessionId);

    } catch (e) {
        console.error('获取结果失败:', e);
    }
}

/**
 * 重新开始练习
 */
function restartPractice() {
    sessionId = null;
    currentQuestionData = null;
    completionPanel.style.display = 'none';
    setupPanel.style.display = 'block';
    answerInput.disabled = false;
    btnSubmit.disabled = false;
    btnSubmit.textContent = '确认提交';
}

/**
 * 按下回车提交答案
 */
answerInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
        e.preventDefault();
        if (!btnSubmit.disabled && sessionId) {
            submitAnswer();
        }
    }
});

/**
 * 抖动动画（错误反馈）
 */
function shakeElement(el) {
    el.style.animation = 'none';
    el.offsetHeight; // 触发回流
    el.style.animation = 'shake 0.5s ease';
    setTimeout(() => { el.style.animation = ''; }, 500);
}
