/**
 * 实验1：模块化软件构造 - 前端交互脚本
 *
 * 功能：
 *   - 通过 fetch API 调用后端接口生成题目
 *   - 动态渲染题目表格（每行5题）
 *   - 切换显示/隐藏答案
 */

/** 当前题目数据缓存 */
let currentQuestions = [];
/** 是否正在显示答案 */
let showingAnswer = false;
/** 当前题目数量 */
let currentCount = 50;

/**
 * 生成练习题
 * 从后端API获取题目数据并渲染到页面
 */
async function generateExercise() {
    const countSelect = document.getElementById('question-count');
    currentCount = parseInt(countSelect.value);
    const btnGenerate = document.getElementById('btn-generate');
    const btnToggle = document.getElementById('btn-toggle');
    const container = document.getElementById('exercise-container');
    const statusBar = document.getElementById('status-bar');
    const statusText = document.getElementById('status-text');

    // 更新按钮状态
    btnGenerate.disabled = true;
    btnGenerate.innerHTML = '<span class="btn-icon">&#9881;</span> 生成中...';

    // 显示加载状态
    statusBar.style.display = 'block';
    statusText.textContent = `正在生成 ${currentCount} 道练习题...`;

    try {
        // 调用API获取题目（不返回答案）
        const response = await fetch(`/api/generate?count=${currentCount}&show_answer=0`);
        const data = await response.json();

        currentQuestions = data.questions;
        showingAnswer = false;

        // 显示成功状态
        statusText.textContent = `已生成 ${data.count} 道练习题！`;

        // 渲染题目表格
        renderExerciseTable(currentQuestions, false);

        // 启用切换按钮，重置文字
        btnToggle.disabled = false;
        btnToggle.innerHTML = '<span class="btn-icon">&#128065;</span> 显示答案';

    } catch (error) {
        statusText.textContent = '生成失败，请重试！';
        console.error('API Error:', error);
    } finally {
        btnGenerate.disabled = false;
        btnGenerate.innerHTML = '<span class="btn-icon">&#9881;</span> 生成练习题';
    }
}

/**
 * 渲染题目表格
 * 每行显示5道题
 *
 * @param {Array} questions - 题目数组
 * @param {boolean} showAnswer - 是否显示答案
 */
function renderExerciseTable(questions, showAnswer) {
    const container = document.getElementById('exercise-container');
    const itemsPerRow = 5;

    let html = '<table class="exercise-table"><tbody>';

    for (let i = 0; i < questions.length; i += itemsPerRow) {
        html += '<tr>';
        for (let j = i; j < i + itemsPerRow && j < questions.length; j++) {
            const q = questions[j];
            const answerCell = showAnswer
                ? ` = <span class="answer-value">${q.answer}</span>`
                : ' = ___';
            const cellClass = showAnswer ? 'answer-shown' : 'answer-hidden';

            html += `<td class="${cellClass}">
                ${q.operand1} ${q.operator} ${q.operand2} ${answerCell}
            </td>`;
        }
        // 填充空单元格以保持表格整齐
        for (let j = questions.length; j < i + itemsPerRow; j++) {
            html += '<td style="visibility:hidden;"></td>';
        }
        html += '</tr>';
    }

    html += '</tbody></table>';

    // 添加统计信息
    const addCount = questions.filter(q => q.operator === '+').length;
    const subCount = questions.filter(q => q.operator === '-').length;
    html += `<div class="summary-bar">
        共 ${questions.length} 道题 | 加法 ${addCount} 道 | 减法 ${subCount} 道
    </div>`;

    container.innerHTML = html;
}

/**
 * 切换答案显示/隐藏
 */
function toggleAnswer() {
    const btnToggle = document.getElementById('btn-toggle');

    if (currentQuestions.length === 0) return;

    showingAnswer = !showingAnswer;

    if (showingAnswer) {
        btnToggle.innerHTML = '<span class="btn-icon">&#128064;</span> 隐藏答案';
        btnToggle.classList.add('btn-secondary-active');
    } else {
        btnToggle.innerHTML = '<span class="btn-icon">&#128065;</span> 显示答案';
        btnToggle.classList.remove('btn-secondary-active');
    }

    renderExerciseTable(currentQuestions, showingAnswer);
}
