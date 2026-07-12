# -*- coding: utf-8 -*-
"""
实验3：数据处理的软件构造 - 运算策略抽象基类

策略模式的核心：定义运算策略的抽象接口，具体策略（加法、减法）继承实现。

设计原则：
    依赖倒转原则（DIP）：高层模块依赖此抽象
    接口隔离原则（ISP）：接口最小化
    里氏代换原则（LSP）：所有子类可替换基类
"""

from abc import ABC, abstractmethod
from ..model.question import Question


class OperationStrategy(ABC):
    """运算策略抽象基类"""

    @abstractmethod
    def generate(self) -> Question:
        """生成一道口算题，返回 Question 对象"""
        pass

    @abstractmethod
    def get_operator(self) -> str:
        """获取运算符号 '+' 或 '-'"""
        pass

    @abstractmethod
    def get_name(self) -> str:
        """获取策略名称"""
        pass
