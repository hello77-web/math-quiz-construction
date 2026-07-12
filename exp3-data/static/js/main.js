/**
 * 实验3：数据处理的软件构造 - 前端交互脚本
 *
 * 功能：
 *   - 生成练习题并展示
 *   - 下载CSV文件
 *   - 上传CSV文件自动判题
 *   - 在线答题并提交判题
 *   - 结果可视化展示
 */

/** 当前题目数据缓存 */
let currentQuestions = [];
/** 当前生成的练习参数 */
let currentParams = { count: 20, type: 'mix' };
/** 当前选中的文件 */
let selectedFile = null;

// ========================================
// 标签切换
// ========================================

function switchTab(tabName) {
    // 切换标签按钮状态
    document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
    document.querySelectorAll('.tab-panel').forEach(panel => panel.classList.remove('active'));

    // 找到对应的按钮和面板
    const buttons = document.querySelectorAll('.tab-btn');
    if (tabName === 'generate') buttons[0].classList.add('active');
    else if (tabName === 'upload') buttons[1].classList.add('active');
    else if (tabName === 'batch') buttons[2].classList.add('active');

    document.getElementById('tab-' + tabName).classList.add('active');
}

// ========================================
// 生成练习题
// ========================================

async function generateExercise() {
    const typeSelect = document.getElementById('practice-type');
    const countSelect = document.getElementById('question-count');
    const btnDownload = document.getElementById('btn-download');
    const container = document.getElementById('exercise-container');

    currentParams.type = typeSelect.value;
    currentParams.count = parseInt(countSelect.value);

    // 显示加载状态
    container.innerHTML = `
        <div class="placeholder">
            <div class="placeholder-icon">&#9881;</div>
            <p>正在生成练习题...</p>
        </div>
    `;

    try {
        const response = await fetch(
            `/api/generate?count=${currentParams.count}&type=${currentParams.type}`
        );
        const data = await response.json();

        if (!data.success) {
            showMessage(container, data.error, 'error');
            return;
        }

        currentQuestions = data.questions;

        // 渲染题目表格（含答案输入框）
        renderExerciseTable(currentQuestions);

        // 显示下载按钮
        btnDownload.style.display = 'inline-flex';

        // 状态信息
        const summaryHtml = `
            <div style="text-align:center;margin-top:12px;color:#888;font-size:0.9rem;">
                共 ${data.count} 道题 | 加法 ${data.add_count} 道 | 减法 ${data.sub_count} 道 | ${data.type_name}
            </div>
        `;
        container.insertAdjacentHTML('beforeend', summaryHtml);

    } catch (error) {
        showMessage(container, '生成失败，请重试！', 'error');
        console.error('API Error:', error);
    }
}

function renderExerciseTable(questions) {
    const container = document.getElementById('exercise-container');
    const itemsPerRow = 5;

    let html = '<table class="exercise-table"><tbody>';

    for (let i = 0; i < questions.length; i += itemsPerRow) {
        html += '<tr>';
        for (let j = i; j < i + itemsPerRow && j < questions.length; j++) {
            const q = questions[j];
            html += `<td>
                <span class="q-num">${j + 1}.</span>
                ${q.operand1} ${q.operator} ${q.operand2} =
                <span class="q-answer">${q.answer}</span>
            </td>`;
        }
        html += '</tr>';
    }

    html += '</tbody></table>';
    container.innerHTML = html;
}

async function downloadCSV() {
    if (currentQuestions.length === 0) return;

    try {
        const response = await fetch(
            `/api/download?count=${currentParams.count}&type=${currentParams.type}&with_answers=1`
        );

        if (!response.ok) {
            const data = await response.json();
            alert('下载失败: ' + (data.error || '未知错误'));
            return;
        }

        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;

        const typeNames = { add: '加法', sub: '减法', mix: '加减混合' };
        a.download = `口算练习_${typeNames[currentParams.type]}_${currentParams.count}题.csv`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        window.URL.revokeObjectURL(url);

    } catch (error) {
        alert('下载失败: ' + error.message);
    }
}

// ========================================
// 上传CSV判题
// ========================================

// 点击上传区域触发文件选择
document.addEventListener('DOMContentLoaded', () => {
    const uploadArea = document.getElementById('upload-area');
    const fileInput = document.getElementById('file-input');

    if (uploadArea) {
        uploadArea.addEventListener('click', () => fileInput.click());

        // 拖拽支持
        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('drag-over');
        });

        uploadArea.addEventListener('dragleave', () => {
            uploadArea.classList.remove('drag-over');
        });

        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('drag-over');
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                fileInput.files = files;
                handleFileSelect({ target: { files: files } });
            }
        });
    }
});

function handleFileSelect(event) {
    const file = event.target.files[0];
    if (!file) return;

    // 验证文件类型
    if (!file.name.toLowerCase().endsWith('.csv')) {
        alert('请选择CSV文件！');
        return;
    }

    if (file.size > 16 * 1024 * 1024) {
        alert('文件过大，最大支持16MB！');
        return;
    }

    selectedFile = file;

    // 显示文件信息
    const fileInfo = document.getElementById('file-info');
    fileInfo.style.display = 'block';
    fileInfo.innerHTML = `
        <div class="file-info">
            <span>&#128196; ${file.name} (${formatFileSize(file.size)})</span>
            <button class="btn btn-danger" onclick="clearFile()" style="padding:6px 12px;font-size:0.85rem;">
                移除
            </button>
        </div>
    `;

    // 显示判题按钮
    document.getElementById('btn-grade').style.display = 'inline-flex';
}

function clearFile() {
    selectedFile = null;
    document.getElementById('file-input').value = '';
    document.getElementById('file-info').style.display = 'none';
    document.getElementById('btn-grade').style.display = 'none';
    document.getElementById('result-container').style.display = 'none';
}

async function uploadAndGrade() {
    if (!selectedFile) {
        alert('请先选择CSV文件！');
        return;
    }

    const btnGrade = document.getElementById('btn-grade');
    const progress = document.getElementById('upload-progress');
    const progressFill = document.getElementById('progress-fill');
    const resultContainer = document.getElementById('result-container');

    btnGrade.disabled = true;
    btnGrade.textContent = '判题中...';
    progress.style.display = 'block';
    progressFill.style.width = '50%';

    try {
        const formData = new FormData();
        formData.append('file', selectedFile);

        const response = await fetch('/api/grade', {
            method: 'POST',
            body: formData
        });

        progressFill.style.width = '100%';

        const data = await response.json();

        if (!data.success) {
            showResultError(resultContainer, data.error);
            return;
        }

        // 渲染评分结果
        renderGradeResult(data.result, data.saved_path);

    } catch (error) {
        showResultError(resultContainer, '判题失败: ' + error.message);
    } finally {
        btnGrade.disabled = false;
        btnGrade.textContent = '开始判题';
        setTimeout(() => {
            progress.style.display = 'none';
            progressFill.style.width = '0%';
        }, 500);
    }
}

// ========================================
// 在线答题
// ========================================

function renderOnlineAnswerArea() {
    const area = document.getElementById('online-answer-area');

    // 如果还没有生成题目
    if (currentQuestions.length === 0) {
        area.innerHTML = `
            <div class="placeholder">
                <div class="placeholder-icon">&#9997;</div>
                <p>请先在"生成练习"标签生成题目</p>
            </div>
        `;
        return;
    }

    // 渲染答题表单
    let html = '<div class="card">';
    html += '<h3 class="section-title">请填入答案</h3>';
    html += '<table class="exercise-table"><tbody>';

    const itemsPerRow = 4;
    for (let i = 0; i < currentQuestions.length; i += itemsPerRow) {
        html += '<tr>';
        for (let j = i; j < i + itemsPerRow && j < currentQuestions.length; j++) {
            const q = currentQuestions[j];
            html += `<td>
                ${j + 1}. ${q.operand1} ${q.operator} ${q.operand2} =
                <input type="number" class="answer-input" id="ans-${j}"
                       placeholder="?" data-index="${j}">
            </td>`;
        }
        html += '</tr>';
    }

    html += '</tbody></table></div>';
    area.innerHTML = html;

    // 自动聚焦第一个输入框
    setTimeout(() => {
        const firstInput = document.getElementById('ans-0');
        if (firstInput) firstInput.focus();
    }, 100);

    // 回车自动跳转到下一个输入框
    document.querySelectorAll('.answer-input').forEach(input => {
        input.addEventListener('keydown', (e) => {
            if (e.key === 'Enter') {
                e.preventDefault();
                const index = parseInt(input.dataset.index) + 1;
                const next = document.getElementById('ans-' + index);
                if (next) {
                    next.focus();
                } else {
                    onlineGrade();
                }
            }
        });
    });
}

// 切换到在线答题标签时自动渲染
const originalSwitchTab = switchTab;
switchTab = function(tabName) {
    originalSwitchTab(tabName);
    if (tabName === 'batch') {
        renderOnlineAnswerArea();
    }
};

async function onlineGrade() {
    if (currentQuestions.length === 0) {
        alert('请先生成练习题！');
        return;
    }

    // 收集用户答案
    const answers = [];
    for (let i = 0; i < currentQuestions.length; i++) {
        const input = document.getElementById('ans-' + i);
        if (input && input.value.trim() !== '') {
            answers.push(parseInt(input.value));
        } else {
            answers.push(null);
        }
    }

    // 检查是否所有答案都已填写
    const filledCount = answers.filter(a => a !== null).length;
    if (filledCount < currentQuestions.length) {
        const confirmed = confirm(
            `还有 ${currentQuestions.length - filledCount} 道题未作答，`
            + '未作答的题目将计为错误。确定提交吗？'
        );
        if (!confirmed) return;
    }

    const btnGrade = document.getElementById('btn-online-grade');
    btnGrade.disabled = true;
    btnGrade.textContent = '判题中...';

    const resultContainer = document.getElementById('online-result-container');

    try {
        // 构造提交数据
        const submitData = {
            questions: currentQuestions.map(q => ({
                operand1: q.operand1,
                operand2: q.operand2,
                operator: q.operator
            })),
            answers: answers.map(a => a !== null ? a : 0)
        };

        const response = await fetch('/api/grade-batch', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(submitData)
        });

        const data = await response.json();

        if (!data.success) {
            showResultError(resultContainer, data.error);
            return;
        }

        renderOnlineResult(data.result, answers);

    } catch (error) {
        showResultError(resultContainer, '判题失败: ' + error.message);
    } finally {
        btnGrade.disabled = false;
        btnGrade.textContent = '提交答案并判题';
    }
}

// ========================================
// 结果渲染
// ========================================

function renderGradeResult(resultData, savedPath) {
    const container = document.getElementById('result-container');
    container.style.display = 'block';

    let html = '<div class="result-card">';

    // 统计头部
    html += '<div class="result-header">';
    html += `<div class="result-score">${resultData.score}分</div>`;
    html += `<div class="result-grade">等级：${getGradeText(resultData.score)}</div>`;
    html += '</div>';

    // 统计信息
    html += '<div class="result-stats">';
    html += `<div class="stat-item"><div class="stat-value">${resultData.total}</div><div class="stat-label">总题数</div></div>`;
    html += `<div class="stat-item"><div class="stat-value" style="color:#11998e;">${resultData.correct_count}</div><div class="stat-label">正确</div></div>`;
    html += `<div class="stat-item"><div class="stat-value" style="color:#cb2d3e;">${resultData.wrong_count}</div><div class="stat-label">错误</div></div>`;
    html += `<div class="stat-item"><div class="stat-value">${resultData.accuracy}%</div><div class="stat-label">正确率</div></div>`;
    html += '</div>';

    // 答题详情
    html += '<div class="result-details">';
    html += '<h4 style="margin-bottom:12px;color:#444;">答题详情</h4>';
    html += '<table class="result-table">';
    html += '<tr><th>题号</th><th>题目</th><th>正确答案</th><th>你的答案</th><th>结果</th></tr>';

    resultData.answers.forEach((a, i) => {
        const rowClass = a.is_correct ? 'correct-row' : 'wrong-row';
        const badge = a.is_correct
            ? '<span class="correct-badge">正确</span>'
            : '<span class="wrong-badge">错误</span>';
        html += `<tr class="${rowClass}">
            <td>${i + 1}</td>
            <td>${a.operand1} ${a.operator} ${a.operand2} =</td>
            <td>${a.correct_answer}</td>
            <td>${a.user_answer}</td>
            <td>${badge}</td>
        </tr>`;
    });

    html += '</table>';
    html += '</div>';

    // 保存路径
    if (savedPath) {
        html += `<div style="margin-top:16px;color:#888;font-size:0.85rem;">
            结果已保存至: ${savedPath}
        </div>`;
    }

    html += '</div>';
    container.innerHTML = html;
}

function renderOnlineResult(resultData, userAnswers) {
    const container = document.getElementById('online-result-container');
    container.style.display = 'block';

    // 在答题区域高亮对错
    resultData.answers.forEach((a, i) => {
        const input = document.getElementById('ans-' + i);
        if (input) {
            input.style.borderColor = a.is_correct ? '#11998e' : '#cb2d3e';
            input.style.backgroundColor = a.is_correct
                ? 'rgba(56,239,125,0.1)'
                : 'rgba(239,71,58,0.1)';
            if (!a.is_correct) {
                input.title = '正确答案: ' + a.correct_answer;
            }
        }
    });

    // 渲染结果统计
    let html = '<div class="result-card">';
    html += '<div class="result-header">';
    html += `<div class="result-score">${resultData.score}分</div>`;
    html += `<div class="result-grade">等级：${getGradeText(resultData.score)}</div>`;
    html += '</div>';

    html += '<div class="result-stats">';
    html += `<div class="stat-item"><div class="stat-value">${resultData.total}</div><div class="stat-label">总题数</div></div>`;
    html += `<div class="stat-item"><div class="stat-value" style="color:#11998e;">${resultData.correct_count}</div><div class="stat-label">正确</div></div>`;
    html += `<div class="stat-item"><div class="stat-value" style="color:#cb2d3e;">${resultData.wrong_count}</div><div class="stat-label">错误</div></div>`;
    html += `<div class="stat-item"><div class="stat-value">${resultData.accuracy}%</div><div class="stat-label">正确率</div></div>`;
    html += '</div>';

    // 错误题目汇总
    if (resultData.wrong_answers && resultData.wrong_answers.length > 0) {
        html += '<div style="margin-top:16px;">';
        html += '<h4 style="color:#cb2d3e;margin-bottom:8px;">需要复习的题目：</h4>';
        html += '<table class="result-table">';
        html += '<tr><th>题目</th><th>正确答案</th><th>你的答案</th></tr>';
        resultData.wrong_answers.forEach(w => {
            html += `<tr class="wrong-row">
                <td>${w.operand1} ${w.operator} ${w.operand2} =</td>
                <td style="color:#11998e;font-weight:700;">${w.correct_answer}</td>
                <td style="color:#cb2d3e;">${w.user_answer}</td>
            </tr>`;
        });
        html += '</table></div>';
    }

    html += '</div>';
    container.innerHTML = html;
}

// ========================================
// 辅助函数
// ========================================

function showMessage(container, message, type) {
    const types = {
        'success': 'message-success',
        'error': 'message-error',
        'info': 'message-info'
    };
    container.innerHTML = `<div class="message-box ${types[type] || 'message-info'}">${message}</div>`;
}

function showResultError(container, message) {
    container.style.display = 'block';
    container.innerHTML = `<div class="message-box message-error">判题失败: ${message}</div>`;
}

function getGradeText(score) {
    if (score >= 90) return '优秀';
    if (score >= 80) return '良好';
    if (score >= 70) return '中等';
    if (score >= 60) return '及格';
    return '不及格';
}

function formatFileSize(bytes) {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
}
