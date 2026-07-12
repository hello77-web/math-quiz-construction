# -*- coding: utf-8 -*-
"""
实验2：面向对象的软件构造 - 单元测试

本测试模块全面测试面向对象设计的正确性：
    - 策略模式：加法/减法策略的正确性
    - 迭代器模式：Exercise的迭代器协议
    - 封装：Question类的数据封装
    - SOLID原则验证
    - 边界值测试
"""

import sys
import os
import unittest

# 将 src 目录加入模块搜索路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.model.question import Question
from src.model.exercise import Exercise
from src.strategy.operation_strategy import OperationStrategy
from src.strategy.addition_strategy import AdditionStrategy
from src.strategy.subtraction_strategy import SubtractionStrategy
from src.generator.exercise_generator import ExerciseGenerator
from src.view.exercise_printer import ExercisePrinter


# ============================
# Question类测试（封装）
# ============================

class TestQuestion(unittest.TestCase):
    """Question类单元测试 - 验证封装和基本功能"""

    def test_question_creation(self):
        """测试：Question对象创建"""
        q = Question(3, 5, '+')
        self.assertEqual(q.operand1, 3)
        self.assertEqual(q.operand2, 5)
        self.assertEqual(q.operator, '+')

    def test_addition_calculate(self):
        """测试：加法计算正确"""
        q = Question(30, 45, '+')
        self.assertEqual(q.answer, 75)

    def test_subtraction_calculate(self):
        """测试：减法计算正确"""
        q = Question(80, 25, '-')
        self.assertEqual(q.answer, 55)

    def test_answer_is_readonly(self):
        """测试：answer是只读属性"""
        q = Question(10, 5, '+')
        self.assertEqual(q.answer, 15)
        # 验证通过property只读
        with self.assertRaises(AttributeError):
            q.answer = 20

    def test_to_dict(self):
        """测试：to_dict序列化"""
        q = Question(3, 5, '+')
        d = q.to_dict()
        self.assertEqual(d['operand1'], 3)
        self.assertEqual(d['operand2'], 5)
        self.assertEqual(d['operator'], '+')
        self.assertEqual(d['answer'], 8)

    def test_to_display_dict_with_answer(self):
        """测试：显示字典（含答案）"""
        q = Question(7, 3, '-')
        d = q.to_display_dict(show_answer=True)
        self.assertIn('answer', d)
        self.assertEqual(d['answer'], 4)

    def test_to_display_dict_without_answer(self):
        """测试：显示字典（不含答案）"""
        q = Question(7, 3, '-')
        d = q.to_display_dict(show_answer=False)
        self.assertNotIn('answer', d)

    def test_str_representation(self):
        """测试：多态 - __str__方法"""
        q = Question(3, 5, '+')
        self.assertEqual(str(q), "3 + 5 = 8")

    def test_equality_addition_commutative(self):
        """测试：加法相等（交换律）"""
        q1 = Question(3, 5, '+')
        q2 = Question(5, 3, '+')
        self.assertEqual(q1, q2)

    def test_equality_subtraction_non_commutative(self):
        """测试：减法相等（不满足交换律）"""
        q1 = Question(8, 3, '-')
        q2 = Question(3, 8, '-')
        self.assertNotEqual(q1, q2)

    def test_hash_addition(self):
        """测试：加法哈希（交换律下相同）"""
        q1 = Question(3, 5, '+')
        q2 = Question(5, 3, '+')
        self.assertEqual(hash(q1), hash(q2))
        # 可以放入set中去重
        s = {q1, q2}
        self.assertEqual(len(s), 1)

    def test_different_operator_not_equal(self):
        """测试：不同运算符不相等"""
        q1 = Question(5, 3, '+')
        q2 = Question(5, 3, '-')
        self.assertNotEqual(q1, q2)


# ============================
# Exercise类测试（迭代器模式）
# ============================

class TestExercise(unittest.TestCase):
    """Exercise类单元测试 - 验证迭代器模式"""

    def setUp(self):
        """准备测试数据"""
        self.q1 = Question(3, 5, '+')
        self.q2 = Question(10, 3, '-')
        self.q3 = Question(20, 15, '+')
        self.exercise = Exercise([self.q1, self.q2, self.q3])

    def test_count(self):
        """测试：题目数量统计"""
        self.assertEqual(self.exercise.count, 3)

    def test_add_count(self):
        """测试：加法题数量统计"""
        self.assertEqual(self.exercise.add_count, 2)

    def test_sub_count(self):
        """测试：减法题数量统计"""
        self.assertEqual(self.exercise.sub_count, 1)

    def test_add_question(self):
        """测试：添加题目"""
        exercise = Exercise()
        exercise.add(Question(1, 1, '+'))
        self.assertEqual(exercise.count, 1)

    def test_iterator_protocol(self):
        """测试：迭代器协议 - 支持for循环"""
        count = 0
        for q in self.exercise:
            self.assertIsInstance(q, Question)
            count += 1
        self.assertEqual(count, 3)

    def test_iterator_raises_stop(self):
        """测试：迭代器正确抛出StopIteration"""
        exercise = Exercise([])
        with self.assertRaises(StopIteration):
            next(iter(exercise))

    def test_index_access(self):
        """测试：通过索引访问题目"""
        q = self.exercise[0]
        self.assertEqual(q.operand1, 3)
        self.assertEqual(q.operator, '+')

    def test_len(self):
        """测试：len()支持"""
        self.assertEqual(len(self.exercise), 3)


# ============================
# 策略模式测试
# ============================

class TestStrategyPattern(unittest.TestCase):
    """策略模式单元测试"""

    def test_operation_strategy_is_abstract(self):
        """测试：OperationStrategy是抽象类，不能直接实例化"""
        with self.assertRaises(TypeError):
            OperationStrategy()

    def test_addition_strategy_inheritance(self):
        """测试：AdditionStrategy正确继承OperationStrategy"""
        strategy = AdditionStrategy()
        self.assertIsInstance(strategy, OperationStrategy)

    def test_subtraction_strategy_inheritance(self):
        """测试：SubtractionStrategy正确继承OperationStrategy"""
        strategy = SubtractionStrategy()
        self.assertIsInstance(strategy, OperationStrategy)

    def test_addition_result_not_exceed_100(self):
        """测试：加法策略 - 结果不超过100（大量样本测试）"""
        strategy = AdditionStrategy()
        for _ in range(500):
            q = strategy.generate()
            self.assertLessEqual(q.answer, 100,
                                 f"加法超限: {q.operand1} + {q.operand2} = {q.answer}")
            self.assertTrue(0 <= q.operand1 <= 100)
            self.assertTrue(0 <= q.operand2 <= 100)

    def test_subtraction_result_not_negative(self):
        """测试：减法策略 - 结果不小于0（大量样本测试）"""
        strategy = SubtractionStrategy()
        for _ in range(500):
            q = strategy.generate()
            self.assertGreaterEqual(q.answer, 0,
                                    f"减法为负: {q.operand1} - {q.operand2} = {q.answer}")
            self.assertTrue(0 <= q.operand1 <= 100)
            self.assertTrue(0 <= q.operand2 <= q.operand1)

    def test_strategy_lsp_compliance(self):
        """测试：里氏代换原则 - 策略可互换使用"""
        def use_strategy(s: OperationStrategy):
            """接受抽象策略类型的函数，验证LSP"""
            q = s.generate()
            self.assertIsInstance(q, Question)
            self.assertTrue(0 <= q.answer <= 100)

        # 加法策略和减法策略都可以传入
        use_strategy(AdditionStrategy())
        use_strategy(SubtractionStrategy())


# ============================
# ExerciseGenerator测试
# ============================

class TestExerciseGenerator(unittest.TestCase):
    """练习题生成器单元测试"""

    def setUp(self):
        """准备生成器实例"""
        strategies = [AdditionStrategy(), SubtractionStrategy()]
        self.generator = ExerciseGenerator(strategies)

    def test_generate_count(self):
        """测试：生成指定数量的题目"""
        for count in [10, 20, 50]:
            with self.subTest(count=count):
                exercise = self.generator.generate(count)
                self.assertEqual(exercise.count, count)

    def test_generate_no_duplicates(self):
        """测试：生成的题目无重复"""
        exercise = self.generator.generate(50)
        questions = exercise.get_all()
        # 利用set检查重复（依赖Question的__hash__和__eq__）
        unique = set(questions)
        self.assertEqual(len(unique), len(questions),
                         f"存在重复题目，set大小={len(unique)}，列表大小={len(questions)}")

    def test_generate_contains_both_operators(self):
        """测试：生成题目包含加法和减法"""
        exercise = self.generator.generate(50)
        self.assertGreater(exercise.add_count, 0, "应至少有加法题")
        self.assertGreater(exercise.sub_count, 0, "应至少有减法题")

    def test_dependency_injection(self):
        """测试：依赖注入 - 可注入不同策略组合"""
        # 只用加法策略
        gen = ExerciseGenerator([AdditionStrategy()])
        exercise = gen.generate(20)
        self.assertEqual(exercise.add_count, 20)
        self.assertEqual(exercise.sub_count, 0)

        # 只用减法策略
        gen2 = ExerciseGenerator([SubtractionStrategy()])
        exercise2 = gen2.generate(20)
        self.assertEqual(exercise2.add_count, 0)
        self.assertEqual(exercise2.sub_count, 20)

    def test_strategy_count(self):
        """测试：获取策略数量"""
        self.assertEqual(self.generator.strategy_count, 2)
        self.assertEqual(len(self.generator.strategy_names), 2)


# ============================
# ExercisePrinter测试
# ============================

class TestExercisePrinter(unittest.TestCase):
    """打印视图单元测试"""

    def setUp(self):
        questions = [
            Question(3, 5, '+'),
            Question(10, 3, '-'),
        ]
        self.exercise = Exercise(questions)
        self.printer = ExercisePrinter()

    def test_format_as_json_no_answer(self):
        """测试：JSON格式（不含答案）"""
        rows = self.printer.format_as_json(self.exercise, show_answer=False)
        self.assertEqual(len(rows), 1)  # 2题1行
        self.assertNotIn('answer', rows[0][0])

    def test_format_as_json_with_answer(self):
        """测试：JSON格式（含答案）"""
        rows = self.printer.format_as_json(self.exercise, show_answer=True)
        self.assertIn('answer', rows[0][0])
        self.assertEqual(rows[0][0]['answer'], 8)

    def test_format_as_text_no_answer(self):
        """测试：文本格式（不含答案）"""
        text = self.printer.format_as_text(self.exercise, show_answer=False)
        self.assertIn('___', text)
        self.assertNotIn('= 8', text)

    def test_format_as_text_with_answer(self):
        """测试：文本格式（含答案）"""
        text = self.printer.format_as_text(self.exercise, show_answer=True)
        self.assertIn('= 8', text)


# ============================
# 边界值测试
# ============================

class TestBoundaryValues(unittest.TestCase):
    """边界值测试"""

    def test_boundary_addition_0_plus_0(self):
        """边界测试：0 + 0"""
        strategy = AdditionStrategy()
        # 由于是随机生成，构造边界值测试逻辑
        q = Question(0, 0, '+')
        self.assertEqual(q.answer, 0)

    def test_boundary_addition_100_plus_0(self):
        """边界测试：100 + 0"""
        q = Question(100, 0, '+')
        self.assertEqual(q.answer, 100)
        self.assertLessEqual(q.answer, 100)

    def test_boundary_addition_50_plus_50(self):
        """边界测试：50 + 50"""
        q = Question(50, 50, '+')
        self.assertEqual(q.answer, 100)
        self.assertLessEqual(q.answer, 100)

    def test_boundary_subtraction_0_minus_0(self):
        """边界测试：0 - 0"""
        q = Question(0, 0, '-')
        self.assertEqual(q.answer, 0)
        self.assertGreaterEqual(q.answer, 0)

    def test_boundary_subtraction_100_minus_100(self):
        """边界测试：100 - 100"""
        q = Question(100, 100, '-')
        self.assertEqual(q.answer, 0)

    def test_boundary_subtraction_100_minus_0(self):
        """边界测试：100 - 0"""
        q = Question(100, 0, '-')
        self.assertEqual(q.answer, 100)

    def test_boundary_subtraction_50_minus_50(self):
        """边界测试：50 - 50"""
        q = Question(50, 50, '-')
        self.assertEqual(q.answer, 0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
