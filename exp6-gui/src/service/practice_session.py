# -*- coding: utf-8 -*-
"""
实验6：GUI软件构造 - 练习会话（被观察者）

PracticeSession 继承 Subject，是观察者模式中的"被观察者"。
每次答题后调用 notify() 通知所有注册的观察者（如结果视图、图表视图）。

事件类型：
    - PRACTICE_STARTED:   练习开始
    - ANSWER_SUBMITTED:   答案提交（每次提交都触发）
    - ANSWER_CORRECT:     答案正确
    - ANSWER_WRONG:       答案错误
    - PRACTICE_COMPLETE:  练习完成
"""

import time
from typing import List, Optional
from ..model.question import Question
from ..model.answer import Answer
from ..model.exercise import Exercise
from ..model.practice_result import PracticeResult
from ..observer.subject import Subject, EventType


class PracticeSession(Subject):
    """练习会话（被观察者）

    继承Subject，在答题、完成练习等关键时刻通知观察者。
    观察者可以注册监听特定事件来更新UI或统计数据。

    示例：
        session = PracticeSession(exercise)
        session.attach(result_view)      # 结果视图观察者
        session.attach(chart_view)       # 图表视图观察者
        session.submit_answer(42)        # 提交后自动通知所有观察者
    """

    def __init__(self, exercise: Exercise):
        super().__init__()
        assert exercise is not None and exercise.count > 0

        self._questions = exercise.get_all()
        self._total = len(self._questions)
        self._answers: List[Optional[Answer]] = [None] * self._total
        self._current_index = 0
        self._correct_count = 0
        self._wrong_count = 0
        self._finished = False
        self._question_start_time = time.time()

    def start(self):
        """开始练习，通知观察者"""
        self._question_start_time = time.time()
        self.notify(EventType.PRACTICE_STARTED, self.to_dict())

    def get_current_question(self) -> Optional[Question]:
        if self.is_finished:
            return None
        if self._current_index < self._total:
            return self._questions[self._current_index]
        return None

    def submit_answer(self, user_answer: int) -> Answer:
        """提交答案

        提交后触发事件通知：
            1. ANSWER_SUBMITTED（总是触发）
            2. ANSWER_CORRECT 或 ANSWER_WRONG（根据结果）
            3. PRACTICE_COMPLETE（如果全部答完）
        """
        assert not self.is_finished, "练习已完成"
        assert self._current_index < self._total

        # 计算答题用时
        time_used = round(time.time() - self._question_start_time, 2)

        question = self._questions[self._current_index]
        answer = Answer(question, user_answer, time_used)
        self._answers[self._current_index] = answer

        # 更新计数
        if answer.is_correct:
            self._correct_count += 1
        else:
            self._wrong_count += 1

        # 推进题号
        self._current_index += 1
        if self._current_index >= self._total:
            self._finished = True

        # ====== 观察者模式：通知所有观察者 ======

        # 1. 通知答案提交
        event_data = {
            'answer': answer.to_dict(),
            'is_correct': answer.is_correct,
            'correct_answer': answer.correct_answer,
            'user_answer': answer.user_answer,
            'time_used': time_used,
            'current_index': self._current_index,
            'session_state': self.to_dict(),
        }
        self.notify(EventType.ANSWER_SUBMITTED, event_data)

        # 2. 通知正确或错误
        if answer.is_correct:
            self.notify(EventType.ANSWER_CORRECT, event_data)
        else:
            self.notify(EventType.ANSWER_WRONG, event_data)

        # 3. 通知练习完成
        if self._finished:
            result = self.get_result()
            self.notify(EventType.PRACTICE_COMPLETE, {
                'result': result.to_dict(),
                'session_state': self.to_dict()
            })

        # 重置计时
        self._question_start_time = time.time()

        return answer

    def get_result(self) -> PracticeResult:
        valid_answers = [a for a in self._answers if a is not None]
        return PracticeResult(valid_answers)

    @property
    def total(self) -> int:
        return self._total

    @property
    def current_index(self) -> int:
        return self._current_index

    @property
    def correct_count(self) -> int:
        return self._correct_count

    @property
    def wrong_count(self) -> int:
        return self._wrong_count

    @property
    def is_finished(self) -> bool:
        return self._finished

    @property
    def progress(self) -> float:
        if self._total == 0:
            return 100.0
        return round((self._current_index / self._total) * 100, 1)

    def to_dict(self) -> dict:
        current_q = self.get_current_question()
        return {
            'total': self._total,
            'current_index': self._current_index,
            'progress': self.progress,
            'correct_count': self._correct_count,
            'wrong_count': self._wrong_count,
            'is_finished': self.is_finished,
            'current_question': current_q.to_dict() if current_q else None,
        }
