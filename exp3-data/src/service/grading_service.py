# -*- coding: utf-8 -*-
"""
实验3：数据处理的软件构造 - 判题打分服务

提供答案判题、评分计算、结果保存等业务逻辑。

契约式编程：
    方法包含前置/后置条件断言。
"""

import os
from typing import List, Tuple
from ..model.question import Question
from ..model.answer import Answer
from ..model.exercise import Exercise
from ..model.exercise_result import ExerciseResult
from ..data.csv_writer import CsvWriter


class GradingService:
    """
    判题打分服务

    负责对比用户答案和正确答案，计算得分，保存结果。

    契约：
        - 前置条件：answers列表非空，questions列表非空
        - 后置条件：result.total == len(answers)
    """

    def __init__(self):
        self._csv_writer = CsvWriter()

    def grade(self, questions: List[Question],
              user_answers: List[int]) -> Tuple[ExerciseResult, List[Answer]]:
        """
        判题打分。

        对比每道题的正确答案和用户答案，生成练习结果。

        契约：
            前置条件：
                - questions 非空
                - user_answers 长度等于 questions
                - user_answers 元素均为整数
            后置条件：
                - result.total == len(questions)

        参数：
            questions: 题目列表
            user_answers: 用户答案列表（整数）

        返回：
            Tuple[ExerciseResult, List[Answer]]: (练习结果, 答案列表)
        """
        # 契约式编程：前置条件检查
        assert questions is not None and len(questions) > 0, \
            "前置条件失败：questions列表不能为空"
        assert user_answers is not None, \
            "前置条件失败：user_answers不能为None"
        assert len(questions) == len(user_answers), \
            f"前置条件失败：题目数量({len(questions)})与答案数量({len(user_answers)})不匹配"

        # 逐题对比判分
        answers = []
        for i, (question, user_ans) in enumerate(zip(questions, user_answers)):
            try:
                # 确保user_answer是整数
                if isinstance(user_ans, str):
                    user_ans = int(user_ans.strip())
                elif isinstance(user_ans, float):
                    user_ans = int(user_ans)

                assert isinstance(user_ans, int), \
                    f"前置条件失败：第{i+1}题答案不是整数，类型: {type(user_ans)}"

                answer = Answer(question, user_ans)
                answers.append(answer)
            except (ValueError, TypeError) as e:
                # 防御性编程：创建错误答案记录
                print(f"警告：第{i+1}题答案处理失败: {e}，标记为错误")
                answer = Answer(question, -999999)  # 明显错误的答案
                answers.append(answer)

        # 生成练习结果
        result = ExerciseResult(answers)

        # 契约式编程：后置条件检查
        assert result.total == len(questions), \
            f"后置条件失败：结果总题数({result.total})不等于题目数({len(questions)})"

        return result, answers

    def grade_from_exercise(self, exercise: Exercise,
                            user_answers: List[int]) -> Tuple[ExerciseResult, List[Answer]]:
        """
        从Exercise对象判题（便捷方法）。

        参数：
            exercise: 练习题集合
            user_answers: 用户答案列表

        返回：
            Tuple[ExerciseResult, List[Answer]]
        """
        return self.grade(exercise.get_all(), user_answers)

    def save_result_to_csv(self, result: ExerciseResult,
                           output_dir: str = 'data') -> str:
        """
        将判题结果保存为CSV文件。

        契约：
            前置条件：result非空，output_dir存在
            后置条件：返回的文件路径指向存在的文件

        参数：
            result: 练习结果
            output_dir: 输出目录

        返回：
            str: 保存的文件路径
        """
        assert result is not None, "前置条件失败：result不能为None"

        # 确保输出目录存在
        if not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)

        # 生成文件名
        from datetime import datetime
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"result_{timestamp}.csv"
        filepath = os.path.join(output_dir, filename)

        # 写入CSV
        actual_path = self._csv_writer.write_result(filepath, result)

        # 后置条件检查
        assert os.path.exists(actual_path), \
            f"后置条件失败：文件未能成功创建: {actual_path}"

        return actual_path

    def get_feedback(self, answer: Answer, index: int) -> str:
        """
        获取单道题的反馈信息。

        参数：
            answer: 答题记录
            index: 题目序号

        返回：
            str: 反馈消息
        """
        if answer.is_correct:
            return f"第{index}题: 正确! {answer.question.operand1} {answer.question.operator} {answer.question.operand2} = {answer.user_answer}"
        else:
            return (f"第{index}题: 错误! {answer.question.operand1} {answer.question.operator} "
                    f"{answer.question.operand2} = {answer.correct_answer} (你的答案: {answer.user_answer})")
