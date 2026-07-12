/* 实验5：生成练习页面JS */
(function() {
    'use strict';

    let currentQuestions = [];

    // DOM元素
    const btnGenerate = document.getElementById('btn-generate');
    const btnDownload = document.getElementById('btn-download');
    const btnPractice = document.getElementById('btn-practice');
    const typeSelect = document.getElementById('type');
    const countInput = document.getElementById('count');
    const resultCard = document.getElementById('result-card');
    const questionsGrid = document.getElementById('questions-grid');
    const genInfo = document.getElementById('gen-info');
    const errorMsg = document.getElementById('error-msg');

    btnGenerate.addEventListener('click', generateQuestions);
    btnDownload.addEventListener('click', downloadCSV);
    btnPractice.addEventListener('click', startPractice);

    function showError(msg) {
        errorMsg.textContent = msg;
        errorMsg.style.display = 'block';
        setTimeout(() => { errorMsg.style.display = 'none'; }, 5000);
    }

    function generateQuestions() {
        const type = typeSelect.value;
        const count = countInput.value;

        fetch(`/api/generate?type=${type}&count=${count}`)
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    currentQuestions = data.questions;
                    renderQuestions(data);
                    genInfo.textContent = `共${data.count}题（加法${data.add_count}，减法${data.sub_count}）`;
                    resultCard.style.display = 'block';
                } else {
                    showError(data.error);
                }
            })
            .catch(() => showError('网络错误，请重试'));
    }

    function renderQuestions(data) {
        questionsGrid.innerHTML = '';
        data.questions.forEach((q, i) => {
            const div = document.createElement('div');
            div.className = 'question-item';
            div.textContent = `${i + 1}. ${q.operand1} ${q.operator} ${q.operand2} = ${q.answer}`;
            questionsGrid.appendChild(div);
        });
    }

    function downloadCSV() {
        const type = typeSelect.value;
        const count = countInput.value;
        window.location.href = `/api/download?type=${type}&count=${count}`;
    }

    function startPractice() {
        if (currentQuestions.length === 0) {
            showError('请先生成题目');
            return;
        }
        // 存入 sessionStorage 供练习页面使用
        sessionStorage.setItem('practice_questions', JSON.stringify(currentQuestions));
        window.location.href = '/practice';
    }
})();
