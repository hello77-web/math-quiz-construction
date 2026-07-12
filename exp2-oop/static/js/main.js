/**
 * 实验2：面向对象的软件构造 - 前端交互脚本
 *
 * 功能：
 *   - 通过 fetch API 调用后端面向对象构建的API
 *   - 动态渲染题目表格（每行5题）
 *   - 切换显示/隐藏答案
 *   - 展示设计模式应用信息
 */

/** 当前题目数据缓存 */
let currentQuestions = [];
/** 是否正在显示答案 */
let showingAnswer = false;
/** 当前题目数量 */
let currentCount = 50;

/**
 * 生成练习题
 * 从采用策略模式的OO后端API获取题目数据并渲染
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
    statusText.textContent = `正在使用策略模式生成 ${currentCount} 道练习题...`;

    try {
        // 调用API获取题目（不返回答案）
        const response = await fetch(`/api/generate?count=${currentCount}&show_answer=0`);
        const data = await response.json();

        currentQuestions = data.questions;
        showingAnswer = false;

        // 显示成功状态，包含设计信息
        statusText.textContent = `已生成 ${data.count} 道题！| 加法: ${data.add_count} | 减法: ${data.sub_count} | 策略: ${data.strategies.join('、')}`;

        // 渲染题目表格
        renderExerciseTable(currentQuestions, false);

        // 启用切换按钮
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
 * @param {Array} questionRows - 二维题目数组（每行5题）
 * @param {boolean} showAnswer - 是否显示答案
 */
function renderExerciseTable(questionRows, showAnswer) {
    const container = document.getElementById('exercise-container');
    const itemsPerRow = 5;

    let html = '<table class="exercise-table"><tbody>';

    // questionRows 已是二维数组 [ [5题], [5题], ... ]
    const flatQuestions = questionRows.flat();
    const addCount = flatQuestions.filter(q => q.operator === '+').length;
    const subCount = flatQuestions.filter(q => q.operator === '-').length;

    for (let i = 0; i < flatQuestions.length; i += itemsPerRow) {
        html += '<tr>';
        for (let j = i; j < i + itemsPerRow && j < flatQuestions.length; j++) {
            const q = flatQuestions[j];
            const answerCell = (showAnswer && q.answer !== undefined)
                ? ` = <span class="answer-value">${q.answer}</span>`
                : ' = ___';
            const cellClass = (showAnswer && q.answer !== undefined) ? 'answer-shown' : 'answer-hidden';

            html += `<td class="${cellClass}">
                ${q.operand1} ${q.operator} ${q.operand2} ${answerCell}
            </td>`;
        }
        // 填充空单元格
        for (let j = flatQuestions.length; j < i + itemsPerRow; j++) {
            html += '<td style="visibility:hidden;"></td>';
        }
        html += '</tr>';
    }

    html += '</tbody></table>';

    // OO风格统计信息
    html += `<div class="summary-bar">
        共 ${flatQuestions.length} 道题 | 加法 ${addCount} 道 | 减法 ${subCount} 道 | 设计模式：策略模式 + 迭代器模式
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
    } else {
        btnToggle.innerHTML = '<span class="btn-icon">&#128065;</span> 显示答案';
    }

    renderExerciseTable(currentQuestions, showingAnswer);
}
