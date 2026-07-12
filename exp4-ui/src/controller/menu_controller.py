# -*- coding: utf-8 -*-
"""
实验4：用户交互的软件构造 - 菜单控制器（状态机）

使用有限状态机（FSM）管理Web应用页面状态转换。

状态机模型：
    MAIN ────────► GENERATE ────────► PRACTICE ────────► RESULT
     │                  │                  │                │
     └──────────────────┴──────────────────┴────────────────┘
                        任意状态可返回MAIN

状态说明：
    MAIN：主页/导航页面，显示功能菜单
    GENERATE：生成练习页面，选择类型和数量
    PRACTICE：交互练习页面，逐题作答
    RESULT：成绩页面，显示评分结果
"""

from enum import Enum


class MenuState(Enum):
    """菜单状态枚举"""
    MAIN = "main"           # 主页
    GENERATE = "generate"   # 生成练习
    PRACTICE = "practice"   # 交互练习
    RESULT = "result"       # 查看成绩


class MenuController:
    """
    菜单控制器 - 实现页面状态机

    设计模式：
        状态机模式（State Machine Pattern）：
            - 明确的状态定义（MenuState枚举）
            - 受控的状态转换（transition方法）
            - 转换规则表（TRANSITION_TABLE）

    状态转换图：
                        MAIN
                       /  |  \
                      ▼   ▼   ▼
                  GENERATE  PRACTICE  RESULT
                      │      │       │
                      ▼      ▼       │
                  PRACTICE  RESULT ◄─┘
                      │
                      ▼
                   RESULT

    转换规则：
        - MAIN → GENERATE    (用户选择"生成练习")
        - MAIN → PRACTICE    (用户选择"交互练习"，需先生成)
        - MAIN → RESULT      (用户选择"查看成绩")
        - GENERATE → PRACTICE(生成完成后开始练习)
        - GENERATE → MAIN    (返回主页)
        - PRACTICE → RESULT  (提交答案查看结果)
        - PRACTICE → MAIN    (返回主页)
        - RESULT → MAIN      (返回主页)
        - RESULT → GENERATE  (重新生成练习)
    """

    # 状态转换规则表（表驱动编程）
    # key: 当前状态, value: 允许转换到的目标状态集合
    TRANSITION_TABLE = {
        MenuState.MAIN: {MenuState.GENERATE, MenuState.PRACTICE, MenuState.RESULT},
        MenuState.GENERATE: {MenuState.PRACTICE, MenuState.MAIN},
        MenuState.PRACTICE: {MenuState.RESULT, MenuState.MAIN},
        MenuState.RESULT: {MenuState.GENERATE, MenuState.MAIN},
    }

    # 状态对应的模板名称
    STATE_TEMPLATE = {
        MenuState.MAIN: 'base.html',
        MenuState.GENERATE: 'generate.html',
        MenuState.PRACTICE: 'practice.html',
        MenuState.RESULT: 'result.html',
    }

    # 状态对应的页面标题
    STATE_TITLE = {
        MenuState.MAIN: '加减法口算练习 - 主页',
        MenuState.GENERATE: '生成练习题',
        MenuState.PRACTICE: '交互练习',
        MenuState.RESULT: '练习成绩',
    }

    def __init__(self, initial_state: MenuState = MenuState.MAIN):
        """
        初始化菜单控制器。

        前置条件：initial_state必须是有效的MenuState
        """
        assert isinstance(initial_state, MenuState), \
            "前置条件失败：initial_state必须是MenuState类型"
        self._current_state = initial_state
        self._previous_state = None

    @property
    def current_state(self) -> MenuState:
        return self._current_state

    @property
    def previous_state(self) -> MenuState:
        return self._previous_state

    def can_transition_to(self, target: MenuState) -> bool:
        """
        检查是否可以转换到目标状态。

        参数：
            target: 目标状态

        返回：
            bool: 是否允许转换
        """
        allowed = self.TRANSITION_TABLE.get(self._current_state, set())
        return target in allowed

    def transition(self, target: MenuState) -> bool:
        """
        执行状态转换。

        契约：
            前置条件：target必须是合法的转换目标
            后置条件：状态已更新

        参数：
            target: 目标状态

        返回：
            bool: 转换是否成功

        异常：
            ValueError: 不允许的转换
        """
        if not self.can_transition_to(target):
            raise ValueError(
                f"不允许的状态转换: {self._current_state.value} → {target.value}。"
                f"允许的目标: {[s.value for s in self.TRANSITION_TABLE.get(self._current_state, set())]}"
            )

        self._previous_state = self._current_state
        self._current_state = target

        # 后置条件检查
        assert self._current_state == target, "后置条件失败：状态未正确更新"

        return True

    def go_to_main(self) -> bool:
        """返回主页"""
        return self.transition(MenuState.MAIN)

    def go_to_generate(self) -> bool:
        """进入生成练习页面"""
        return self.transition(MenuState.GENERATE)

    def go_to_practice(self) -> bool:
        """进入交互练习页面"""
        return self.transition(MenuState.PRACTICE)

    def go_to_result(self) -> bool:
        """进入成绩页面"""
        return self.transition(MenuState.RESULT)

    def get_template(self) -> str:
        """获取当前状态对应的模板文件名"""
        return self.STATE_TEMPLATE.get(self._current_state, 'base.html')

    def get_title(self) -> str:
        """获取当前页面的标题"""
        return self.STATE_TITLE.get(self._current_state, '未知页面')

    def get_transition_info(self) -> dict:
        """
        获取当前状态的转换信息（用于前端导航渲染）。

        返回：
            dict: 包含当前状态、允许转换目标的信息
        """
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
