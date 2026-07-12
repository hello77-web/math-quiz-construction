# -*- coding: utf-8 -*-
"""实验7：应用数据库 - 答案类"""

from .question import Question


class Answer:
    """用户答案类

    属性：
        question: 题目对象
        user_answer: 用户作答
        is_correct: 是否正确
    """

    def __init__(self, question: Question, user_answer: int):
        assert isinstance(question, Question), "question必须是Question类型"
        user_answer = self._normalize_answer(user_answer)
        assert isinstance(user_answer, int), "user_answer必须是整数"

        self._question = question
        self._user_answer = user_answer
        self._is_correct = (self._user_answer == self._question.answer)

    @staticmethod
    def _normalize_answer(user_answer) -> int:
        """将答案转换为整数"""
        if isinstance(user_answer, str):
            try:
                return int(user_answer.strip())
            except ValueError:
                return -999999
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
            'question_id': self._question.id,
            'operand1': self._question.operand1,
            'operand2': self._question.operand2,
            'operator': self._question.operator,
            'correct_answer': self.correct_answer,
            'user_answer': self._user_answer,
            'is_correct': self._is_correct
        }

    def __str__(self) -> str:
        status = "对" if self._is_correct else "错"
        return (f"{self._question.operand1} {self._question.operator} "
                f"{self._question.operand2} = {self._user_answer} ({status})")
