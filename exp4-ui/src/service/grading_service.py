# -*- coding: utf-8 -*-
"""实验4：判题打分服务"""

import os
from typing import List, Tuple
from ..model.question import Question
from ..model.answer import Answer
from ..model.exercise import Exercise
from ..model.exercise_result import ExerciseResult
from ..data.csv_writer import CsvWriter


class GradingService:
    """判题打分服务"""

    def __init__(self):
        self._csv_writer = CsvWriter()

    def grade(self, questions: List[Question], user_answers: List[int]) -> Tuple[ExerciseResult, List[Answer]]:
        assert questions and len(questions) > 0
        assert len(questions) == len(user_answers)

        answers = []
        for question, user_ans in zip(questions, user_answers):
            try:
                if isinstance(user_ans, str):
                    user_ans = int(user_ans.strip())
                elif isinstance(user_ans, float):
                    user_ans = int(user_ans)
                answer = Answer(question, user_ans)
                answers.append(answer)
            except (ValueError, TypeError):
                answer = Answer(question, -999999)
                answers.append(answer)

        result = ExerciseResult(answers)
        assert result.total == len(questions)
        return result, answers

    def save_result_to_csv(self, result: ExerciseResult, output_dir: str = 'data') -> str:
        assert result is not None
        if not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)
        from datetime import datetime
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filepath = os.path.join(output_dir, f"result_{timestamp}.csv")
        return self._csv_writer.write_result(filepath, result)
