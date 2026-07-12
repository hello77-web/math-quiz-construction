/* ============================================================
   实验8：移动端练习 JavaScript
   ============================================================ */

let mQuestions = [];
let mIndex = 0;
let mAnswers = [];

function startMobilePractice() {
    const type = document.getElementById('mTypeSelect').value;
    const count = parseInt(document.getElementById('mCountSelect').value);

    // 通过移动端适配器获取简化格式数据
    fetch(`/api/exercise?type=${type}&count=${count}&platform=mobile`)
        .then(r => r.json())
        .then(data => {
            if (data.success) {
                const exerciseData = data.data;
                // 移动端格式：items数组，每项 {n, q, a}
                mQuestions = exerciseData.items;
                mIndex = 0;
                mAnswers = [];
                document.getElementById('mobileSetup').style.display = 'none';
                document.getElementById('mobilePractice').style.display = 'block';
                document.getElementById('mobileResult').style.display = 'none';
                document.getElementById('mTotalCount').textContent = exerciseData.total;
                showMobileQuestion();
            } else {
                alert('获取题目失败: ' + data.error);
            }
        })
        .catch(err => alert('请求失败: ' + err));
}

function showMobileQuestion() {
    if (mIndex >= mQuestions.length) {
        finishMobilePractice();
        return;
    }

    const q = mQuestions[mIndex];
    document.getElementById('mCurrentIndex').textContent = mIndex + 1;
    document.getElementById('mProgressFill').style.width =
        (mIndex / mQuestions.length * 100) + '%';
    // 移动端紧凑格式：q = "15+23="
    document.getElementById('mQuestionDisplay').textContent = q.q + '?';

    const input = document.getElementById('mAnswerInput');
    input.value = '';
    input.focus();

    const feedback = document.getElementById('mFeedback');
    feedback.textContent = '';
    feedback.className = 'mobile-feedback';
}

function submitMobileAnswer() {
    const input = document.getElementById('mAnswerInput');
    const value = input.value.trim();
    if (value === '') {
        alert('请输入答案');
        return;
    }
    mAnswers.push(parseInt(value));
    mIndex++;
    showMobileQuestion();
}

function finishMobilePractice() {
    document.getElementById('mProgressFill').style.width = '100%';
    document.getElementById('mobilePractice').style.display = 'none';
    document.getElementById('mobileResult').style.display = 'block';

    // 本地批改（移动端适配器返回的数据包含答案）
    let correct = 0;
    let wrong = 0;
    for (let i = 0; i < mQuestions.length; i++) {
        if (mAnswers[i] === mQuestions[i].a) {
            correct++;
        } else {
            wrong++;
        }
    }
    const score = Math.round((correct / mQuestions.length) * 100);
    const grades = [[90,'优秀'],[80,'良好'],[70,'中等'],[60,'及格']];
    let grade = '不及格';
    for (const [threshold, g] of grades) {
        if (score >= threshold) { grade = g; break; }
    }

    document.getElementById('mScore').textContent = score;
    document.getElementById('mCorrect').textContent = correct;
    document.getElementById('mWrong').textContent = wrong;
    document.getElementById('mGrade').textContent = grade;
}

function resetMobile() {
    document.getElementById('mobileSetup').style.display = 'block';
    document.getElementById('mobilePractice').style.display = 'none';
    document.getElementById('mobileResult').style.display = 'none';
}

// 回车提交
document.addEventListener('keydown', function(e) {
    if (e.key === 'Enter' && document.getElementById('mobilePractice') &&
        document.getElementById('mobilePractice').style.display !== 'none') {
        const input = document.getElementById('mAnswerInput');
        if (document.activeElement === input) {
            submitMobileAnswer();
        }
    }
});
