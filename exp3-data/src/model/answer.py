# -*- coding: utf-8 -*-
"""
实验3：数据处理的软件构造 - 答案类

本模块定义了Answer类，用于封装用户对单道题的回答。

数据建模：
    Answer关联Question和用户答案，记录每道题的作答情况。

契约式编程：
    前置条件：question必须是Question类型，user_answer必须是整数
    后置条件：is_correct的判断逻辑正确
"""

from .question import Question


class Answer:
    """
    用户答案类

    记录用户对一道题的回答情况，包含判断对错的功能。

    属性：
        question (Question): 对应的题目
        user_answer (int): 用户填写的答案
        _is_correct (bool): 是否回答正确

    契约：
        前置条件：
            - question 必须是 Question 对象
            - user_answer 必须是整数
        后置条件：
            - is_correct == (user_answer == question.answer)
    """

    def __init__(self, question: Question, user_answer: int):
        """
        创建一条回答记录。

        前置条件（契约）：
            - question 必须是 Question 实例
            - user_answer 必须可转为整数

        参数：
            question: 对应的题目
            user_answer: 用户填写的答案
        """
        # 契约式编程：前置条件检查
        assert isinstance(question, Question), \
            f"前置条件失败：question必须是Question类型，实际类型: {type(question)}"

        self.question = question

        # 确保user_answer是整数
        if isinstance(user_answer, str):
            user_answer = int(user_answer.strip())
        elif isinstance(user_answer, float):
            user_answer = int(user_answer)

        assert isinstance(user_answer, int), \
            f"前置条件失败：user_answer必须是整数，实际类型: {type(user_answer)}"

        self.user_answer = user_answer

        # 判断对错
        self._is_correct = (self.user_answer == self.question.answer)

        # 后置条件检查
        assert self._is_correct == (self.user_answer == self.question.answer), \
            "后置条件失败：is_correct计算不正确"

    @property
    def is_correct(self) -> bool:
        """是否回答正确"""
        return self._is_correct

    @property
    def correct_answer(self) -> int:
        """正确答案"""
        return self.question.answer

    def to_dict(self) -> dict:
        """转换为字典（用于CSV导出和JSON序列化）"""
        return {
            'operand1': self.question.operand1,
            'operand2': self.question.operand2,
            'operator': self.question.operator,
            'correct_answer': self.correct_answer,
            'user_answer': self.user_answer,
            'is_correct': self.is_correct
        }

    def __str__(self) -> str:
        status = "对" if self.is_correct else "错"
        return f"{self.question.operand1} {self.question.operator} {self.question.operand2} = {self.user_answer} ({status})"

    def __repr__(self) -> str:
        return f"Answer({self.question}, user={self.user_answer})"
