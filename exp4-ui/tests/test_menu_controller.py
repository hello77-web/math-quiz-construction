# -*- coding: utf-8 -*-
"""
实验4：用户交互的软件构造 - 菜单控制器单元测试

测试状态机的状态转换逻辑。
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.controller import MenuController, MenuState


class TestMenuControllerTransitions(unittest.TestCase):
    """菜单控制器状态转换测试"""

    def test_initial_state(self):
        """测试初始状态"""
        controller = MenuController(MenuState.MAIN)
        self.assertEqual(controller.current_state, MenuState.MAIN)

    def test_valid_transition_main_to_generate(self):
        """测试 MAIN → GENERATE 转换"""
        controller = MenuController(MenuState.MAIN)
        self.assertTrue(controller.can_transition_to(MenuState.GENERATE))
        result = controller.go_to_generate()
        self.assertTrue(result)
        self.assertEqual(controller.current_state, MenuState.GENERATE)

    def test_valid_transition_main_to_practice(self):
        """测试 MAIN → PRACTICE 转换"""
        controller = MenuController(MenuState.MAIN)
        self.assertTrue(controller.can_transition_to(MenuState.PRACTICE))
        result = controller.go_to_practice()
        self.assertTrue(result)
        self.assertEqual(controller.current_state, MenuState.PRACTICE)

    def test_valid_transition_main_to_result(self):
        """测试 MAIN → RESULT 转换"""
        controller = MenuController(MenuState.MAIN)
        self.assertTrue(controller.can_transition_to(MenuState.RESULT))
        result = controller.go_to_result()
        self.assertTrue(result)
        self.assertEqual(controller.current_state, MenuState.RESULT)

    def test_valid_transition_generate_to_practice(self):
        """测试 GENERATE → PRACTICE 转换"""
        controller = MenuController(MenuState.GENERATE)
        self.assertTrue(controller.can_transition_to(MenuState.PRACTICE))
        result = controller.go_to_practice()
        self.assertTrue(result)
        self.assertEqual(controller.current_state, MenuState.PRACTICE)

    def test_valid_transition_generate_to_main(self):
        """测试 GENERATE → MAIN 转换"""
        controller = MenuController(MenuState.GENERATE)
        self.assertTrue(controller.can_transition_to(MenuState.MAIN))
        result = controller.go_to_main()
        self.assertTrue(result)
        self.assertEqual(controller.current_state, MenuState.MAIN)

    def test_valid_transition_practice_to_result(self):
        """测试 PRACTICE → RESULT 转换"""
        controller = MenuController(MenuState.PRACTICE)
        self.assertTrue(controller.can_transition_to(MenuState.RESULT))
        result = controller.go_to_result()
        self.assertTrue(result)
        self.assertEqual(controller.current_state, MenuState.RESULT)

    def test_valid_transition_result_to_main(self):
        """测试 RESULT → MAIN 转换"""
        controller = MenuController(MenuState.RESULT)
        self.assertTrue(controller.can_transition_to(MenuState.MAIN))
        result = controller.go_to_main()
        self.assertTrue(result)
        self.assertEqual(controller.current_state, MenuState.MAIN)

    def test_invalid_transition_generate_to_result(self):
        """测试不允许 GENERATE → RESULT 转换"""
        controller = MenuController(MenuState.GENERATE)
        self.assertFalse(controller.can_transition_to(MenuState.RESULT))
        with self.assertRaises(ValueError):
            controller.transition(MenuState.RESULT)

    def test_invalid_transition_practice_to_generate(self):
        """测试不允许 PRACTICE → GENERATE 转换"""
        controller = MenuController(MenuState.PRACTICE)
        self.assertFalse(controller.can_transition_to(MenuState.GENERATE))
        with self.assertRaises(ValueError):
            controller.transition(MenuState.GENERATE)

    def test_transition_preserves_previous_state(self):
        """测试状态转换保存前一个状态"""
        controller = MenuController(MenuState.MAIN)
        controller.go_to_generate()
        self.assertEqual(controller.previous_state, MenuState.MAIN)

    def test_go_to_main_convenience_method(self):
        """测试便捷方法 go_to_main"""
        controller = MenuController(MenuState.GENERATE)
        controller.go_to_main()
        self.assertEqual(controller.current_state, MenuState.MAIN)

    def test_get_template(self):
        """测试获取模板名"""
        controller = MenuController(MenuState.GENERATE)
        self.assertEqual(controller.get_template(), 'generate.html')
        controller.go_to_practice()
        self.assertEqual(controller.get_template(), 'practice.html')

    def test_get_title(self):
        """测试获取页面标题"""
        controller = MenuController(MenuState.RESULT)
        self.assertEqual(controller.get_title(), '练习成绩')

    def test_get_transition_info(self):
        """测试获取转换信息"""
        controller = MenuController(MenuState.MAIN)
        info = controller.get_transition_info()
        self.assertEqual(info['current_state'], 'main')
        self.assertIn('generate', info['allowed_transitions'])
        self.assertIn('practice', info['allowed_transitions'])
        self.assertIn('result', info['allowed_transitions'])
        self.assertIsNone(info['previous_state'])


class TestMenuStateEnum(unittest.TestCase):
    """MenuState枚举测试"""

    def test_enum_values(self):
        """测试枚举值"""
        self.assertEqual(MenuState.MAIN.value, 'main')
        self.assertEqual(MenuState.GENERATE.value, 'generate')
        self.assertEqual(MenuState.PRACTICE.value, 'practice')
        self.assertEqual(MenuState.RESULT.value, 'result')

    def test_enum_count(self):
        """测试枚举成员数量"""
        self.assertEqual(len(MenuState), 4)


if __name__ == '__main__':
    unittest.main()
