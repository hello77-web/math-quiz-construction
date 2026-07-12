/* 实验5：交互练习页面JS */
(function() {
    'use strict';

    let sessionId = null;

    const setupCard = document.getElementById('setup-card');
    const practiceCard = document.getElementById('practice-card');
    const finishCard = document.getElementById('finish-card');
    const btnStart = document.getElementById('btn-start');
    const btnSubmit = document.getElementById('btn-submit');
    const btnRestart = document.getElementById('btn-restart');
    const answerInput = document.getElementById('answer-input');
    const qNumber = document.getElementById('q-number');
    const qContent = document.getElementById('q-content');
    const feedback = document.getElementById('feedback');
    const progressText = document.getElementById('progress-text');
    const progressFill = document.getElementById('progress-fill');
    const scoreText = document.getElementById('score-text');
    const errorMsg = document.getElementById('error-msg');
    const finishSummary = document.getElementById('finish-summary');

    btnStart.addEventListener('click', startPractice);
    btnSubmit.addEventListener('click', submitAnswer);
    btnRestart.addEventListener('click', () => {
        finishCard.style.display = 'none';
        setupCard.style.display = 'block';
    });
    answerInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') submitAnswer();
    });

    function showError(msg) {
        errorMsg.textContent = msg;
        errorMsg.style.display = 'block';
        setTimeout(() => { errorMsg.style.display = 'none'; }, 5000);
    }

    function startPractice() {
        const type = document.getElementById('p-type').value;
        const count = document.getElementById('p-count').value;

        const stored = sessionStorage.getItem('practice_questions');
        const body = stored ? { questions: JSON.parse(stored) } : { type, count: parseInt(count) };

        fetch('/api/practice/start', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body)
        })
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                sessionId = data.session_id;
                sessionStorage.removeItem('practice_questions');
                setupCard.style.display = 'none';
                practiceCard.style.display = 'block';
                renderState(data.state);
                answerInput.focus();
            } else {
                showError(data.error);
            }
        })
        .catch(() => showError('网络错误'));
    }

    function submitAnswer() {
        const answer = answerInput.value.trim();
        if (!answer) {
            answerInput.focus();
            return;
        }

        fetch('/api/practice/submit', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ session_id: sessionId, answer: parseInt(answer) })
        })
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                showFeedback(data);
                if (data.is_finished) {
                    setTimeout(() => showFinish(data.state), 1500);
                } else {
                    setTimeout(() => {
                        renderState(data.state);
                        answerInput.value = '';
                        answerInput.focus();
                    }, 1000);
                }
            } else {
                showError(data.error);
            }
        })
        .catch(() => showError('网络错误'));
    }

    function renderState(state) {
        if (!state.current_question) return;
        const q = state.current_question;
        qNumber.textContent = `第 ${state.current_index + 1} 题`;
        qContent.textContent = `${q.operand1} ${q.operator} ${q.operand2} = `;
        progressText.textContent = state.progress_text;
        progressFill.style.width = state.progress + '%';
        scoreText.textContent = `正确: ${state.correct_count} | 错误: ${state.wrong_count}`;
        feedback.style.display = 'none';
    }

    function showFeedback(data) {
        feedback.className = 'feedback ' + (data.is_correct ? 'correct' : 'wrong');
        feedback.textContent = data.feedback;
    }

    function showFinish(state) {
        practiceCard.style.display = 'none';
        finishCard.style.display = 'block';
        finishSummary.innerHTML = `
            <div class="stats-grid">
                <div class="stat-item">
                    <div class="stat-value">${state.correct_count}</div>
                    <div class="stat-label">正确</div>
                </div>
                <div class="stat-item">
                    <div class="stat-value">${state.wrong_count}</div>
                    <div class="stat-label">错误</div>
                </div>
                <div class="stat-item">
                    <div class="stat-value">${state.total}</div>
                    <div class="stat-label">总题数</div>
                </div>
            </div>
        `;
        const viewResultBtn = document.getElementById('btn-view-result');
        viewResultBtn.href = `/result?session_id=${sessionId}`;
    }
})();
