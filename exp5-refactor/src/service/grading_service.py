# -*- coding: utf-8 -*-
"""
实验5：软件重构与交付 - 判题服务实现

重构说明：
    1. 实现IGradingService接口
    2. 提取方法：将答案转换、批改逻辑拆分
    3. 使用配置：输出目录从AppConfig读取
"""

import os
from typing import List, Tuple
from .i_grading_service import IGradingService
from ..model.question import Question
from ..model.answer import Answer
from ..model.exercise_result import ExerciseResult
from ..data.csv_writer import CsvWriter
from ..config.app_config import AppConfig
from datetime import datetime


class GradingService(IGradingService):
    """判题服务实现"""

    def __init__(self):
        self._csv_writer = CsvWriter()
        self._config = AppConfig()

    def grade(self, questions: List[Question], user_answers: List[int]) -> Tuple[ExerciseResult, List[Answer]]:
        """批改用户答案"""
        assert questions and len(questions) > 0, "前置条件失败：题目列表不能为空"
        assert len(questions) == len(user_answers), \
            f"前置条件失败：题目数{len(questions)}与答案数{len(user_answers)}不匹配"

        answers = self._create_answers(questions, user_answers)
        result = ExerciseResult(answers)
        assert result.total == len(questions)
        return result, answers

    def _create_answers(self, questions: List[Question], user_answers: list) -> List[Answer]:
        """重构：提取方法——创建答题记录列表"""
        answers = []
        for question, user_ans in zip(questions, user_answers):
            answer = self._create_single_answer(question, user_ans)
            answers.append(answer)
        return answers

    def _create_single_answer(self, question: Question, user_ans) -> Answer:
        """重构：提取方法——创建单条答题记录（含容错）"""
        try:
            return Answer(question, user_ans)
        except (ValueError, TypeError):
            return Answer(question, -999999)

    def save_result_to_csv(self, result: ExerciseResult, output_dir: str = None) -> str:
        """保存结果到CSV"""
        assert result is not None
        if output_dir is None:
            output_dir = self._config.OUTPUT_DIR
        if not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filepath = os.path.join(output_dir, f"result_{timestamp}.csv")
        return self._csv_writer.write_result(filepath, result)
