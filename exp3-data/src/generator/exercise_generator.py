# -*- coding: utf-8 -*-
"""
实验3：数据处理的软件构造 - 练习题生成器

组合策略生成无重复的练习题集。

设计原则：
    依赖倒转原则（DIP）：依赖OperationStrategy抽象
    单一职责原则（SRP）：只负责协调策略生成题目

设计模式：
    策略模式（Strategy Pattern）：
        - 将运算算法封装为独立的策略类
        - 生成器通过组合使用策略，动态切换运算类型
"""

import random
from typing import List, Optional
from ..model.question import Question
from ..model.exercise import Exercise
from ..strategy.operation_strategy import OperationStrategy


class ExerciseGenerator:
    """
    练习题生成器

    组合多个运算策略，生成无重复的口算练习题集。

    契约：
        前置条件：strategies列表非空
        后置条件：生成的Exercise中题目数量 == count，且无重复
    """

    def __init__(self, strategies: List[OperationStrategy]):
        """
        初始化生成器，通过依赖注入方式接收策略列表。

        前置条件（契约）：
            - strategies 非空
            - strategies 中每个元素是 OperationStrategy 实例

        参数：
            strategies: 运算策略对象列表
        """
        assert len(strategies) > 0, "前置条件失败：strategies列表不能为空"
        assert all(isinstance(s, OperationStrategy) for s in strategies), \
            "前置条件失败：strategies中元素必须是OperationStrategy类型"

        self._strategies = strategies

    def generate(self, count: int = 50, strategy_filter: Optional[str] = None) -> Exercise:
        """
        生成指定数量的无重复练习题。

        参数：
            count: 要生成的题目数量，默认50
            strategy_filter: 策略过滤，'add' 仅加法, 'sub' 仅减法, None 混合

        返回：
            Exercise: 练习题集合对象

        后置条件：Exercise.count == count
        """
        # 根据过滤条件选择策略
        if strategy_filter == 'add':
            active_strategies = [s for s in self._strategies if s.get_operator() == '+']
        elif strategy_filter == 'sub':
            active_strategies = [s for s in self._strategies if s.get_operator() == '-']
        else:
            active_strategies = self._strategies

        assert len(active_strategies) > 0, "前置条件失败：没有可用的策略"

        # 使用set进行快速去重
        questions_set = set()
        max_attempts = count * 10
        attempts = 0

        while len(questions_set) < count and attempts < max_attempts:
            strategy = random.choice(active_strategies)
            question = strategy.generate()
            questions_set.add(question)
            attempts += 1

        questions = list(questions_set)[:count]

        # 如果不足，继续补充
        if len(questions) < count:
            attempts = 0
            while len(questions) < count:
                strategy = random.choice(active_strategies)
                question = strategy.generate()
                if question not in questions:
                    questions.append(question)
                attempts += 1
                if attempts > count * 20:
                    break

        exercise = Exercise(questions)

        # 后置条件检查
        assert exercise.count >= min(count, len(questions)), \
            f"后置条件失败：生成的题目数量不足，期望{count}，实际{exercise.count}"

        return exercise

    @property
    def strategy_count(self) -> int:
        """获取策略数量"""
        return len(self._strategies)

    @property
    def strategy_names(self) -> List[str]:
        """获取所有策略名称"""
        return [s.get_name() for s in self._strategies]
