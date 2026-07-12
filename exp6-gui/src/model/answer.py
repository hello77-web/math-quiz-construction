# -*- coding: utf-8 -*-
"""实验6：GUI软件构造 - 答案类"""

from .question import Question


class Answer:
    """用户答案类"""

    def __init__(self, question: Question, user_answer: int, time_used: float = 0.0):
        assert isinstance(question, Question)
        user_answer = self._normalize(user_answer)
        assert isinstance(user_answer, int)

        self._question = question
        self._user_answer = user_answer
        self._is_correct = (self._user_answer == self._question.answer)
        self._time_used = time_used  # 答题用时（秒）

    @staticmethod
    def _normalize(user_answer) -> int:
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

    @property
    def time_used(self) -> float:
        return self._time_used

    def to_dict(self) -> dict:
        return {
            'operand1': self._question.operand1,
            'operand2': self._question.operand2,
            'operator': self._question.operator,
            'correct_answer': self.correct_answer,
            'user_answer': self._user_answer,
            'is_correct': self._is_correct,
            'time_used': self._time_used
        }

    def __str__(self) -> str:
        status = "对" if self._is_correct else "错"
        return f"{self._question.operand1} {self._question.operator} {self._question.operand2} = {self._user_answer} ({status})"
