# -*- coding: utf-8 -*-
"""
实验7：应用数据库 - 判题服务

功能：
    1. 批改用户答案
    2. 将答题记录和练习结果存入数据库
"""

from typing import List, Tuple
from ..model.question import Question
from ..model.answer import Answer
from ..model.exercise_result import ExerciseResult
from ..database.answer_dao import AnswerDAO
from ..database.result_dao import ResultDAO


class GradingService:
    """判题服务"""

    def __init__(self):
        self._answer_dao = AnswerDAO()
        self._result_dao = ResultDAO()

    def grade(self, questions: List[Question], user_answers: List[int]) -> Tuple[ExerciseResult, List[Answer]]:
        """批改用户答案

        Args:
            questions: 题目列表
            user_answers: 用户答案列表
        Returns:
            (ExerciseResult, answers列表)
        """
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
        """创建单条答题记录（含容错）"""
        try:
            return Answer(question, user_ans)
        except (ValueError, TypeError):
            return Answer(question, -999999)

    def save_to_database(self, student_id: int, exercise_id: int,
                         questions: List[Question], answers: List[Answer],
                         result: ExerciseResult) -> int:
        """将答题记录和结果保存到数据库

        Args:
            student_id: 学生ID
            exercise_id: 练习卷ID（可为None）
            questions: 题目列表
            answers: 答题列表
            result: 练习结果
        Returns:
            结果记录ID
        """
        # 批量保存答题记录
        records = []
        for question, answer in zip(questions, answers):
            # 确保题目已在数据库中
            records.append((student_id, question.id, answer.user_answer, answer.is_correct))

        if records:
            self._answer_dao.batch_insert(records)

        # 保存练习结果
        result_id = self._result_dao.insert(
            student_id=student_id,
            exercise_id=exercise_id,
            score=result.score,
            total=result.total
        )
        return result_id
