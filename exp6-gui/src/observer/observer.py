# -*- coding: utf-8 -*-
"""
实验6：GUI软件构造 - 观察者接口（观察者设计模式）

观察者模式（Observer Pattern）：
    定义对象间的一对多依赖关系，当一个对象状态改变时，
    所有依赖它的对象都会得到通知并自动更新。

角色：
    Observer（抽象观察者）：定义update接口，供被观察者调用
"""

from abc import ABC, abstractmethod
from typing import Any


class Observer(ABC):
    """观察者抽象基类

    所有观察者必须实现update方法，在被通知时执行相应逻辑。
    """

    @abstractmethod
    def update(self, event_type: str, data: Any):
        """更新方法（被观察者通知时调用）

        参数：
            event_type: 事件类型字符串
            data: 事件携带的数据
        """
        pass
