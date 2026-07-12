# -*- coding: utf-8 -*-
"""
实验5：软件重构与交付 - 菜单控制器（状态机）

重构说明：保持状态机设计，代码结构基本不变，仅做小幅度提取方法。
"""

from enum import Enum


class MenuState(Enum):
    """菜单状态枚举"""
    MAIN = "main"
    GENERATE = "generate"
    PRACTICE = "practice"
    RESULT = "result"


class MenuController:
    """菜单控制器 - 实现页面状态机

    状态转换图：
        MAIN ──► GENERATE ──► PRACTICE ──► RESULT
         │          │            │           │
         └──────────┴────────────┴───────────┘
                    任意状态可返回MAIN
    """

    TRANSITION_TABLE = {
        MenuState.MAIN: {MenuState.GENERATE, MenuState.PRACTICE, MenuState.RESULT},
        MenuState.GENERATE: {MenuState.PRACTICE, MenuState.MAIN},
        MenuState.PRACTICE: {MenuState.RESULT, MenuState.MAIN},
        MenuState.RESULT: {MenuState.GENERATE, MenuState.MAIN},
    }

    STATE_TITLE = {
        MenuState.MAIN: '加减法口算练习 - 主页',
        MenuState.GENERATE: '生成练习题',
        MenuState.PRACTICE: '交互练习',
        MenuState.RESULT: '练习成绩',
    }

    def __init__(self, initial_state: MenuState = MenuState.MAIN):
        assert isinstance(initial_state, MenuState)
        self._current_state = initial_state
        self._previous_state = None

    @property
    def current_state(self) -> MenuState:
        return self._current_state

    def can_transition_to(self, target: MenuState) -> bool:
        return target in self.TRANSITION_TABLE.get(self._current_state, set())

    def transition(self, target: MenuState) -> bool:
        if not self.can_transition_to(target):
            raise ValueError(
                f"不允许的状态转换: {self._current_state.value} → {target.value}"
            )
        self._previous_state = self._current_state
        self._current_state = target
        return True

    def get_title(self) -> str:
        return self.STATE_TITLE.get(self._current_state, '未知页面')

    def get_transition_info(self) -> dict:
        allowed = self.TRANSITION_TABLE.get(self._current_state, set())
        return {
            'current_state': self._current_state.value,
            'current_title': self.get_title(),
            'allowed_transitions': [s.value for s in allowed],
            'navigation': [
                {'target': s.value, 'name': self.STATE_TITLE.get(s, s.value)}
                for s in allowed
            ],
            'previous_state': self._previous_state.value if self._previous_state else None,
        }

    def __str__(self) -> str:
        return f"MenuController(state={self._current_state.value})"
