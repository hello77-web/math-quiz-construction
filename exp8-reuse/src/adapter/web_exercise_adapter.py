# -*- coding: utf-8 -*-
"""
实验8：基于复用的软件构造 - Web端适配器

将 Exercise 适配为 Web 前端所需的 JSON 格式。
Web端数据较完整，包含题目序号、算式、答案、统计信息。
"""

from .exercise_adapter import ExerciseAdapter


class WebExerciseAdapter(ExerciseAdapter):
    """Web端适配器

    适配格式：
        {
            'platform': 'web',
            'type': 'mixed',
            'count': 10,
            'add_count': 5,
            'sub_count': 5,
            'questions': [
                {'index': 1, 'operand1': 15, 'operator': '+', 'operand2': 23,
                 'display': '15 + 23 = ', 'answer': 38},
                ...
            ]
        }
    """

    def adapt(self) -> dict:
        """适配为Web JSON格式"""
        questions_data = []
        for i, question in enumerate(self._exercise, 1):
            questions_data.append({
                'index': i,
                'id': question.id,
                'operand1': question.operand1,
                'operator': question.operator,
                'operand2': question.operand2,
                'display': f"{question.operand1} {question.operator} {question.operand2} = ",
                'answer': question.answer
            })

        return {
            'platform': 'web',
            'type': self._exercise.type,
            'type_name': self._get_type_name(),
            'count': self._exercise.count,
            'add_count': self._exercise.add_count,
            'sub_count': self._exercise.sub_count,
            'questions': questions_data
        }

    def get_target_platform(self) -> str:
        return 'web'

    def _get_type_name(self) -> str:
        """获取类型中文名"""
        names = {
            'addition': '加法练习',
            'subtraction': '减法练习',
            'mixed': '加减混合练习'
        }
        return names.get(self._exercise.type, '未知')
