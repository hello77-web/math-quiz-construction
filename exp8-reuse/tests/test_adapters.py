# -*- coding: utf-8 -*-
"""
实验8：基于复用的软件构造 - 适配器模式单元测试

测试内容：
    1. Web适配器适配格式
    2. 移动端适配器适配格式
    3. 适配器返回正确平台名称
    4. 适配后数据结构正确
"""

import os
import sys
import unittest

# 确保项目根目录在路径中（使src作为包可被导入）
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.adapter.exercise_adapter import ExerciseAdapter
from src.adapter.web_exercise_adapter import WebExerciseAdapter
from src.adapter.mobile_exercise_adapter import MobileExerciseAdapter
from src.model.exercise import Exercise
from src.model.question import Question


class TestAdapters(unittest.TestCase):
    """适配器测试类"""

    def setUp(self):
        """创建测试用Exercise"""
        questions = [
            Question(15, 23, '+'),
            Question(50, 25, '-'),
            Question(7, 8, '+'),
        ]
        self.exercise = Exercise(questions, exercise_type='mixed')

    def test_web_adapter_is_exercise_adapter(self):
        """测试：Web适配器继承ExerciseAdapter"""
        adapter = WebExerciseAdapter(self.exercise)
        self.assertIsInstance(adapter, ExerciseAdapter)

    def test_web_adapter_platform(self):
        """测试：Web适配器返回正确平台"""
        adapter = WebExerciseAdapter(self.exercise)
        self.assertEqual(adapter.get_target_platform(), 'web')

    def test_web_adapter_format(self):
        """测试：Web适配器数据格式正确"""
        adapter = WebExerciseAdapter(self.exercise)
        data = adapter.adapt()

        self.assertEqual(data['platform'], 'web')
        self.assertEqual(data['type'], 'mixed')
        self.assertEqual(data['count'], 3)
        self.assertEqual(data['add_count'], 2)
        self.assertEqual(data['sub_count'], 1)
        self.assertEqual(len(data['questions']), 3)

        # 检查每题数据
        q1 = data['questions'][0]
        self.assertEqual(q1['index'], 1)
        self.assertEqual(q1['operand1'], 15)
        self.assertEqual(q1['operator'], '+')
        self.assertEqual(q1['operand2'], 23)
        self.assertEqual(q1['answer'], 38)
        self.assertIn('display', q1)

    def test_web_adapter_type_name(self):
        """测试：Web适配器返回类型中文名"""
        exercise = Exercise([Question(1, 1, '+')], exercise_type='addition')
        adapter = WebExerciseAdapter(exercise)
        data = adapter.adapt()
        self.assertEqual(data['type_name'], '加法练习')

    def test_mobile_adapter_is_exercise_adapter(self):
        """测试：移动端适配器继承ExerciseAdapter"""
        adapter = MobileExerciseAdapter(self.exercise)
        self.assertIsInstance(adapter, ExerciseAdapter)

    def test_mobile_adapter_platform(self):
        """测试：移动端适配器返回正确平台"""
        adapter = MobileExerciseAdapter(self.exercise)
        self.assertEqual(adapter.get_target_platform(), 'mobile')

    def test_mobile_adapter_format(self):
        """测试：移动端适配器数据格式正确（简化版）"""
        adapter = MobileExerciseAdapter(self.exercise)
        data = adapter.adapt()

        self.assertEqual(data['platform'], 'mobile')
        self.assertEqual(data['total'], 3)
        self.assertEqual(data['current'], 0)
        self.assertEqual(len(data['items']), 3)

        # 检查每题数据（紧凑格式）
        item1 = data['items'][0]
        self.assertEqual(item1['n'], 1)
        self.assertEqual(item1['q'], '15+23=')
        self.assertEqual(item1['a'], 38)

    def test_mobile_adapter_compact_format(self):
        """测试：移动端适配器生成紧凑格式（无空格）"""
        adapter = MobileExerciseAdapter(self.exercise)
        data = adapter.adapt()

        for item in data['items']:
            # 紧凑格式不应包含空格
            self.assertNotIn(' ', item['q'])
            # 字段名应简短
            self.assertIn('n', item)
            self.assertIn('q', item)
            self.assertIn('a', item)

    def test_adapter_exercise_property(self):
        """测试：适配器可访问被适配的Exercise"""
        adapter = WebExerciseAdapter(self.exercise)
        self.assertEqual(adapter.exercise, self.exercise)
        self.assertEqual(adapter.exercise.count, 3)

    def test_web_vs_mobile_difference(self):
        """测试：Web和移动端适配器返回不同格式"""
        web_data = WebExerciseAdapter(self.exercise).adapt()
        mobile_data = MobileExerciseAdapter(self.exercise).adapt()

        # 平台不同
        self.assertNotEqual(web_data['platform'], mobile_data['platform'])

        # Web有questions数组，移动端有items数组
        self.assertIn('questions', web_data)
        self.assertIn('items', mobile_data)

        # Web数据更完整（有display字段），移动端更紧凑（字段名短）
        self.assertIn('display', web_data['questions'][0])
        self.assertNotIn('display', mobile_data['items'][0])


if __name__ == '__main__':
    unittest.main(verbosity=2)
