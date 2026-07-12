# -*- coding: utf-8 -*-
"""
实验6：GUI软件构造 - 被观察者基类（观察者设计模式）

角色：
    Subject（被观察者/主题）：维护观察者列表，提供注册/注销/通知方法

事件类型常量：
    ANSWER_SUBMITTED - 答案提交
    ANSWER_CORRECT   - 答案正确
    ANSWER_WRONG     - 答案错误
    PRACTICE_COMPLETE - 练习完成
"""

from typing import List, Any
from .observer import Observer


# 事件类型常量
class EventType:
    """事件类型枚举"""
    ANSWER_SUBMITTED = "answer_submitted"    # 答案提交
    ANSWER_CORRECT = "answer_correct"        # 答案正确
    ANSWER_WRONG = "answer_wrong"            # 答案错误
    PRACTICE_COMPLETE = "practice_complete"  # 练习完成
    PRACTICE_STARTED = "practice_started"    # 练习开始


class Subject:
    """被观察者基类

    提供观察者的注册（attach）、注销（detach）和通知（notify）功能。
    子类继承此类后，在状态改变时调用notify方法即可通知所有观察者。
    """

    def __init__(self):
        self._observers: List[Observer] = []

    def attach(self, observer: Observer):
        """注册观察者

        参数：
            observer: 要注册的观察者对象
        """
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer: Observer):
        """注销观察者

        参数：
            observer: 要注销的观察者对象
        """
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, event_type: str, data: Any = None):
        """通知所有观察者

        遍历所有已注册的观察者，调用其update方法。

        参数：
            event_type: 事件类型
            data: 事件数据
        """
        for observer in self._observers:
            observer.update(event_type, data)

    @property
    def observer_count(self) -> int:
        """获取当前观察者数量"""
        return len(self._observers)
