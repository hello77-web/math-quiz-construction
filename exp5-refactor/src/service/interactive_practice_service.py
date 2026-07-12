# -*- coding: utf-8 -*-
"""
实验5：软件重构与交付 - 交互练习服务

重构说明：
    1. 提取方法：将大方法拆分为小方法
    2. 使用配置：默认值从AppConfig读取
"""

import uuid
from typing import Dict, List, Optional, Tuple
from ..model.question import Question
from ..model.answer import Answer
from ..model.exercise import Exercise
from ..model.exercise_result import ExerciseResult
from ..config.app_config import AppConfig


class PracticeSession:
    """练习会话状态类，追踪一次交互练习的完整状态"""

    def __init__(self, exercise: Exercise):
        assert exercise is not None and exercise.count > 0, \
            "前置条件失败：exercise不能为空"
        self._questions = exercise.get_all()
        self._total = len(self._questions)
        self._answers: List[Optional[Answer]] = [None] * self._total
        self._current_index = 0
        self._correct_count = 0
        self._wrong_count = 0
        self._finished = False

    def get_current_question(self) -> Optional[Question]:
        if self.is_finished:
            return None
        if self._current_index < self._total:
            return self._questions[self._current_index]
        return None

    def submit_answer(self, user_answer: int) -> Answer:
        """提交当前题目的答案"""
        assert not self.is_finished, "前置条件失败：练习已完成"
        assert self._current_index < self._total, "前置条件失败：索引越界"

        question = self._questions[self._current_index]
        answer = Answer(question, user_answer)
        self._answers[self._current_index] = answer
        self._update_score(answer)
        self._advance()

        return answer

    def _update_score(self, answer: Answer):
        """重构：提取方法——更新正错计数"""
        if answer.is_correct:
            self._correct_count += 1
        else:
            self._wrong_count += 1

    def _advance(self):
        """重构：提取方法——推进题号或标记完成"""
        self._current_index += 1
        if self._current_index >= self._total:
            self._finished = True

    def get_result(self) -> ExerciseResult:
        valid_answers = [a for a in self._answers if a is not None]
        return ExerciseResult(valid_answers)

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

    @property
    def progress_text(self) -> str:
        return f"{self._current_index}/{self._total}"

    def to_dict(self) -> dict:
        current_q = self.get_current_question()
        return {
            'total': self._total,
            'current_index': self._current_index,
            'progress': self.progress,
            'progress_text': self.progress_text,
            'correct_count': self._correct_count,
            'wrong_count': self._wrong_count,
            'is_finished': self.is_finished,
            'current_question': current_q.to_dict() if current_q else None,
        }


class InteractivePracticeService:
    """交互练习服务，管理多个练习会话"""

    def __init__(self):
        self._sessions: Dict[str, PracticeSession] = {}

    def create_session(self, exercise: Exercise) -> str:
        session_id = str(uuid.uuid4())[:8]
        self._sessions[session_id] = PracticeSession(exercise)
        return session_id

    def get_session(self, session_id: str) -> Optional[PracticeSession]:
        return self._sessions.get(session_id)

    def submit_answer(self, session_id: str, user_answer: int) -> Tuple[Answer, PracticeSession]:
        assert session_id in self._sessions, f"前置条件失败：无效的会话ID '{session_id}'"
        session = self._sessions[session_id]
        assert not session.is_finished, "前置条件失败：该练习已完成"
        answer = session.submit_answer(user_answer)
        return answer, session

    def get_result(self, session_id: str) -> ExerciseResult:
        assert session_id in self._sessions
        return self._sessions[session_id].get_result()

    def is_session_finished(self, session_id: str) -> bool:
        session = self._sessions.get(session_id)
        return session is not None and session.is_finished

    def get_session_state(self, session_id: str) -> Optional[dict]:
        session = self._sessions.get(session_id)
        if session is None:
            return None
        return session.to_dict()

    def remove_session(self, session_id: str):
        self._sessions.pop(session_id, None)
