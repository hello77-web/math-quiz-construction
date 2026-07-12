/**
 * 实验4：生成练习页面脚本
 *
 * 功能：
 *   - 生成练习题并展示
 *   - 下载CSV文件
 *   - 跳转到交互练习
 */

let currentQuestions = [];
let currentParams = { count: 20, type: 'mix' };

async function generateExercise() {
    const typeSelect = document.getElementById('practice-type');
    const countSelect = document.getElementById('question-count');
    const btnGenerate = document.getElementById('btn-generate');
    const btnDownload = document.getElementById('btn-download');
    const btnStartPractice = document.getElementById('btn-start-practice');
    const container = document.getElementById('exercise-container');

    currentParams.type = typeSelect.value;
    currentParams.count = parseInt(countSelect.value);

    btnGenerate.disabled = true;
    btnGenerate.textContent = '生成中...';
    container.innerHTML = '<div class="placeholder"><div class="placeholder-icon">&#9881;</div><p>正在生成练习题...</p></div>';

    try {
        const resp = await fetch(`/api/generate?count=${currentParams.count}&type=${currentParams.type}`);
        const data = await resp.json();

        if (!data.success) {
            container.innerHTML = `<div class="message-box message-error">${data.error}</div>`;
            return;
        }

        currentQuestions = data.questions;
        renderExerciseTable(currentQuestions);
        btnDownload.style.display = 'inline-flex';
        btnStartPractice.style.display = 'inline-flex';

    } catch (e) {
        container.innerHTML = '<div class="message-box message-error">生成失败，请重试</div>';
        console.error(e);
    } finally {
        btnGenerate.disabled = false;
        btnGenerate.textContent = '生成练习题';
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
            html += `<td>${j + 1}. ${q.operand1} ${q.operator} ${q.operand2} = <strong>${q.answer}</strong></td>`;
        }
        html += '</tr>';
    }
    html += '</tbody></table>';

    const typeNames = { add: '加法', sub: '减法', mix: '加减混合' };
    html += `<div style="text-align:center;margin-top:12px;color:#888;font-size:0.9rem;">
        共 ${questions.length} 道题 | ${typeNames[currentParams.type] || ''}</div>`;

    container.innerHTML = html;
}

async function downloadCSV() {
    if (!currentQuestions.length) return;
    const resp = await fetch(`/api/download?count=${currentParams.count}&type=${currentParams.type}`);
    if (!resp.ok) { alert('下载失败'); return; }
    const blob = await resp.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    const typeNames = { add: '加法', sub: '减法', mix: '加减混合' };
    a.download = `口算练习_${typeNames[currentParams.type]}_${currentParams.count}题.csv`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
}

function startPractice() {
    if (!currentQuestions.length) { alert('请先生成练习题！'); return; }
    // 将会话数据保存到sessionStorage
    const practiceData = {
        questions: currentQuestions,
        type: currentParams.type,
        count: currentParams.count
    };
    sessionStorage.setItem('practiceData', JSON.stringify(practiceData));
    window.location.href = '/practice';
}
