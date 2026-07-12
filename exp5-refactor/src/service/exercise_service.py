# -*- coding: utf-8 -*-
"""
实验5：软件重构与交付 - 练习题服务实现

重构说明：
    1. 实现IExerciseService接口（依赖倒置）
    2. 以多态替代条件：通过OperationType枚举获取策略，不再用if-else判断
    3. 引入GenerateRequest参数对象，替代散落参数
    4. 提取方法：将生成逻辑拆分为小方法
    5. 使用配置：数值范围等从AppConfig读取
"""

import random
from typing import List
from .i_exercise_service import IExerciseService
from ..model.exercise import Exercise
from ..model.question import Question
from ..model.generate_request import GenerateRequest
from ..strategy.operation_type import OperationType
from ..strategy.operation_strategy import OperationStrategy
from ..config.app_config import AppConfig


class ExerciseService(IExerciseService):
    """练习题服务实现

    重构要点：
        - 实现 IExerciseService 接口
        - 以多态替代条件：通过 OperationType.strategies 获取策略列表
        - 接收 GenerateRequest 参数对象
    """

    def __init__(self):
        self._config = AppConfig()

    def generate_exercise(self, request: GenerateRequest) -> Exercise:
        """生成练习题

        重构：接收GenerateRequest参数对象，不再接收散落参数
        """
        assert isinstance(request, GenerateRequest), \
            "前置条件失败：request必须是GenerateRequest类型"

        # 重构：以多态替代条件——通过枚举获取策略列表
        strategies = request.op_type.strategies
        questions = self._generate_unique_questions(
            strategies, request.count, request.min_value, request.max_value
        )

        exercise = Exercise(questions)
        assert exercise.count == request.count
        return exercise

    def _generate_unique_questions(
        self, strategies: List[OperationStrategy],
        count: int, min_val: int, max_val: int
    ) -> List[Question]:
        """重构：提取方法——生成不重复的题目列表"""
        questions_set = set()
        max_attempts = count * 10
        attempts = 0

        while len(questions_set) < count and attempts < max_attempts:
            strategy = random.choice(strategies)
            question = strategy.generate(min_val, max_val)
            questions_set.add(question)
            attempts += 1

        # 如果去重后不足，补充
        questions = list(questions_set)
        while len(questions) < count:
            strategy = random.choice(strategies)
            question = strategy.generate(min_val, max_val)
            if question not in questions_set:
                questions.append(question)
                questions_set.add(question)

        return questions[:count]

    def get_available_types(self) -> list:
        """获取所有可用的练习类型"""
        return OperationType.get_all_types()

    def get_type_name(self, op_type_value: str) -> str:
        """获取类型的显示名称"""
        try:
            op_type = OperationType.from_string(op_type_value)
            return op_type.display_name
        except ValueError:
            return "未知类型"
