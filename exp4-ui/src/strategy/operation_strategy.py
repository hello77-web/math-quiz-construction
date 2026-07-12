# -*- coding: utf-8 -*-
"""运算策略抽象基类（策略模式）"""
from abc import ABC, abstractmethod
from ..model.question import Question


class OperationStrategy(ABC):
    @abstractmethod
    def generate(self) -> Question:
        pass

    @abstractmethod
    def get_operator(self) -> str:
        pass

    @abstractmethod
    def get_name(self) -> str:
        pass
