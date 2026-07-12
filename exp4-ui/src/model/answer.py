# -*- coding: utf-8 -*-
"""实验4：用户交互的软件构造 - 答案类"""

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

        if isinstance(user_answer, str):
            user_answer = int(user_answer.strip())
        elif isinstance(user_answer, float):
            user_answer = int(user_answer)

        assert isinstance(user_answer, int), \
            f"前置条件失败：user_answer必须是整数"

        self.question = question
        self.user_answer = user_answer
        self._is_correct = (self.user_answer == self.question.answer)

        assert self._is_correct == (self.user_answer == self.question.answer)

    @property
    def is_correct(self) -> bool:
        return self._is_correct

    @property
    def correct_answer(self) -> int:
        return self.question.answer

    def to_dict(self) -> dict:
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
