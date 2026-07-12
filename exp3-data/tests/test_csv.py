# -*- coding: utf-8 -*-
"""
实验3：数据处理的软件构造 - CSV操作单元测试

测试CSV读写、数据验证功能。
"""

import os
import sys
import unittest
import tempfile

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.model import Question, Answer, ExerciseResult
from src.data import CsvReader, CsvWriter, DataValidator
from src.service import ExerciseService, GradingService


class TestDataValidator(unittest.TestCase):
    """数据验证器测试"""

    def test_validate_operand_valid(self):
        """测试有效操作数验证"""
        self.assertEqual(DataValidator.validate_operand(0), 0)
        self.assertEqual(DataValidator.validate_operand(50), 50)
        self.assertEqual(DataValidator.validate_operand(100), 100)
        self.assertEqual(DataValidator.validate_operand("50"), 50)

    def test_validate_operand_invalid(self):
        """测试无效操作数验证"""
        with self.assertRaises(ValueError):
            DataValidator.validate_operand(-1)
        with self.assertRaises(ValueError):
            DataValidator.validate_operand(101)
        with self.assertRaises(ValueError):
            DataValidator.validate_operand("abc")

    def test_validate_operator_valid(self):
        """测试有效运算符验证"""
        self.assertEqual(DataValidator.validate_operator('+'), '+')
        self.assertEqual(DataValidator.validate_operator('-'), '-')
        self.assertEqual(DataValidator.validate_operator(' + '), '+')

    def test_validate_operator_invalid(self):
        """测试无效运算符验证"""
        with self.assertRaises(ValueError):
            DataValidator.validate_operator('*')
        with self.assertRaises(ValueError):
            DataValidator.validate_operator('abc')

    def test_validate_question_count(self):
        """测试题目数量验证"""
        self.assertEqual(DataValidator.validate_question_count(1), 1)
        self.assertEqual(DataValidator.validate_question_count(200), 200)
        self.assertEqual(DataValidator.validate_question_count("50"), 50)

        with self.assertRaises(ValueError):
            DataValidator.validate_question_count(0)
        with self.assertRaises(ValueError):
            DataValidator.validate_question_count(201)

    def test_validate_exercise_type(self):
        """测试练习类型验证"""
        self.assertEqual(DataValidator.validate_exercise_type('add'), 'add')
        self.assertEqual(DataValidator.validate_exercise_type('sub'), 'sub')
        self.assertEqual(DataValidator.validate_exercise_type('mix'), 'mix')
        self.assertEqual(DataValidator.validate_exercise_type('addition'), 'add')

        with self.assertRaises(ValueError):
            DataValidator.validate_exercise_type('multiply')

    def test_validate_answer_format(self):
        """测试答案格式验证"""
        self.assertEqual(DataValidator.validate_answer_format(8), 8)
        self.assertEqual(DataValidator.validate_answer_format("42"), 42)
        self.assertEqual(DataValidator.validate_answer_format("-5"), -5)

        with self.assertRaises(ValueError):
            DataValidator.validate_answer_format("abc")

    def test_validate_math_result(self):
        """测试数学结果验证"""
        self.assertTrue(DataValidator.validate_math_result(3, '+', 5, 8))
        self.assertTrue(DataValidator.validate_math_result(10, '-', 3, 7))
        self.assertFalse(DataValidator.validate_math_result(3, '+', 5, 9))


class TestCsvWriter(unittest.TestCase):
    """CSV写入器测试"""

    def setUp(self):
        self.csv_writer = CsvWriter()
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_write_exercise(self):
        """测试写入练习题CSV"""
        questions = [
            Question(3, 5, '+'),
            Question(10, 6, '-'),
            Question(20, 15, '+'),
        ]
        filepath = os.path.join(self.temp_dir, 'test_exercise.csv')
        result_path = self.csv_writer.write_exercise(filepath, questions, include_answers=True)

        self.assertTrue(os.path.exists(result_path))

        # 验证内容
        with open(result_path, 'r', encoding='utf-8-sig') as f:
            content = f.read()
            self.assertIn('3,+,5', content)
            self.assertIn('10,-,6', content)

    def test_write_answers(self):
        """测试写入答案CSV"""
        questions = [Question(3, 5, '+'), Question(10, 3, '-')]
        answers = [Answer(questions[0], 8), Answer(questions[1], 6)]
        filepath = os.path.join(self.temp_dir, 'test_answers.csv')
        result_path = self.csv_writer.write_answers(filepath, answers)

        self.assertTrue(os.path.exists(result_path))

    def test_write_result(self):
        """测试写入结果CSV"""
        questions = [Question(3, 5, '+'), Question(10, 3, '-')]
        answers = [Answer(questions[0], 8), Answer(questions[1], 5)]
        result = ExerciseResult(answers)
        filepath = os.path.join(self.temp_dir, 'test_result.csv')
        result_path = self.csv_writer.write_result(filepath, result)

        self.assertTrue(os.path.exists(result_path))


class TestCsvReader(unittest.TestCase):
    """CSV读取器测试"""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.csv_writer = CsvWriter()

    def tearDown(self):
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_read_questions_from_generated_csv(self):
        """测试读取写入再读出的完整性"""
        questions = [
            Question(3, 5, '+'),
            Question(10, 6, '-'),
            Question(20, 15, '+'),
        ]
        filepath = os.path.join(self.temp_dir, 'test.csv')
        written_path = self.csv_writer.write_exercise(filepath, questions, include_answers=True)

        read_questions = CsvReader.read_questions(written_path)
        self.assertEqual(len(read_questions), 3)
        self.assertEqual(read_questions[0].operand1, 3)
        self.assertEqual(read_questions[0].operator, '+')

    def test_read_file_not_found(self):
        """测试文件不存在的异常处理"""
        with self.assertRaises(FileNotFoundError):
            CsvReader.read_questions('nonexistent.csv')

    def test_read_empty_csv(self):
        """测试空CSV文件"""
        filepath = os.path.join(self.temp_dir, 'empty.csv')
        with open(filepath, 'w', encoding='utf-8-sig') as f:
            f.write('题号,操作数1,运算符,操作数2,正确答案\n')

        questions = CsvReader.read_questions(filepath)
        self.assertEqual(len(questions), 0)


class TestExerciseService(unittest.TestCase):
    """练习题服务测试"""

    def setUp(self):
        self.service = ExerciseService()

    def test_generate_addition(self):
        """测试生成加法练习"""
        exercise = self.service.generate_exercise(count=10, exercise_type='add')
        self.assertEqual(exercise.count, 10)
        for q in exercise:
            self.assertEqual(q.operator, '+')

    def test_generate_subtraction(self):
        """测试生成减法练习"""
        exercise = self.service.generate_exercise(count=10, exercise_type='sub')
        self.assertEqual(exercise.count, 10)
        for q in exercise:
            self.assertEqual(q.operator, '-')

    def test_generate_mixed(self):
        """测试生成混合练习"""
        exercise = self.service.generate_exercise(count=20, exercise_type='mix')
        self.assertEqual(exercise.count, 20)
        total_add = exercise.add_count
        total_sub = exercise.sub_count
        self.assertEqual(total_add + total_sub, 20)

    def test_generate_invalid_type(self):
        """测试无效类型"""
        with self.assertRaises(AssertionError):
            self.service.generate_exercise(count=10, exercise_type='invalid')

    def test_type_name_table(self):
        """测试表驱动映射"""
        self.assertEqual(self.service.get_type_name('add'), '加法练习')
        self.assertEqual(self.service.get_type_name('sub'), '减法练习')
        self.assertEqual(self.service.get_type_name('mix'), '加减混合练习')

    def test_available_types(self):
        """测试获取可用类型列表"""
        types = self.service.get_available_types()
        self.assertEqual(len(types), 3)
        type_values = [t['value'] for t in types]
        self.assertIn('add', type_values)
        self.assertIn('sub', type_values)
        self.assertIn('mix', type_values)


class TestGradingService(unittest.TestCase):
    """判题服务测试"""

    def setUp(self):
        self.service = GradingService()

    def test_grade_all_correct(self):
        """测试全部答对的判题"""
        questions = [
            Question(3, 5, '+'),
            Question(10, 6, '-'),
            Question(20, 15, '+'),
        ]
        user_answers = [8, 4, 35]
        result, answers = self.service.grade(questions, user_answers)

        self.assertEqual(result.total, 3)
        self.assertEqual(result.correct_count, 3)
        self.assertEqual(result.score, 100.0)
        self.assertTrue(result.is_perfect)

    def test_grade_all_wrong(self):
        """测试全部答错的判题"""
        questions = [
            Question(3, 5, '+'),
            Question(10, 6, '-'),
        ]
        user_answers = [99, 99]
        result, answers = self.service.grade(questions, user_answers)

        self.assertEqual(result.correct_count, 0)
        self.assertEqual(result.score, 0.0)

    def test_grade_partial(self):
        """测试部分答对的判题"""
        questions = [
            Question(3, 5, '+'),     # 正确答案: 8
            Question(10, 6, '-'),    # 正确答案: 4
            Question(20, 15, '+'),   # 正确答案: 35
        ]
        user_answers = [8, 99, 35]
        result, answers = self.service.grade(questions, user_answers)

        self.assertEqual(result.correct_count, 2)
        self.assertEqual(result.wrong_count, 1)
        self.assertAlmostEqual(result.score, 66.7, delta=0.1)

    def test_grade_wrong_count(self):
        """测试题目和答案数量不匹配"""
        questions = [Question(3, 5, '+')]
        user_answers = [8, 9]
        with self.assertRaises(AssertionError):
            self.service.grade(questions, user_answers)

    def test_grade_string_answers(self):
        """测试字符串类型答案"""
        questions = [Question(3, 5, '+'), Question(10, 3, '-')]
        user_answers = ['8', '7']
        result, answers = self.service.grade(questions, user_answers)
        self.assertEqual(result.correct_count, 2)

    def test_invalid_answer_handling(self):
        """测试无效答案的防御性处理"""
        questions = [Question(3, 5, '+')]
        user_answers = ['not_a_number']
        result, answers = self.service.grade(questions, user_answers)
        self.assertEqual(result.correct_count, 0)  # 应计为错误


class TestExerciseResult(unittest.TestCase):
    """练习结果测试"""

    def test_perfect_result(self):
        """测试满分结果"""
        q1 = Question(3, 5, '+')
        q2 = Question(10, 3, '-')
        answers = [Answer(q1, 8), Answer(q2, 7)]
        result = ExerciseResult(answers)

        self.assertEqual(result.score, 100.0)
        self.assertTrue(result.is_perfect)
        self.assertEqual(result.get_grade(), '优秀')

    def test_zero_result(self):
        """测试零分结果"""
        q1 = Question(3, 5, '+')
        q2 = Question(10, 3, '-')
        answers = [Answer(q1, 99), Answer(q2, 99)]
        result = ExerciseResult(answers)

        self.assertEqual(result.score, 0.0)
        self.assertEqual(result.get_grade(), '不及格')

    def test_empty_result(self):
        """测试空结果"""
        result = ExerciseResult([])
        self.assertEqual(result.total, 0)
        self.assertEqual(result.score, 0.0)


if __name__ == '__main__':
    unittest.main()
