# 实验4：用户交互的软件构造

## 实验概述

在实验3的数据处理基础上，实现完整的用户交互系统：
- 所有功能整合到一个程序（app.py为唯一入口）
- Web导航菜单实现功能切换
- 交互练习：逐题作答、即时批改、进度追踪

## 检查要点

### 1. 用户界面原型

**页面布局描述：**

```
┌──────────────────────────────────────────────────┐
│  导航栏: [主页] [生成练习] [交互练习] [查看成绩]    │
├──────────────────────────────────────────────────┤
│                                                  │
│  主页：功能卡片导航                               │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐              │
│  │生成练习题│ │交互练习  │ │查看成绩  │              │
│  └─────────┘ └─────────┘ └─────────┘              │
│                                                  │
│  生成练习页：类型选择 + 数量选择 + 题目展示          │
│  交互练习页：进度条 + 当前题目 + 输入框 + 反馈动画    │
│  成绩页：   会话ID输入 + 评分统计 + 错题回顾         │
│                                                  │
└──────────────────────────────────────────────────┘
```

**交互设计原则实现：**
- **简洁**：每个页面功能单一明确，题目展示清晰
- **反馈**：提交答案后即时显示对错动画（pulse正确动画/shake错误动画）
- **容错**：
  - 空答案提交提示
  - 完成后禁止继续提交
  - 无效会话ID友好提示
  - 支持回车键快速提交
- **进度可视**：进度条实时显示完成比例

### 2. 用户菜单导航

Web导航栏支持4个页面间的切换：

| 页面 | 路由 | 功能 |
|------|------|------|
| 主页 | `/` | 功能入口，卡片式导航菜单 |
| 生成练习 | `/generate` | 选择类型/数量，生成题目，下载CSV |
| 交互练习 | `/practice` | 逐题作答，即时批改 |
| 查看成绩 | `/result` | 查询练习结果，错题回顾 |

导航栏通过 `nav-link.active` 样式高亮当前页面。

### 3. 程序只有一个入口 (app.py)

`app.py` 是程序的唯一入口文件，所有功能都通过此文件启动：

```python
if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5004)
```

所有路由、API、服务初始化都在 app.py 中完成，体现了"单一入口"原则。

### 4. 交互设计原则

| 原则 | 实现方式 |
|------|----------|
| **简洁** | 单题展示、大号输入框、清晰的操作按钮 |
| **反馈** | 即时对错显示（绿色/红色背景 + 动画） |
| **容错** | 空答案阻止、完成后禁用输入、无效ID提示 |
| **高效** | 自动聚焦输入框、回车键提交、键盘友好 |
| **进度** | 进度条 + 文字（已答/总数）+ 实时得分 |

### 5. 静态程序分析

从五种故障角度分析系统：

#### 数据故障
- **数据输入错误**：`DataValidator` 正则验证操作数范围、运算符、答案格式
- **数据格式异常**：CSV读取跳过空行、注释行、表头，处理列数不足
- **数据类型错误**：`assert isinstance()` 确保类型正确
- **数据范围溢出**：操作数 [0,100]，题目数量 [1,200]

#### 控制故障
- **页面状态错误**：`MenuController` 状态机强制合法的状态转换
- **练习流程错误**：`PracticeSession` 跟踪完成状态，完成后禁止提交
- **并发访问**：每个会话独立存储（`_sessions` dict），互不干扰
- **空指针访问**：所有方法检查 None 值

#### 输入/输出故障
- **文件不存在**：`CsvReader` 检查 `os.path.exists`
- **文件权限不足**：捕获 `PermissionError`
- **文件格式错误**：检查 `.csv` 扩展名，验证列数
- **网络请求异常**：JavaScript `try-catch` 处理 fetch 异常

#### 接口故障
- **API参数缺失**：检查必填参数 `session_id`、`answer`
- **参数类型错误**：`DataValidator` 统一类型转换
- **数量不匹配**：判题前检查题目数与答案数
- **无效会话**：`assert session_id in self._sessions`

#### 存储管理故障
- **内存泄漏**：`remove_session()` 清除完成/废弃的会话
- **文件路径安全**：`secure_filename` + 正则验证文件名
- **临时文件管理**：下载用临时文件，使用后清理

### 6. 类结构UML图

```
┌──────────────────────────┐
│       MenuController     │ (状态机控制)
├──────────────────────────┤
│ -_current_state: State   │
│ -_previous_state: State  │
│ +TRANSITION_TABLE: dict  │ (表驱动)
│ +can_transition_to()     │
│ +transition()            │
│ +go_to_main/generate/... │
└──────────────────────────┘
            │
            │ 使用
            ▼
┌──────────────────────────┐
│      MenuState (Enum)    │
├──────────────────────────┤
│ MAIN, GENERATE,          │
│ PRACTICE, RESULT         │
└──────────────────────────┘

┌──────────────────────────┐
│InteractivePracticeService│ (交互练习)
├──────────────────────────┤
│ -_sessions: Dict[str,    │
│   PracticeSession]       │
│ +create_session()        │
│ +submit_answer()         │
│ +get_result()            │
│ +get_session_state()     │
└──────────────────────────┘
            │
            │ 创建/管理
            ▼
┌──────────────────────────┐
│    PracticeSession       │ (会话状态)
├──────────────────────────┤
│ -questions: List[Q]      │
│ -answers: List[Answer]   │
│ -current_index: int      │
│ -correct_count: int      │
│ -wrong_count: int        │
│ +get_current_question()  │
│ +submit_answer()         │
│ +progress: float         │
│ +is_finished: bool       │
└──────────────────────────┘

         复用实验3架构：

┌──────────┐  ┌──────────┐  ┌─────────────────┐
│ Question │  │ Exercise │  │OperationStrategy │
├──────────┤  ├──────────┤  │(Abstract)        │
│operand1  │  │-questions│  ├─────────────────┤
│operand2  │  │+__iter__ │  │+generate()       │
│operator  │  │+count    │  └─────────────────┘
│answer    │  └──────────┘          △
└──────────┘                 ┌──────┴──────┐
                             ▼             ▼
                      ┌──────────┐  ┌────────────┐
                      │Addition  │  │Subtraction │
                      │Strategy  │  │Strategy    │
                      └──────────┘  └────────────┘

┌──────────┐  ┌───────────────────┐
│ Answer   │  │ ExerciseResult    │
├──────────┤  ├───────────────────┤
│question  │  │+answers: List[A]  │
│user_ans  │  │+score: float      │
│correct   │  │+get_grade()       │
└──────────┘  └───────────────────┘
```

### 7. 菜单状态转换图

```
              ┌──────────────────────────────────────┐
              │                                      │
              ▼                                      │
         ┌─────────┐                                 │
    ┌───►│  MAIN   │◄─────────────────────────┐      │
    │    └────┬────┘                          │      │
    │         │                               │      │
    │    ┌────┼────┬────┐                      │      │
    │    ▼    ▼    ▼    │                      │      │
    │ ┌──┐ ┌──┐ ┌──┐   │                      │      │
    │ │GE│ │PR│ │RE│   │                      │      │
    │ └──┘ └──┘ └──┘   │                      │      │
    │   │     │    │    │                      │      │
    │   │     │    └────┼──────────────────────┘      │
    │   │     │         │                             │
    │   │     └─────────┼─────────────────────────────┘
    │   │               │
    │   └───────────────┼──────────────────────────────┐
    │                   │                              │
    │    ┌──────────────┘                              │
    │    ▼                                             │
    │ ┌──────────────────┐                             │
    │ │ GENERATE→PRACTICE│─────────────────────────────┘
    │ │ PRACTICE→RESULT  │
    │ │ RESULT→GENERATE  │
    │ └──────────────────┘
    │
    └─ 任意状态可返回 MAIN

图例: MAIN=主页 GE=生成练习 PR=交互练习 RE=查看成绩
实心箭头: 前进方向   虚线箭头: 返回方向
```

**状态转换规则表：**

| 当前状态 | 允许转换到 |
|----------|-----------|
| MAIN | GENERATE, PRACTICE, RESULT |
| GENERATE | PRACTICE, MAIN |
| PRACTICE | RESULT, MAIN |
| RESULT | GENERATE, MAIN |

**典型用户流程：**
1. MAIN → GENERATE → PRACTICE → RESULT → MAIN
2. MAIN → PRACTICE → RESULT → GENERATE → PRACTICE → RESULT

### 8. 测试数据和单元测试

测试文件在 `tests/` 目录下：

- `test_menu_controller.py`：
  - 测试所有合法状态转换（7个测试）
  - 测试非法状态转换（2个测试）
  - 测试 previous_state 保存
  - 测试 get_template/get_title/get_transition_info

- `test_interactive_practice.py`：
  - 测试创建会话、获取状态
  - 测试正确答案/错误答案提交
  - 测试完成所有题目
  - 测试完成后再提交（断言错误）
  - 测试获取结果（满分、部分正确）
  - 测试边界情况（单题、大量题目、零答案、负数）

运行测试：
```bash
cd exp4-ui
python -m pytest tests/ -v
# 或
python -m unittest discover tests/
```

### 9. Git代码管理

- `.gitignore` 排除 `__pycache__/`、`*.pyc`、生成的结果文件等
- UTF-8 编码，中文注释

## 项目结构

```
exp4-ui/
├── app.py                            # 唯一程序入口（端口5004）
├── src/
│   ├── model/                        # 数据模型
│   │   ├── question.py               # 题目类
│   │   ├── exercise.py               # 练习题集合（迭代器）
│   │   ├── answer.py                 # 答案类
│   │   └── exercise_result.py        # 练习结果类
│   ├── strategy/                     # 策略模式
│   │   ├── operation_strategy.py     # 抽象策略基类
│   │   ├── addition_strategy.py      # 加法策略
│   │   └── subtraction_strategy.py   # 减法策略
│   ├── generator/                    # 生成器
│   │   └── exercise_generator.py     # 练习题生成器
│   ├── data/                         # 数据处理
│   │   ├── csv_reader.py             # CSV读取
│   │   ├── csv_writer.py             # CSV写入
│   │   └── data_validator.py         # 数据验证
│   ├── service/                      # 业务逻辑
│   │   ├── exercise_service.py       # 练习题服务
│   │   ├── grading_service.py        # 判题服务
│   │   └── interactive_practice_service.py  # 交互练习
│   └── controller/                   # 控制器
│       └── menu_controller.py        # 菜单状态机
├── templates/                        # 前端模板
│   ├── base.html                     # 基础模板（导航）
│   ├── index.html                    # 主页
│   ├── generate.html                 # 生成练习页
│   ├── practice.html                 # 交互练习页
│   └── result.html                   # 成绩页
├── static/
│   ├── css/style.css                 # 统一样式表
│   └── js/
│       ├── generate.js               # 生成练习脚本
│       ├── practice.js               # 交互练习脚本
│       └── result.js                 # 成绩查询脚本
├── tests/                            # 单元测试
│   ├── test_menu_controller.py
│   └── test_interactive_practice.py
├── run.bat                           # 启动脚本
├── .gitignore
└── README.md
```

## 运行方式

### 方式一：使用 run.bat
双击 `run.bat`，自动启动服务器并打开浏览器。

### 方式二：命令行
```bash
cd exp4-ui
python app.py
```

浏览器访问：http://127.0.0.1:5004

## 交互练习使用流程

1. 访问主页 → 点击"交互练习"卡片
2. 选择练习类型和数量 → 点击"开始练习"
3. 页面显示当前题目，输入答案 → 回车或点击"确认提交"
4. 即时显示对错反馈（绿色/红色动画）
5. 自动跳到下一题
6. 完成所有题目后显示成绩统计和错题回顾
7. 可点击"重新练习"或返回其他页面

## 软件构造概念应用

| 概念 | 应用位置 | 说明 |
|------|----------|------|
| 状态机模式 | menu_controller.py | MenuState枚举 + 转换规则表 |
| 策略模式 | strategy/ | 加法/减法算法封装 |
| 迭代器模式 | exercise.py | Exercise实现迭代器协议 |
| 表驱动编程 | exercise_service.py, menu_controller.py | dict映射 |
| 契约式编程 | question.py, interactive_practice_service.py | assert断言 |
| 防御性编程 | data_validator.py, app.py | 输入验证、异常处理 |
| 依赖注入 | app.py | 构造函数注入服务实例 |
| 单一入口原则 | app.py | 唯一程序入口 |
| 前后端分离 | Flask API + AJAX | RESTful接口设计 |
