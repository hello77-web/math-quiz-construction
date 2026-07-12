# -*- coding: utf-8 -*-
"""
实验2：面向对象的软件构造 - 练习题集合类

本模块定义了Exercise类，作为Question对象的集合。
实现了迭代器模式：通过__iter__和__next__使集合支持for循环遍历。
"""

from typing import List, Iterator
from .question import Question


class Exercise:
    """
    练习题集合类

    封装一组口算题，并提供迭代、统计等操作。

    设计原则：
        单一职责原则（SRP）：
            - 只负责管理题目集合的存储和遍历
        开放封闭原则（OCP）：
            - 可被继承扩展，但核心功能保持封闭

    设计模式：
        迭代器模式（Iterator Pattern）：
            - 实现Python的迭代器协议（__iter__, __next__）
            - 支持for q in exercise语法
    """

    def __init__(self, questions: List[Question] = None):
        """
        初始化练习题集合。

        参数：
            questions: Question对象列表
        """
        self._questions = questions if questions is not None else []
        self._index = 0  # 迭代器索引

    def add(self, question: Question):
        """
        添加一道题到集合中。

        参数：
            question: Question对象
        """
        self._questions.append(question)

    def remove(self, question: Question):
        """
        从集合中移除指定题目。

        参数：
            question: 要移除的Question对象
        """
        if question in self._questions:
            self._questions.remove(question)

    @property
    def count(self) -> int:
        """获取题目总数"""
        return len(self._questions)

    @property
    def add_count(self) -> int:
        """获取加法题数量"""
        return sum(1 for q in self._questions if q.operator == '+')

    @property
    def sub_count(self) -> int:
        """获取减法题数量"""
        return sum(1 for q in self._questions if q.operator == '-')

    def get_all(self) -> List[Question]:
        """获取所有题目列表"""
        return self._questions.copy()

    # ========================
    # 迭代器协议实现
    # ========================

    def __iter__(self):
        """
        迭代器协议：返回自身作为迭代器。

        使Exercise对象可被for循环遍历。
        """
        self._index = 0
        return self

    def __next__(self):
        """
        迭代器协议：返回下一个元素。

        返回：
            Question: 下一道题目

        异常：
            StopIteration: 遍历完毕时抛出
        """
        if self._index >= len(self._questions):
            raise StopIteration
        question = self._questions[self._index]
        self._index += 1
        return question

    def __len__(self) -> int:
        """支持 len(exercise) 语法"""
        return len(self._questions)

    def __getitem__(self, index: int) -> Question:
        """
        支持通过索引访问题目 exercise[0]

        参数：
            index: 索引号

        返回：
            Question: 对应索引的题目
        """
        return self._questions[index]

    def __str__(self) -> str:
        """字符串表示"""
        return f"Exercise(题目总数: {self.count}, 加法: {self.add_count}, 减法: {self.sub_count})"

    def __repr__(self) -> str:
        return str(self)
