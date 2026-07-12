/**
 * 实验6：生成练习视图
 *
 * 负责生成题目并展示，可选择"生成并练习"直接进入练习。
 */

const GenerateView = {
    currentQuestions: [],

    /**
     * 初始化生成视图
     */
    init() {
        document.getElementById('btn-gen').addEventListener('click', () => this.generate());
        document.getElementById('btn-gen-practice').addEventListener('click', () => this.generateAndPractice());
    },

    /**
     * 生成题目
     */
    async generate() {
        const type = document.getElementById('gen-type').value;
        const count = document.getElementById('gen-count').value;

        try {
            const res = await fetch(`/api/generate?type=${type}&count=${count}`);
            const data = await res.json();

            if (data.success) {
                this.currentQuestions = data.questions;
                this.renderQuestions(data);
            } else {
                alert(data.error || '生成失败');
            }
        } catch (e) {
            alert('网络错误');
        }
    },

    /**
     * 渲染题目列表
     */
    renderQuestions(data) {
        const grid = document.getElementById('questions-list');
        grid.innerHTML = '';
        data.questions.forEach((q, i) => {
            const div = document.createElement('div');
            div.className = 'question-item';
            div.textContent = `${i + 1}. ${q.operand1} ${q.operator} ${q.operand2} = ${q.answer}`;
            grid.appendChild(div);
        });

        document.getElementById('gen-info').textContent =
            `共${data.count}题（加法${data.add_count}，减法${data.sub_count}）`;
        document.getElementById('gen-result').style.display = 'block';
    },

    /**
     * 生成并直接进入练习
     */
    async generateAndPractice() {
        await this.generate();
        if (this.currentQuestions.length > 0) {
            // 存入供练习视图使用
            App.pendingQuestions = this.currentQuestions;
            // 切换到练习视图（CustomEvent驱动页面导航）
            App.switchView('practice');
        }
    },

    /**
     * 获取当前生成的题目
     */
    getQuestions() {
        return this.currentQuestions;
    }
};
