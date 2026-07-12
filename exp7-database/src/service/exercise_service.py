# -*- coding: utf-8 -*-
"""
实验7：应用数据库 - 练习题服务

功能：
    1. 生成练习题（随机生成或从数据库抽取）
    2. 获取可用练习类型
"""

import random
from typing import List
from ..model.exercise import Exercise
from ..model.question import Question
from ..strategy.operation_strategy import OperationStrategy
from ..strategy.addition_strategy import AdditionStrategy
from ..strategy.subtraction_strategy import SubtractionStrategy
from ..database.question_dao import QuestionDAO


class ExerciseService:
    """练习题服务"""

    # 运算类型映射
    TYPE_MAP = {
        'addition': [AdditionStrategy()],
        'subtraction': [SubtractionStrategy()],
        'mixed': [AdditionStrategy(), SubtractionStrategy()],
    }

    TYPE_NAMES = {
        'addition': '加法练习',
        'subtraction': '减法练习',
        'mixed': '加减混合练习',
    }

    def __init__(self):
        self._question_dao = QuestionDAO()

    def generate_exercise(self, count: int = 10, exercise_type: str = 'mixed',
                          min_value: int = 0, max_value: int = 100,
                          use_db: bool = True) -> Exercise:
        """生成练习题

        Args:
            count: 题目数量
            exercise_type: 类型（addition/subtraction/mixed）
            min_value: 最小值
            max_value: 最大值
            use_db: 是否从数据库抽题（False则随机生成）
        Returns:
            Exercise对象
        """
        strategies = self.TYPE_MAP.get(exercise_type, self.TYPE_MAP['mixed'])

        if use_db:
            # 优先从数据库抽取已有题目
            questions = self._draw_from_db(count, exercise_type)
            # 如果数据库题目不足，用策略生成补充
            if len(questions) < count:
                questions += self._generate_questions(
                    strategies, count - len(questions), min_value, max_value
                )
        else:
            questions = self._generate_questions(strategies, count, min_value, max_value)

        exercise = Exercise(questions, exercise_type=exercise_type)
        return exercise

    def _draw_from_db(self, count: int, exercise_type: str) -> List[Question]:
        """从数据库随机抽取题目"""
        operator = None
        if exercise_type == 'addition':
            operator = '+'
        elif exercise_type == 'subtraction':
            operator = '-'

        rows = self._question_dao.find_random(count, operator)
        return [Question.from_db_row(r) for r in rows]

    def _generate_questions(self, strategies: List[OperationStrategy],
                            count: int, min_val: int, max_val: int) -> List[Question]:
        """用策略模式生成不重复的题目"""
        questions_set = set()
        questions = []
        max_attempts = count * 10
        attempts = 0

        while len(questions) < count and attempts < max_attempts:
            strategy = random.choice(strategies)
            question = strategy.generate(min_val, max_val)
            if question not in questions_set:
                questions.append(question)
                questions_set.add(question)
            attempts += 1

        return questions[:count]

    def get_available_types(self) -> list:
        """获取所有可用的练习类型"""
        return [
            {'value': k, 'name': v}
            for k, v in self.TYPE_NAMES.items()
        ]

    def get_type_name(self, type_value: str) -> str:
        """获取类型的显示名称"""
        return self.TYPE_NAMES.get(type_value, '未知类型')

    def save_questions_to_db(self, questions: List[Question]) -> List[int]:
        """将生成的题目保存到数据库（去重）"""
        ids = []
        for q in questions:
            qid = self._question_dao.find_or_create(
                q.operand1, q.operand2, q.operator, q.answer
            )
            ids.append(qid)
        return ids
