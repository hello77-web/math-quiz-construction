# -*- coding: utf-8 -*-
"""实验8：基于复用的软件构造 - 判题服务"""

from typing import List, Tuple
from ..model.question import Question
from ..model.answer import Answer
from ..model.exercise_result import ExerciseResult


class GradingService:
    """判题服务"""

    def grade(self, questions: List[Question], user_answers: List[int]) -> Tuple[ExerciseResult, List[Answer]]:
        """批改用户答案"""
        assert questions and len(questions) > 0, "题目列表不能为空"
        assert len(questions) == len(user_answers), \
            f"题目数{len(questions)}与答案数{len(user_answers)}不匹配"

        answers = []
        for question, user_ans in zip(questions, user_answers):
            answer = self._create_single_answer(question, user_ans)
            answers.append(answer)

        result = ExerciseResult(answers)
        return result, answers

    def _create_single_answer(self, question: Question, user_ans) -> Answer:
        try:
            return Answer(question, user_ans)
        except (ValueError, TypeError):
            return Answer(question, -999999)
