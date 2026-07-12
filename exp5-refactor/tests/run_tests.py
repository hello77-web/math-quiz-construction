# -*- coding: utf-8 -*-
"""
实验5：TDD测试运行器

TDD流程：先运行测试，再启动应用。
此脚本可独立运行，也可被app.py调用。
"""

import sys
import os

# 确保 src 在路径中
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import unittest


def run_all_tests():
    """运行所有测试"""
    # 发现并加载所有测试
    loader = unittest.TestLoader()
    test_dir = os.path.dirname(os.path.abspath(__file__))
    suite = loader.discover(test_dir, pattern='test_*.py')

    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    return result.wasSuccessful()


if __name__ == '__main__':
    print("=" * 60)
    print("  实验5：TDD测试套件")
    print("  测试先行（Test-Driven Development）")
    print("=" * 60)
    print()

    success = run_all_tests()

    print()
    if success:
        print("  [结果] 所有测试通过！")
        sys.exit(0)
    else:
        print("  [结果] 存在失败的测试！")
        sys.exit(1)
