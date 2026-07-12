# 实验6：GUI软件构造 - 加减法口算练习

## 一、实验概述

在实验5重构后的OOP架构基础上，开发完整的图形用户界面（GUI），应用观察者设计模式和事件驱动编程，使用Canvas API绘制数据可视化图表。

## 二、检查要点

### 1. 在OOP基础上开发GUI

所有GUI代码建立在OOP架构之上：
- **模型层**：Question, Exercise, Answer, PracticeResult
- **策略层**：OperationStrategy (ABC) + AdditionStrategy + SubtractionStrategy + OperationType (Enum)
- **服务层**：ExerciseService, GradingService, PracticeSession
- **观察者层**：Observer (ABC) + Subject + PracticeSession(被观察者)
- **前端视图**：GenerateView, PracticeView(观察者), ResultView(观察者)

### 2. 窗口GUI的设计原则

| 设计原则 | 实现方式 |
|---------|---------|
| **一致性** | 统一的配色方案（CSS变量）、统一的组件风格（按钮、卡片、表单） |
| **反馈** | 答题后即时显示正确/错误反馈，进度条实时更新，统计数字实时变化 |
| **容错** | 答案输入验证，网络请求异常处理，空答案提示 |
| **简洁** | 左侧导航+右侧内容区的清晰布局，每页只显示一个主要功能 |

### 3. 开发一个窗口GUI程序

- **左侧导航栏**：生成练习、交互练习、查看结果三个功能入口
- **右侧内容区**：动态切换显示不同功能面板
- **单页应用(SPA)**：通过JS控制视图切换，无需页面刷新

### 4. 观察者设计模式应用

#### Python端（后端）
- `src/observer/observer.py`：Observer抽象基类，定义`update(event_type, data)`接口
- `src/observer/subject.py`：Subject被观察者基类，提供`attach()`, `detach()`, `notify()`方法
- `src/service/practice_session.py`：PracticeSession继承Subject，答题后notify观察者

#### JavaScript端（前端）
- `static/js/observer.js`：手写Subject/Observer类（不使用浏览器原生事件替代）
- `static/js/practice-view.js`：PracticeView继承Observer，监听ANSWER_SUBMITTED更新题目
- `static/js/result-view.js`：ResultView继承Observer，监听所有事件更新统计和图表

#### 事件类型
```
PRACTICE_STARTED   → 练习开始
ANSWER_SUBMITTED   → 答案提交（每次提交触发）
ANSWER_CORRECT     → 答案正确
ANSWER_WRONG       → 答案错误
PRACTICE_COMPLETE  → 练习完成
```

#### 事件流转
```
用户提交答案
    │
    ▼
PracticeSession.submit_answer()  [Python Subject]
    │
    ├── notify(ANSWER_SUBMITTED, data)
    ├── notify(ANSWER_CORRECT / ANSWER_WRONG, data)
    └── notify(PRACTICE_COMPLETE, data)  [如果完成]
    │
    ▼
API响应 → PracticeView.update()  [JS Observer]
    │
    ├── 更新题目显示
    ├── 显示反馈
    └── 通知 ResultView.update()  [JS Observer]
            │
            ├── 更新实时统计
            └── 绘制Canvas图表
```

### 5. 事件驱动编程

| 事件类型 | 触发方式 | 处理逻辑 |
|---------|---------|---------|
| `click` | 按钮点击 | 生成题目、提交答案、切换视图 |
| `keydown` | 回车键 | 提交答案（免点按钮） |
| `change` | 选择运算类型 | 记录类型切换 |
| `CustomEvent` | `viewChanged` | 视图切换通知 |
| `DOMContentLoaded` | 页面加载 | 初始化应用 |

### 6. 案例类图结构

```
┌─────────────────────┐     ┌─────────────────────┐
│   Observer (ABC)     │     │     Subject          │
│ + update(evt, data)  │◄────│ + attach(obs)        │
└─────────┬───────────┘     │ + detach(obs)        │
          │ 继承              │ + notify(evt, data)  │
          │                  └─────────┬────────────┘
    ┌─────┴──────┐                     │ 继承
    │            │                     │
    ▼            ▼                     ▼
┌──────────┐ ┌──────────┐    ┌──────────────────┐
│Practice  │ │Result    │    │PracticeSession   │
│View      │ │View      │    │ (Subject)         │
│(JS Obs)  │ │(JS Obs)  │    │ + submit_answer() │
└──────────┘ └──────────┘    │ + start()         │
                            │ + get_result()     │
                            └────────┬───────────┘
                                     │ 管理
                                     ▼
                            ┌──────────────────┐
                            │ Exercise          │
                            │ Question[]        │
                            └──────────────────┘
```

### 7. GUI的测试

测试文件：`tests/test_practice_session.py`

测试内容：
- **Subject基类测试**：注册/注销观察者、重复注册、通知所有观察者
- **PracticeSession测试**：
  - 初始状态验证
  - 提交正确/错误答案
  - 观察者收到ANSWER_SUBMITTED事件
  - 观察者收到ANSWER_CORRECT/ANSWER_WRONG事件
  - 完成后收到PRACTICE_COMPLETE事件
  - 进度计算
  - 结果获取
  - 注销观察者后不再收到通知

### 8. Git代码管理

`.gitignore` 配置正确，忽略 `__pycache__`、虚拟环境、IDE文件等。

## 三、Canvas图表展示

### 饼图（正确率分布）
- 文件：`static/js/chart.js` -> `Chart.drawPieChart()`
- 绿色扇形表示正确比例，红色扇形表示错误比例
- 中心显示正确率百分比，环形效果
- 右上角图例

### 柱状图（每题用时）
- 文件：`static/js/chart.js` -> `Chart.drawBarChart()`
- 渐变色柱子（紫色渐变）
- Y轴显示用时（秒），X轴显示题号
- 网格线辅助阅读
- 柱子顶部显示具体数值

## 四、文件结构

```
exp6-gui/
├── app.py                          # Flask后端（REST API）
├── src/
│   ├── model/                      # 模型层
│   │   ├── question.py             # 题目类
│   │   ├── exercise.py             # 练习题集合
│   │   ├── answer.py              # 答案类（含用时记录）
│   │   └── practice_result.py     # 练习结果（含用时列表）
│   ├── strategy/                   # 策略层
│   │   ├── operation_strategy.py   # 策略接口
│   │   ├── addition_strategy.py    # 加法策略
│   │   ├── subtraction_strategy.py # 减法策略
│   │   └── operation_type.py       # 运算类型枚举
│   ├── service/                    # 服务层
│   │   ├── exercise_service.py     # 练习题服务
│   │   ├── grading_service.py      # 判题服务
│   │   └── practice_session.py     # 练习会话（被观察者）
│   └── observer/                   # 观察者模式
│       ├── observer.py             # 观察者ABC
│       └── subject.py              # 被观察者基类
├── templates/
│   └── index.html                  # 单页应用入口
├── static/
│   ├── css/style.css               # 现代化样式
│   └── js/
│       ├── observer.js             # JS端观察者模式
│       ├── chart.js                # Canvas图表绘制
│       ├── generate-view.js        # 生成练习视图
│       ├── practice-view.js        # 交互练习视图（观察者）
│       ├── result-view.js          # 结果视图（观察者）
│       └── app.js                  # 主控制器
├── tests/
│   └── test_practice_session.py    # GUI测试
├── README.md
├── run.bat
└── .gitignore
```

## 五、运行说明

```bash
# 1. 安装依赖
pip install flask

# 2. 运行测试
python -m unittest discover -s tests -v

# 3. 启动应用
python app.py

# 4. 访问
http://127.0.0.1:5006
```

## 六、技术要点

| 技术点 | 实现 |
|-------|------|
| 观察者模式 | Python ABC + JS手写Subject/Observer类 |
| 事件驱动 | click/keydown/change/CustomEvent/DOMContentLoaded |
| Canvas图表 | 手绘饼图和柱状图，渐变色、圆角、网格线 |
| 前后端分离 | Flask REST API + 原生JS前端 |
| SPA导航 | 左侧导航栏 + 右侧动态切换视图 |
| 实时反馈 | 进度条、统计数字、答题反馈即时更新 |
