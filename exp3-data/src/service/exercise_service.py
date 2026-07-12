# -*- coding: utf-8 -*-
"""
实验3：数据处理的软件构造 - 练习题服务

提供练习题的生成、存储、读取等业务逻辑。

表驱动编程：
    使用 dict 映射练习类型到策略选择逻辑，避免 if-else 链。

契约式编程：
    关键方法包含前置/后置条件assert检查。
"""

from typing import List, Dict, Optional
from ..model.question import Question
from ..model.exercise import Exercise
from ..strategy.addition_strategy import AdditionStrategy
from ..strategy.subtraction_strategy import SubtractionStrategy
from ..strategy.operation_strategy import OperationStrategy
from ..generator.exercise_generator import ExerciseGenerator


class ExerciseService:
    """
    练习题服务

    管理练习题的生成和类型选择。

    表驱动编程（Table-Driven）：
        使用 OPERATION_TABLE dict 将操作类型映射到策略配置，
        替代传统的 if-else 分支。

    使用示例：
        >>> service = ExerciseService()
        >>> exercise = service.generate_exercise(count=10, exercise_type='add')
    """

    # 表驱动编程：操作类型映射表
    # 将 'add'/'sub'/'mix' 映射到对应的策略组合
    OPERATION_TABLE: Dict[str, List[str]] = {
        'add': ['+'],       # 仅加法
        'sub': ['-'],       # 仅减法
        'mix': ['+', '-'],  # 混合
    }

    # 类型中文名映射表
    TYPE_NAME_TABLE: Dict[str, str] = {
        'add': '加法练习',
        'sub': '减法练习',
        'mix': '加减混合练习',
    }

    def __init__(self):
        """初始化服务，创建策略实例"""
        # 策略实例（单例模式 - 服务生命周期内复用）
        self._addition_strategy = AdditionStrategy()
        self._subtraction_strategy = SubtractionStrategy()

        # 策略映射表：运算符 -> 策略实例
        self._strategy_map: Dict[str, OperationStrategy] = {
            '+': self._addition_strategy,
            '-': self._subtraction_strategy,
        }

    def generate_exercise(self, count: int = 50,
                          exercise_type: str = 'mix') -> Exercise:
        """
        生成指定类型和数量的练习题。

        表驱动流程：
            1. 通过 OPERATION_TABLE[exercise_type] 查找对应的策略关键词
            2. 通过 strategy_map 查找策略实例
            3. 创建 ExerciseGenerator 并生成题目

        契约：
            前置条件：
                - count 在 [1, 200] 范围内
                - exercise_type 在 OPERATION_TABLE 的 key 中
            后置条件：
                - 返回的 Exercise.count 等于请求的 count
                - Exercise 中题目不重复

        参数：
            count: 题目数量
            exercise_type: 练习类型 'add' | 'sub' | 'mix'

        返回：
            Exercise: 练习题集合
        """
        # 契约式编程：前置条件检查
        assert 1 <= count <= 200, \
            f"前置条件失败：count必须在[1,200]范围内，实际值: {count}"
        assert exercise_type in self.OPERATION_TABLE, \
            f"前置条件失败：exercise_type必须是{list(self.OPERATION_TABLE.keys())}之一，" \
            f"实际值: {exercise_type}"

        # 表驱动：从表中查找对应的策略
        strategy_keys = self.OPERATION_TABLE[exercise_type]
        strategies = [self._strategy_map[key] for key in strategy_keys
                      if key in self._strategy_map]

        assert len(strategies) > 0, \
            f"后置条件前置检查失败：没有找到对应的策略: {strategy_keys}"

        # 创建生成器并生成题目
        generator = ExerciseGenerator(strategies)
        exercise = generator.generate(count=count)

        # 契约式编程：后置条件检查
        assert exercise.count == count, \
            f"后置条件失败：生成题目数量不匹配，期望{count}，实际{exercise.count}"

        return exercise

    def get_type_name(self, exercise_type: str) -> str:
        """获取练习类型的中文名称"""
        return self.TYPE_NAME_TABLE.get(exercise_type, '未知类型')

    def get_available_types(self) -> List[Dict[str, str]]:
        """获取可用的练习类型列表"""
        return [
            {'value': key, 'name': name}
            for key, name in self.TYPE_NAME_TABLE.items()
        ]
