/* ============================================================
   实验7：在线练习 JavaScript
   ============================================================ */

let currentQuestions = [];
let currentIndex = 0;
let userAnswers = [];
let currentStudentId = null;

function startPractice() {
    const studentSelect = document.getElementById('studentSelect');
    currentStudentId = studentSelect.value;
    if (!currentStudentId) {
        alert('请先选择学生');
        return;
    }

    const type = document.getElementById('typeSelect').value;
    const count = parseInt(document.getElementById('countSelect').value);

    fetch(`/api/questions?type=${type}&count=${count}`)
        .then(r => r.json())
        .then(data => {
            if (data.success) {
                currentQuestions = data.questions;
                currentIndex = 0;
                userAnswers = [];
                document.getElementById('practiceArea').style.display = 'block';
                document.getElementById('resultArea').style.display = 'none';
                document.getElementById('totalCount').textContent = data.count;
                showQuestion();
            } else {
                alert('获取题目失败: ' + data.error);
            }
        })
        .catch(err => alert('请求失败: ' + err));
}

function showQuestion() {
    if (currentIndex >= currentQuestions.length) {
        finishPractice();
        return;
    }

    const q = currentQuestions[currentIndex];
    document.getElementById('currentIndex').textContent = currentIndex + 1;
    document.getElementById('progressFill').style.width =
        (currentIndex / currentQuestions.length * 100) + '%';
    document.getElementById('questionDisplay').textContent =
        `${q.operand1} ${q.operator} ${q.operand2} = ?`;

    const input = document.getElementById('answerInput');
    input.value = '';
    input.focus();

    const feedback = document.getElementById('feedback');
    feedback.textContent = '';
    feedback.className = 'feedback';
}

function submitAnswer() {
    const input = document.getElementById('answerInput');
    const value = input.value.trim();
    if (value === '') {
        alert('请输入答案');
        return;
    }
    userAnswers.push(parseInt(value));
    currentIndex++;
    showQuestion();
}

function finishPractice() {
    document.getElementById('progressFill').style.width = '100%';
    document.getElementById('practiceArea').style.display = 'none';
    document.getElementById('resultArea').style.display = 'block';

    // 提交到服务器
    fetch('/api/submit', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            student_id: parseInt(currentStudentId),
            questions: currentQuestions,
            answers: userAnswers
        })
    })
    .then(r => r.json())
    .then(data => {
        if (data.success) {
            const result = data.result;
            document.getElementById('resultScore').textContent = result.score;
            document.getElementById('resultCorrect').textContent = result.correct_count;
            document.getElementById('resultWrong').textContent = result.wrong_count;
            document.getElementById('resultGrade').textContent = result.grade;

            // 显示错题
            const wrongEl = document.getElementById('wrongAnswers');
            if (result.wrong_answers && result.wrong_answers.length > 0) {
                let html = '<h4>错题回顾</h4>';
                result.wrong_answers.forEach(w => {
                    html += `<div class="wrong-item">${w.operand1} ${w.operator} ${w.operand2} = ${w.user_answer}（正确：${w.correct_answer}）</div>`;
                });
                wrongEl.innerHTML = html;
            } else {
                wrongEl.innerHTML = '<p style="color:#38a169;">全部正确！</p>';
            }
        } else {
            alert('提交失败: ' + data.error);
        }
    })
    .catch(err => alert('请求失败: ' + err));
}

// 回车提交
document.addEventListener('keydown', function(e) {
    if (e.key === 'Enter' && document.getElementById('practiceArea').style.display !== 'none') {
        const input = document.getElementById('answerInput');
        if (document.activeElement === input) {
            submitAnswer();
        }
    }
});
