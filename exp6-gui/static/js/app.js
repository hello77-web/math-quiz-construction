/**
 * 实验6：主控制器
 *
 * 职责：
 *   1. 管理视图切换（左侧导航 -> 右侧内容区）
 *   2. 初始化各视图模块
 *   3. 协调观察者之间的通信
 *   4. 全局状态管理
 *
 * 事件驱动：
 *   - click: 导航按钮点击
 *   - CustomEvent: 视图切换事件
 *   - 各视图内部的事件由各自管理
 */

const App = {
    // 全局状态
    pendingQuestions: null,   // 待练习的题目（从生成视图传入）
    lastSessionId: null,      // 最后一次练习的会话ID
    currentView: 'generate',  // 当前视图

    /**
     * 应用初始化
     */
    init() {
        // 初始化各视图
        GenerateView.init();
        PracticeView.init();
        ResultView.init();

        // 绑定导航按钮点击事件
        document.querySelectorAll('.nav-item').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const view = e.currentTarget.dataset.view;
                this.switchView(view);
            });
        });

        console.log('[App] 初始化完成 - 观察者模式已就绪');
        console.log('[App] PracticeView 和 ResultView 已注册为观察者');
    },

    /**
     * 切换视图（事件驱动页面导航）
     * @param {string} viewName - 视图名称: generate/practice/result
     */
    switchView(viewName) {
        this.currentView = viewName;

        // 更新导航高亮
        document.querySelectorAll('.nav-item').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.view === viewName);
        });

        // 切换视图显示
        document.querySelectorAll('.view').forEach(view => {
            view.classList.toggle('active', view.id === `view-${viewName}`);
        });

        // 分发自定义事件（CustomEvent - 事件驱动编程）
        document.dispatchEvent(new CustomEvent('viewChanged', {
            detail: { view: viewName }
        }));

        console.log(`[App] 切换到视图: ${viewName}`);
    }
};

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', () => {
    App.init();
});
