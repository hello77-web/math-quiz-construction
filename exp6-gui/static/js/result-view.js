/**
 * 实验6：结果视图（观察者）
 *
 * ResultView 是观察者，监听所有练习事件：
 *   - ANSWER_SUBMITTED: 累积答题记录
 *   - ANSWER_CORRECT / ANSWER_WRONG: 更新实时统计
 *   - PRACTICE_COMPLETE: 绘制最终图表
 */

class ResultView extends Observer {
    constructor() {
        super();
        this.answers = [];       // 答题记录列表
        this.timeList = [];      // 每题用时列表
        this.correctCount = 0;
        this.wrongCount = 0;
        this.total = 0;
        this.sessionId = null;
    }

    /**
     * 观察者接口实现：接收事件通知
     * 监听所有事件类型，更新统计和图表
     */
    update(eventType, data) {
        switch (eventType) {
            case EventType.PRACTICE_STARTED:
                this.reset();
                this.total = data.total;
                this.sessionId = null;
                this.renderLive();
                break;

            case EventType.ANSWER_SUBMITTED:
                // 记录答题数据
                this.answers.push(data.answer);
                if (data.time_used) {
                    this.timeList.push(data.time_used);
                }
                this.renderLive();
                break;

            case EventType.ANSWER_CORRECT:
                this.correctCount++;
                this.renderLive();
                break;

            case EventType.ANSWER_WRONG:
                this.wrongCount++;
                this.renderLive();
                break;

            case EventType.PRACTICE_COMPLETE:
                this.sessionId = data.session_id || App.lastSessionId;
                this.renderFinal();
                break;
        }
    }

    /**
     * 初始化
     */
    init() {
        // 初始空状态
        this.renderLive();
    }

    /**
     * 渲染实时统计（练习过程中）
     */
    renderLive() {
        const content = document.getElementById('result-content');
        const chartPanel = document.getElementById('chart-panel');

        if (this.answers.length === 0) {
            content.innerHTML = '<p class="empty-tip">完成练习后在此查看结果和图表</p>';
            chartPanel.style.display = 'none';
            return;
        }

        const total = this.correctCount + this.wrongCount;
        const accuracy = total > 0 ? ((this.correctCount / total) * 100).toFixed(1) : 0;

        content.innerHTML = `
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-value">${this.correctCount}</div>
                    <div class="stat-label">正确</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">${this.wrongCount}</div>
                    <div class="stat-label">错误</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">${total}</div>
                    <div class="stat-label">已答</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">${accuracy}%</div>
                    <div class="stat-label">正确率</div>
                </div>
            </div>
            <p style="text-align:center;color:#888;margin-top:10px;">练习进行中... 完成后查看完整结果</p>
        `;
    }

    /**
     * 渲染最终结果（练习完成后）
     */
    async renderFinal() {
        if (!this.sessionId) {
            this.sessionId = App.lastSessionId;
        }

        try {
            const res = await fetch(`/api/practice/result/${this.sessionId}`);
            const data = await res.json();

            if (data.success) {
                const result = data.result;
                const content = document.getElementById('result-content');

                content.innerHTML = `
                    <div class="stats-grid">
                        <div class="stat-card">
                            <div class="stat-value">${result.score}</div>
                            <div class="stat-label">得分</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-value">${result.correct_count}</div>
                            <div class="stat-label">正确</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-value">${result.wrong_count}</div>
                            <div class="stat-label">错误</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-value">${result.accuracy}%</div>
                            <div class="stat-label">正确率</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-value" style="font-size:1.8em">${result.grade}</div>
                            <div class="stat-label">等级</div>
                        </div>
                    </div>
                `;

                // 错题列表
                if (result.wrong_answers && result.wrong_answers.length > 0) {
                    let html = '<h3 style="margin:15px 0 10px;">错题列表</h3><div class="questions-grid">';
                    result.wrong_answers.forEach(a => {
                        html += `<div class="question-item wrong-item">
                            ${a.operand1} ${a.operator} ${a.operand2} = ${a.correct_answer}
                            <br><small style="color:#e74c3c">你的答案: ${a.user_answer}</small>
                        </div>`;
                    });
                    html += '</div>';
                    content.innerHTML += html;
                } else if (result.is_perfect) {
                    content.innerHTML += '<p style="text-align:center;color:#11998e;font-size:1.2em;margin:15px 0;">全部正确！</p>';
                }

                // 绘制图表
                document.getElementById('chart-panel').style.display = 'block';
                Chart.drawPieChart('pie-chart', result.correct_count, result.wrong_count);
                Chart.drawBarChart('bar-chart', result.time_list || this.timeList);
            }
        } catch (e) {
            console.error('获取结果失败:', e);
        }
    }

    /**
     * 重置状态
     */
    reset() {
        this.answers = [];
        this.timeList = [];
        this.correctCount = 0;
        this.wrongCount = 0;
        this.total = 0;
    }
}

// 创建全局实例
const ResultView = new ResultView();
