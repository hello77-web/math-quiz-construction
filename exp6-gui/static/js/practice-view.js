/**
 * 实验6：交互练习视图（观察者）
 *
 * PracticeView 是观察者，监听练习事件更新题目显示。
 * 同时内部也维护一个Subject用于分发答题反馈。
 */

class PracticeView extends Observer {
    constructor() {
        super();
        this.sessionId = null;
        this.practiceSubject = new Subject();  // 本视图也可作为被观察者
    }

    /**
     * 观察者接口实现：接收事件通知
     * 监听ANSWER_SUBMITTED更新题目显示
     */
    update(eventType, data) {
        switch (eventType) {
            case EventType.ANSWER_SUBMITTED:
                this.onAnswerSubmitted(data);
                break;
            case EventType.ANSWER_CORRECT:
                this.showFeedback(true, data);
                break;
            case EventType.ANSWER_WRONG:
                this.showFeedback(false, data);
                break;
            case EventType.PRACTICE_COMPLETE:
                this.onComplete(data);
                break;
        }
    }

    /**
     * 初始化
     */
    init() {
        document.getElementById('btn-start-practice').addEventListener('click', () => this.start());
        document.getElementById('btn-submit-answer').addEventListener('click', () => this.submit());
        document.getElementById('btn-restart').addEventListener('click', () => this.reset());
        document.getElementById('btn-go-result').addEventListener('click', () => {
            App.switchView('result');
        });

        // 事件驱动：回车提交答案
        document.getElementById('prac-answer').addEventListener('keydown', (e) => {
            if (e.key === 'Enter') this.submit();
        });

        // 事件驱动：运算类型change事件
        document.getElementById('prac-type').addEventListener('change', (e) => {
            console.log('运算类型切换为:', e.target.value);
        });
    }

    /**
     * 开始练习
     */
    async start() {
        const setupPanel = document.getElementById('practice-setup');
        const areaPanel = document.getElementById('practice-area');
        const donePanel = document.getElementById('practice-done');

        let body;
        if (App.pendingQuestions && App.pendingQuestions.length > 0) {
            body = { questions: App.pendingQuestions };
            App.pendingQuestions = null;
        } else {
            const type = document.getElementById('prac-type').value;
            const count = parseInt(document.getElementById('prac-count').value);
            body = { type, count };
        }

        try {
            const res = await fetch('/api/practice/start', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(body)
            });
            const data = await res.json();

            if (data.success) {
                this.sessionId = data.session_id;
                setupPanel.style.display = 'none';
                areaPanel.style.display = 'block';
                donePanel.style.display = 'none';

                this.renderState(data.state);
                document.getElementById('prac-answer').focus();

                // 通知结果视图：练习开始
                ResultView.update(EventType.PRACTICE_STARTED, data.state);
            } else {
                alert(data.error || '启动失败');
            }
        } catch (e) {
            alert('网络错误');
        }
    }

    /**
     * 提交答案
     */
    async submit() {
        const input = document.getElementById('prac-answer');
        const answer = input.value.trim();
        if (!answer) {
            input.focus();
            return;
        }

        try {
            const res = await fetch('/api/practice/submit', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    session_id: this.sessionId,
                    answer: parseInt(answer)
                })
            });
            const data = await res.json();

            if (data.success) {
                // 构建事件数据
                const eventData = {
                    answer: {
                        is_correct: data.is_correct,
                        correct_answer: data.correct_answer,
                        user_answer: data.user_answer,
                        time_used: data.time_used
                    },
                    is_correct: data.is_correct,
                    time_used: data.time_used,
                    current_index: data.state.current_index,
                    session_state: data.state
                };

                // 通过观察者模式分发事件
                // 1. ANSWER_SUBMITTED（通知所有观察者）
                this.update(EventType.ANSWER_SUBMITTED, eventData);

                // 2. ANSWER_CORRECT 或 ANSWER_WRONG
                if (data.is_correct) {
                    this.update(EventType.ANSWER_CORRECT, eventData);
                } else {
                    this.update(EventType.ANSWER_WRONG, eventData);
                }

                // 3. 通知结果视图（观察者）
                ResultView.update(EventType.ANSWER_SUBMITTED, eventData);
                if (data.is_correct) {
                    ResultView.update(EventType.ANSWER_CORRECT, eventData);
                } else {
                    ResultView.update(EventType.ANSWER_WRONG, eventData);
                }

                // 4. 练习完成
                if (data.is_finished) {
                    this.update(EventType.PRACTICE_COMPLETE, {
                        session_state: data.state,
                        session_id: this.sessionId
                    });
                    ResultView.update(EventType.PRACTICE_COMPLETE, {
                        session_id: this.sessionId,
                        session_state: data.state
                    });
                }
            } else {
                alert(data.error || '提交失败');
            }
        } catch (e) {
            alert('网络错误');
        }
    }

    /**
     * 答案提交后更新题目显示
     */
    onAnswerSubmitted(data) {
        const state = data.session_state;
        if (!state.is_finished && state.current_question) {
            // 延迟切换到下一题
            setTimeout(() => {
                this.renderState(state);
                document.getElementById('prac-answer').value = '';
                document.getElementById('prac-answer').focus();
            }, 800);
        }
    }

    /**
     * 显示反馈
     */
    showFeedback(isCorrect, data) {
        const feedback = document.getElementById('prac-feedback');
        feedback.className = 'feedback-box show ' + (isCorrect ? 'correct' : 'wrong');

        const state = data.session_state || {};
        const q = state.current_question;
        if (isCorrect) {
            feedback.textContent = '正确！';
        } else {
            feedback.textContent = `错误！正确答案：${data.answer ? data.answer.correct_answer : '?'}`;
        }

        // 更新进度
        if (state) {
            this.updateProgress(state);
        }
    }

    /**
     * 练习完成
     */
    onComplete(data) {
        setTimeout(() => {
            document.getElementById('practice-area').style.display = 'none';
            const donePanel = document.getElementById('practice-done');
            donePanel.style.display = 'block';

            const state = data.session_state;
            document.getElementById('done-summary').innerHTML = `
                <div class="stats-grid">
                    <div class="stat-card">
                        <div class="stat-value">${state.correct_count}</div>
                        <div class="stat-label">正确</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-value">${state.wrong_count}</div>
                        <div class="stat-label">错误</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-value">${state.total}</div>
                        <div class="stat-label">总题数</div>
                    </div>
                </div>
            `;

            // 保存sessionId供结果视图使用
            App.lastSessionId = data.session_id || this.sessionId;
        }, 1000);
    }

    /**
     * 渲染当前状态
     */
    renderState(state) {
        if (!state.current_question) return;
        const q = state.current_question;
        document.getElementById('prac-q-label').textContent = `第 ${state.current_index + 1} 题`;
        document.getElementById('prac-q-text').textContent = `${q.operand1} ${q.operator} ${q.operand2} = `;
        this.updateProgress(state);

        // 隐藏反馈
        document.getElementById('prac-feedback').className = 'feedback-box';
    }

    /**
     * 更新进度条
     */
    updateProgress(state) {
        document.getElementById('prac-progress-text').textContent = `${state.current_index}/${state.total}`;
        document.getElementById('prac-progress-fill').style.width = state.progress + '%';
        document.getElementById('prac-score').textContent =
            `正确: ${state.correct_count} | 错误: ${state.wrong_count}`;
    }

    /**
     * 重置练习
     */
    reset() {
        document.getElementById('practice-done').style.display = 'none';
        document.getElementById('practice-setup').style.display = 'block';
        document.getElementById('practice-area').style.display = 'none';
        this.sessionId = null;
    }
}

// 创建全局实例
const PracticeView = new PracticeView();
