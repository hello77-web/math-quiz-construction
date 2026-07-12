# -*- coding: utf-8 -*-
"""
实验2：面向对象的软件构造 - 练习题生成器

本模块定义了ExerciseGenerator类，负责组合策略生成无重复的练习题集。

设计原则：
    依赖倒转原则（DIP）：
        - 依赖OperationStrategy抽象，而非具体的加法/减法策略
        - 通过构造函数注入策略列表，实现依赖反转
    单一职责原则（SRP）：
        - 只负责协调策略生成题目集，不负责具体运算逻辑
    开放封闭原则（OCP）：
        - 新增运算类型（如乘法）只需创建新策略类，生成器无需修改

设计模式：
    策略模式（Strategy Pattern）：
        - 将运算算法封装为独立的策略类
        - 生成器通过组合使用策略，动态切换运算类型
"""

import random
from typing import List
from ..model.question import Question
from ..model.exercise import Exercise
from ..strategy.operation_strategy import OperationStrategy


class ExerciseGenerator:
    """
    练习题生成器

    组合多个运算策略，生成无重复的口算练习题集。

    使用示例：
        >>> from src.strategy import AdditionStrategy, SubtractionStrategy
        >>> strategies = [AdditionStrategy(), SubtractionStrategy()]
        >>> generator = ExerciseGenerator(strategies)
        >>> exercise = generator.generate(50)
        >>> len(exercise)
        50

    设计思想：
        依赖注入（Dependency Injection）：
            - 策略对象通过构造函数注入
            - 生成器不创建策略，只使用传入的策略
            - 便于单元测试（可注入Mock策略）
    """

    def __init__(self, strategies: List[OperationStrategy]):
        """
        初始化生成器。

        通过依赖注入方式接收策略列表。

        参数：
            strategies: 运算策略对象列表
                       例如 [AdditionStrategy(), SubtractionStrategy()]
        """
        self._strategies = strategies

    def generate(self, count: int = 50) -> Exercise:
        """
        生成指定数量的无重复练习题。

        算法：
            1. 使用set存储已生成的题目用于去重
            2. 随机选择一个策略生成题目
            3. 检查是否重复，不重复则加入集合
            4. 达到目标数量后返回Exercise对象

        参数：
            count: 要生成的题目数量，默认50

        返回：
            Exercise: 练习题集合对象

        注意：
            由于策略组合的题目空间足够大（加减法合计>5000种组合），
            50道不重复题目总是可以生成的。
        """
        # 使用set进行快速去重（利用Question的__hash__和__eq__）
        questions_set = set()
        # 最大尝试次数，防止极端情况
        max_attempts = count * 10
        attempts = 0

        while len(questions_set) < count and attempts < max_attempts:
            # 随机选择一个策略
            strategy = random.choice(self._strategies)
            question = strategy.generate()
            questions_set.add(question)
            attempts += 1

        # 转为列表并创建Exercise对象
        questions = list(questions_set)[:count]

        # 如果不足（极端情况），继续补充
        if len(questions) < count:
            attempts = 0
            while len(questions) < count:
                strategy = random.choice(self._strategies)
                question = strategy.generate()
                if question not in questions:
                    questions.append(question)
                attempts += 1
                if attempts > count * 20:
                    break

        return Exercise(questions)

    @property
    def strategy_count(self) -> int:
        """获取策略数量"""
        return len(self._strategies)

    @property
    def strategy_names(self) -> List[str]:
        """获取所有策略名称"""
        return [s.get_name() for s in self._strategies]
