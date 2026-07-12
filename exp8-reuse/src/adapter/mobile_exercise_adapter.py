# -*- coding: utf-8 -*-
"""
实验8：基于复用的软件构造 - 移动端适配器

将 Exercise 适配为移动端格式（简化数据，适配小屏幕）。
移动端数据更精简：每题只返回一个简短字符串，减少传输数据量。
"""

from .exercise_adapter import ExerciseAdapter


class MobileExerciseAdapter(ExerciseAdapter):
    """移动端适配器

    适配格式（简化版）：
        {
            'platform': 'mobile',
            'total': 10,
            'current': 0,
            'items': [
                {'n': 1, 'q': '15+23=', 'a': 38},
                {'n': 2, 'q': '50-25=', 'a': 25},
                ...
            ]
        }

    设计说明：
        - 字段名缩短（n=序号, q=题目, a=答案），减少JSON体积
        - 题目用紧凑字符串表示，适配手机小屏幕
        - 不包含统计信息，由前端自行计算
    """

    def adapt(self) -> dict:
        """适配为移动端JSON格式"""
        items = []
        for i, question in enumerate(self._exercise, 1):
            # 紧凑格式：去掉空格，缩短字段名
            compact_question = f"{question.operand1}{question.operator}{question.operand2}="
            items.append({
                'n': i,          # 序号
                'q': compact_question,  # 题目（紧凑）
                'a': question.answer    # 答案
            })

        return {
            'platform': 'mobile',
            'total': self._exercise.count,
            'current': 0,  # 当前题目索引
            'items': items
        }

    def get_target_platform(self) -> str:
        return 'mobile'
