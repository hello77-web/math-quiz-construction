# -*- coding: utf-8 -*-
"""实验6：GUI软件构造 - 判题服务"""

from typing import List, Tuple
from ..model.question import Question
from ..model.answer import Answer
from ..model.practice_result import PracticeResult


class GradingService:
    """判题服务"""

    def grade(self, answers: List[Answer]) -> PracticeResult:
        """根据答题记录生成结果"""
        assert answers is not None
        return PracticeResult(answers)

    def create_answer(self, question: Question, user_answer: int, time_used: float = 0.0) -> Answer:
        """创建答题记录"""
        try:
            return Answer(question, user_answer, time_used)
        except (ValueError, TypeError):
            return Answer(question, -999999, time_used)
