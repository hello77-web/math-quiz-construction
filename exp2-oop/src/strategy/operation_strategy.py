# -*- coding: utf-8 -*-
"""
实验2：面向对象的软件构造 - 运算策略抽象基类

本模块定义了运算策略的抽象基类，是策略模式的核心。
所有具体的运算策略（加法、减法）都继承自此类。

设计原则：
    依赖倒转原则（DIP）：
        - 高层模块（ExerciseGenerator）依赖此抽象，不依赖具体策略
    接口隔离原则（ISP）：
        - 只定义了generate()一个方法，接口最小化
    里氏代换原则（LSP）：
        - 所有子类都可以替换基类使用，行为一致

设计模式：
    策略模式（Strategy Pattern）：
        - OperationStrategy是抽象策略接口
        - 具体策略（加法、减法）继承并实现generate方法
        - 生成器通过组合使用策略，可在运行时切换
"""

from abc import ABC, abstractmethod
from ..model.question import Question


class OperationStrategy(ABC):
    """
    运算策略抽象基类

    使用Python的ABC模块定义抽象方法generate()，
    所有具体策略子类必须实现此方法。

    这是面向对象"抽象"概念的体现：
        - 提取共同行为（生成题目）形成抽象接口
        - 隐藏具体实现细节
    """

    @abstractmethod
    def generate(self) -> Question:
        """
        生成一道口算题。

        抽象方法，由具体策略实现。

        返回：
            Question: 生成的口算题对象
        """
        pass

    @abstractmethod
    def get_operator(self) -> str:
        """
        获取运算符号。

        返回：
            str: '+' 或 '-'
        """
        pass

    @abstractmethod
    def get_name(self) -> str:
        """
        获取策略名称。

        返回：
            str: 策略的中文名称
        """
        pass
