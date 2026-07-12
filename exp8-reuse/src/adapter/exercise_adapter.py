# -*- coding: utf-8 -*-
"""
实验8：基于复用的软件构造 - 适配器抽象接口

设计模式：适配器模式（Adapter Pattern）

设计意图：
    将一个类的接口转换成客户希望的另外一个接口。
    适配器模式使得原本由于接口不兼容而不能一起工作的那些类可以一起工作。

在本项目中的应用：
    Exercise 对象内部使用 Question 对象列表，但Web前端需要JSON格式数据，
    移动端需要更简化的数据结构。通过适配器将 Exercise 适配为不同目标格式。

UML类图：
    ┌──────────────────────┐
    │  ExerciseAdapter     │  ◄── 目标接口（ABC）
    │  (ABC)               │
    │  +adapt() -> dict    │
    └──────────┬───────────┘
               │
    ┌──────────┼───────────────────┐
    │          │                   │
    ▼          ▼                   ▼
┌──────────┐ ┌──────────────┐  ┌──────────────┐
│ Web      │ │ Mobile       │  │ ...          │  ◄── 适配器
│ Exercise │ │ Exercise     │  │              │
│ Adapter  │ │ Adapter      │  │              │
└────┬─────┘ └──────┬───────┘  └──────────────┘
     │ adapts        │ adapts
     ▼               ▼
┌──────────────────────────┐
│  Exercise (Adaptee)      │  ◄── 被适配者
│  - questions: List[Q]    │
│  + get_all()             │
│  + to_display_list()     │
└──────────────────────────┘
"""

from abc import ABC, abstractmethod
from ..model.exercise import Exercise


class ExerciseAdapter(ABC):
    """适配器抽象接口

    定义将 Exercise 对象适配为目标格式的统一接口。
    """

    def __init__(self, exercise: Exercise):
        """初始化适配器

        Args:
            exercise: 被适配的Exercise对象
        """
        self._exercise = exercise

    @abstractmethod
    def adapt(self) -> dict:
        """将Exercise适配为目标格式

        Returns:
            适配后的字典数据
        """
        pass

    @abstractmethod
    def get_target_platform(self) -> str:
        """获取目标平台名称

        Returns:
            平台名称（如 'web', 'mobile'）
        """
        pass

    @property
    def exercise(self) -> Exercise:
        """获取被适配的Exercise对象"""
        return self._exercise
