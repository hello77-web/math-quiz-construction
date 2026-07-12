# -*- coding: utf-8 -*-
"""
实验4：用户交互的软件构造 - 交互练习服务

管理在线交互练习的会话状态，逐题展示、即时批改、统计得分。

设计模式：
    状态管理：会话级状态追踪（当前题号、已答题数、正错统计）
    观察者模式变体：每道题提交后立即反馈结果
"""

from typing import Dict, List, Optional, Tuple
from ..model.question import Question
from ..model.answer import Answer
from ..model.exercise import Exercise
from ..model.exercise_result import ExerciseResult


class PracticeSession:
    """
    练习会话状态类

    追踪一次交互练习的完整状态。

    属性：
        questions (List[Question]): 所有题目
        current_index (int): 当前题目索引
        answers (List[Answer]): 已收集的答案
        total (int): 总题数
        correct_count (int): 当前正确数
        wrong_count (int): 当前错误数
        is_finished (bool): 是否已完成所有题目
    """

    def __init__(self, exercise: Exercise):
        """
        初始化练习会话。

        前置条件：exercise非空
        """
        assert exercise is not None and exercise.count > 0, \
            "前置条件失败：exercise不能为空"

        self.questions = exercise.get_all()
        self.total = len(self.questions)
        self.answers: List[Optional[Answer]] = [None] * self.total
        self.current_index = 0
        self.correct_count = 0
        self.wrong_count = 0
        self._finished = False

    def get_current_question(self) -> Optional[Question]:
        """获取当前题目"""
        if self.is_finished:
            return None
        if self.current_index < self.total:
            return self.questions[self.current_index]
        return None

    def submit_answer(self, user_answer: int) -> Answer:
        """
        提交当前题目的答案。

        前置条件：未完成所有题目

        参数：
            user_answer: 用户答案

        返回：
            Answer: 答题记录（含对错判断）

        后置条件：current_index加1或完成所有题目
        """
        assert not self.is_finished, "前置条件失败：练习已完成"
        assert self.current_index < self.total, "前置条件失败：当前索引超出范围"

        question = self.questions[self.current_index]
        answer = Answer(question, user_answer)
        self.answers[self.current_index] = answer

        if answer.is_correct:
            self.correct_count += 1
        else:
            self.wrong_count += 1

        self.current_index += 1

        # 判断是否完成
        if self.current_index >= self.total:
            self._finished = True

        return answer

    def get_result(self) -> ExerciseResult:
        """
        获取练习结果。

        返回：
            ExerciseResult: 包含所有答题记录的结果对象
        """
        valid_answers = [a for a in self.answers if a is not None]
        return ExerciseResult(valid_answers)

    @property
    def is_finished(self) -> bool:
        return self._finished

    @property
    def progress(self) -> float:
        """获取完成进度（0-100）"""
        if self.total == 0:
            return 100.0
        return round((self.current_index / self.total) * 100, 1)

    @property
    def progress_text(self) -> str:
        """获取进度文本"""
        return f"{self.current_index}/{self.total}"

    def to_dict(self) -> dict:
        """转换为字典（用于API响应）"""
        current_q = self.get_current_question()
        return {
            'total': self.total,
            'current_index': self.current_index,
            'progress': self.progress,
            'progress_text': self.progress_text,
            'correct_count': self.correct_count,
            'wrong_count': self.wrong_count,
            'is_finished': self.is_finished,
            'current_question': current_q.to_dict() if current_q else None,
            'answers_count': sum(1 for a in self.answers if a is not None),
        }


class InteractivePracticeService:
    """
    交互练习服务

    管理多个练习会话，支持创建、提交、查询状态。

    交互设计原则：
        - 简洁：API语义清晰，单题提交
        - 反馈：每次提交立即返回对错
        - 容错：重复提交同一题使用最新答案
    """

    def __init__(self):
        # 会话存储（内存中，key为session_id）
        self._sessions: Dict[str, PracticeSession] = {}

    def create_session(self, exercise: Exercise) -> str:
        """
        创建新的练习会话。

        参数：
            exercise: 练习题集合

        返回：
            str: 会话ID
        """
        import uuid
        session_id = str(uuid.uuid4())[:8]
        session = PracticeSession(exercise)
        self._sessions[session_id] = session
        return session_id

    def get_session(self, session_id: str) -> Optional[PracticeSession]:
        """获取会话"""
        return self._sessions.get(session_id)

    def submit_answer(self, session_id: str, user_answer: int) -> Tuple[Answer, PracticeSession]:
        """
        提交答案并获取反馈。

        契约：
            前置条件：session_id有效，练习未完成
            后置条件：返回的Answer与session状态一致

        参数：
            session_id: 会话ID
            user_answer: 用户答案

        返回：
            Tuple[Answer, PracticeSession]: (答题记录, 更新后的会话)
        """
        assert session_id in self._sessions, \
            f"前置条件失败：无效的会话ID '{session_id}'"

        session = self._sessions[session_id]
        assert not session.is_finished, "前置条件失败：该练习已完成"

        answer = session.submit_answer(user_answer)
        return answer, session

    def get_result(self, session_id: str) -> ExerciseResult:
        """获取会话的练习结果"""
        assert session_id in self._sessions
        return self._sessions[session_id].get_result()

    def is_session_finished(self, session_id: str) -> bool:
        """检查会话是否完成"""
        session = self._sessions.get(session_id)
        return session is not None and session.is_finished

    def remove_session(self, session_id: str):
        """移除会话"""
        if session_id in self._sessions:
            del self._sessions[session_id]

    def get_session_state(self, session_id: str) -> Optional[dict]:
        """获取会话状态的字典表示"""
        session = self._sessions.get(session_id)
        if session is None:
            return None
        return session.to_dict()
