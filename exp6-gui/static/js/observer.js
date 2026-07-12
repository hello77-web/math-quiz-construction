/**
 * 实验6：观察者模式 - JavaScript端实现
 *
 * 手写Subject/Observer类，不使用浏览器原生事件替代。
 * 与Python端的observer/subject.py设计一致。
 */

/**
 * 观察者抽象类
 * 所有观察者需实现update方法
 */
class Observer {
    /**
     * 更新方法（被Subject.notify调用）
     * @param {string} eventType - 事件类型
     * @param {*} data - 事件数据
     */
    update(eventType, data) {
        throw new Error('Observer.update() 必须被子类实现');
    }
}

/**
 * 被观察者基类（主题）
 * 维护观察者列表，提供注册/注销/通知功能
 */
class Subject {
    constructor() {
        this._observers = [];
    }

    /**
     * 注册观察者
     * @param {Observer} observer
     */
    attach(observer) {
        if (observer && !this._observers.includes(observer)) {
            this._observers.push(observer);
        }
    }

    /**
     * 注销观察者
     * @param {Observer} observer
     */
    detach(observer) {
        const index = this._observers.indexOf(observer);
        if (index !== -1) {
            this._observers.splice(index, 1);
        }
    }

    /**
     * 通知所有观察者
     * @param {string} eventType - 事件类型
     * @param {*} data - 事件数据
     */
    notify(eventType, data) {
        for (const observer of this._observers) {
            observer.update(eventType, data);
        }
    }

    /**
     * 获取观察者数量
     */
    get observerCount() {
        return this._observers.length;
    }
}

/**
 * 事件类型常量（与Python端EventType一致）
 */
const EventType = {
    PRACTICE_STARTED: 'practice_started',
    ANSWER_SUBMITTED: 'answer_submitted',
    ANSWER_CORRECT: 'answer_correct',
    ANSWER_WRONG: 'answer_wrong',
    PRACTICE_COMPLETE: 'practice_complete',
};
