# -*- coding: utf-8 -*-
"""实验5：软件重构与交付 - 答案类"""

from .question import Question


class Answer:
    """用户答案类

    契约：
        前置条件：question是Question类型，user_answer是整数
        后置条件：is_correct == (user_answer == question.answer)
    """

    def __init__(self, question: Question, user_answer: int):
        assert isinstance(question, Question), \
            "前置条件失败：question必须是Question类型"

        # 重构：提取方法——将类型转换逻辑提取为_normalize_answer
        user_answer = self._normalize_answer(user_answer)

        assert isinstance(user_answer, int), \
            "前置条件失败：user_answer必须是整数"

        self._question = question
        self._user_answer = user_answer
        self._is_correct = (self._user_answer == self._question.answer)

        # 后置条件检查
        assert self._is_correct == (self._user_answer == self._question.answer)

    @staticmethod
    def _normalize_answer(user_answer) -> int:
        """重构：提取方法——将答案类型转换逻辑统一处理"""
        if isinstance(user_answer, str):
            return int(user_answer.strip())
        elif isinstance(user_answer, float):
            return int(user_answer)
        return user_answer

    @property
    def question(self) -> Question:
        return self._question

    @property
    def user_answer(self) -> int:
        return self._user_answer

    @property
    def is_correct(self) -> bool:
        return self._is_correct

    @property
    def correct_answer(self) -> int:
        return self._question.answer

    def to_dict(self) -> dict:
        return {
            'operand1': self._question.operand1,
            'operand2': self._question.operand2,
            'operator': self._question.operator,
            'correct_answer': self.correct_answer,
            'user_answer': self._user_answer,
            'is_correct': self._is_correct
        }

    def __str__(self) -> str:
        status = "对" if self._is_correct else "错"
        return f"{self._question.operand1} {self._question.operator} {self._question.operand2} = {self._user_answer} ({status})"
