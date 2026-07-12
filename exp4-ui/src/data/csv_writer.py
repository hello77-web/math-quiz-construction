# -*- coding: utf-8 -*-
"""CSV写入器"""
import csv
import os
from typing import List
from ..model.question import Question
from ..model.answer import Answer
from ..model.exercise_result import ExerciseResult


class CsvWriter:
    @staticmethod
    def write_exercise(filepath: str, questions: List[Question], include_answers: bool = False) -> str:
        dir_path = os.path.dirname(filepath)
        if dir_path and not os.path.exists(dir_path):
            os.makedirs(dir_path, exist_ok=True)
        if not filepath.lower().endswith('.csv'):
            filepath += '.csv'
        with open(filepath, 'w', encoding='utf-8-sig', newline='') as f:
            writer = csv.writer(f)
            headers = ['题号', '操作数1', '运算符', '操作数2']
            if include_answers:
                headers.append('正确答案')
            writer.writerow(headers)
            for i, q in enumerate(questions, start=1):
                row = [i, q.operand1, q.operator, q.operand2]
                if include_answers:
                    row.append(q.answer)
                writer.writerow(row)
        return filepath

    @staticmethod
    def write_result(filepath: str, result: ExerciseResult) -> str:
        dir_path = os.path.dirname(filepath)
        if dir_path and not os.path.exists(dir_path):
            os.makedirs(dir_path, exist_ok=True)
        if not filepath.lower().endswith('.csv'):
            filepath += '.csv'
        with open(filepath, 'w', encoding='utf-8-sig', newline='') as f:
            writer = csv.writer(f)
            from datetime import datetime
            writer.writerow(['=== 练习评分统计 ==='])
            writer.writerow(['总题数', result.total])
            writer.writerow(['正确数', result.correct_count])
            writer.writerow(['错误数', result.wrong_count])
            writer.writerow(['得分', f"{result.score}分"])
            writer.writerow(['正确率', f"{result.accuracy}%"])
            writer.writerow(['等级', result.get_grade()])
            writer.writerow(['评阅时间', datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
            writer.writerow([])
            writer.writerow(['题号', '操作数1', '运算符', '操作数2', '正确答案', '用户答案', '是否正确'])
            for i, a in enumerate(result.answers, start=1):
                writer.writerow([i, a.question.operand1, a.question.operator,
                                a.question.operand2, a.correct_answer,
                                a.user_answer, '对' if a.is_correct else '错'])
        return filepath
