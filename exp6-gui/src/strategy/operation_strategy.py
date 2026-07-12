# -*- coding: utf-8 -*-
"""实验6：运算策略抽象基类"""

from abc import ABC, abstractmethod


class OperationStrategy(ABC):
    """运算策略接口"""

    @abstractmethod
    def generate(self, min_value: int = 0, max_value: int = 100):
        pass

    @abstractmethod
    def calculate(self, operand1: int, operand2: int) -> int:
        pass

    @abstractmethod
    def get_operator(self) -> str:
        pass

    @abstractmethod
    def get_name(self) -> str:
        pass
