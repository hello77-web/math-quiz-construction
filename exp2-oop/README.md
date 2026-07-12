# 实验2：面向对象的软件构造 — 加减法口算练习

## 项目说明

本项目是"软件构造"课程的实验2，将实验1的过程式代码重构为**面向对象**的实现方式，全面应用面向对象设计原则和设计模式。

核心特点：
- 全面应用**SOLID五大设计原则**
- 使用**策略模式**封装运算算法
- 使用**迭代器模式**遍历题目集合
- Python **ABC抽象基类**定义接口
- **依赖注入**实现依赖反转

## 功能描述

1. 生成100以内的加减法口算题（可自定义数量）
2. 加法算式的和不超过100，减法算式的差不小于0
3. 无重复算式
4. 每行显示5个算式
5. Web页面展示，可切换显示/隐藏答案
6. 显示设计模式信息和统计

## 文件结构

```
exp2-oop/
├── app.py                              # Flask Web应用入口（依赖注入）
├── src/
│   ├── __init__.py
│   ├── model/
│   │   ├── __init__.py
│   │   ├── question.py                 # 题目类（封装数据与行为）
│   │   └── exercise.py                 # 练习题集合类（迭代器模式）
│   ├── strategy/
│   │   ├── __init__.py
│   │   ├── operation_strategy.py       # 运算策略ABC抽象基类
│   │   ├── addition_strategy.py        # 加法策略实现
│   │   └── subtraction_strategy.py     # 减法策略实现
│   ├── generator/
│   │   ├── __init__.py
│   │   └── exercise_generator.py       # 练习题生成器（依赖注入）
│   └── view/
│       ├── __init__.py
│       └── exercise_printer.py         # 打印视图类
├── templates/
│   └── index.html                      # Web页面
├── static/
│   ├── css/style.css                   # 样式表（科技蓝渐变）
│   └── js/main.js                      # 前端交互脚本
├── tests/
│   └── test_exercise.py                # 全面单元测试
├── run.bat                             # Windows运行脚本
└── .gitignore                          # Git忽略规则
```

## UML类图（文字描述）

```
┌─────────────────────────────────┐
│     <<abstract/ABC>>            │
│   OperationStrategy             │
│  ─────────────────────────────  │
│ + generate() → Question        │  ◄── 抽象策略接口
│ + get_operator() → str         │
│ + get_name() → str             │
└─────────────────────────────────┘
            △
            │ 继承
    ┌───────┴───────┐
    │               │
┌───┴──────────┐ ┌──┴──────────────┐
│ Addition     │ │ Subtraction     │
│ Strategy     │ │ Strategy        │
│ ──────────── │ │ ─────────────── │
│ + generate() │ │ + generate()   │
└──────────────┘ └─────────────────┘

┌──────────────────────┐
│    Question           │
│ ────────────────────  │
│ + operand1: int      │
│ + operand2: int      │
│ + operator: str      │
│ - _answer: int       │
│ ────────────────────  │
│ + calculate() → int  │
│ + answer: int (prop) │
│ + to_dict() → dict   │
│ + __str__()          │
│ + __eq__()           │
│ + __hash__()         │
└──────────────────────┘
         │ 组合
         ▼
┌──────────────────────┐       ┌─────────────────────────┐
│    Exercise           │       │   ExerciseGenerator      │
│ ────────────────────  │       │ ──────────────────────── │
│ - _questions: List   │       │ - _strategies: List      │
│ - _index: int        │       │ ──────────────────────── │
│ ────────────────────  │       │ + generate(count)→ Exer │
│ + add(Question)      │◄──────│ - strategy_count: int    │
│ + remove(Question)   │ 使用  │ - strategy_names: List   │
│ + count: int         │       └─────────────────────────┘
│ + add_count: int     │
│ + sub_count: int     │       ┌─────────────────────────┐
│ ── Iterator ──────── │       │   ExercisePrinter        │
│ + __iter__()         │       │ ──────────────────────── │
│ + __next__()         │       │ + format_as_json()      │
│ + __getitem__()      │       │ + format_as_text()      │
└──────────────────────┘       └─────────────────────────┘
```

### 设计模式说明

#### 1. 策略模式（Strategy Pattern）

- **抽象策略**：`OperationStrategy`（ABC抽象基类）
- **具体策略**：`AdditionStrategy`、`SubtractionStrategy`
- **上下文**：`ExerciseGenerator`（组合策略）

好处：新增运算类型只需添加新策略类，生成器代码无需修改。

#### 2. 迭代器模式（Iterator Pattern）

- **聚合对象**：`Exercise`
- **迭代器**：Exercise自身实现`__iter__`/`__next__`

好处：支持`for q in exercise`语法，统一遍历方式。

## SOLID设计原则体现

| 原则 | 体现位置 | 说明 |
|------|----------|------|
| **SRP** 单一职责 | 每个类职责单一 | Question只负责题目数据，Exercise只管理集合 |
| **OCP** 开放封闭 | 策略模式 | 新增运算策略不修改现有代码 |
| **LSP** 里氏代换 | 策略继承体系 | AdditionStrategy可替换OperationStrategy |
| **ISP** 接口隔离 | OperationStrategy | 只定义3个抽象方法，接口最小化 |
| **DIP** 依赖倒转 | 构造器注入 | Generator依赖抽象策略，不依赖具体实现 |

## 运行方法

### 方式一：使用运行脚本（Windows）

双击 `run.bat` 即可启动服务器并自动打开浏览器。

### 方式二：手动运行

```bash
cd exp2-oop
python app.py
```

然后在浏览器中访问：**http://127.0.0.1:5002**

### 方式三：运行单元测试

```bash
cd exp2-oop
python -m unittest tests.test_exercise -v
```

## 测试说明

| 测试类别 | 测试内容 |
|----------|----------|
| Question类测试 | 创建、计算、封装（只读属性）、序列化、相等判断、哈希 |
| Exercise类测试 | 数量统计、增删题目、迭代器协议、索引访问、len支持 |
| 策略模式测试 | 抽象类不可实例化、继承正确性、加法约束、减法约束、LSP验证 |
| ExerciseGenerator测试 | 数量正确、无重复、含两种运算、依赖注入 |
| ExercisePrinter测试 | JSON格式、文本格式、答案显示/隐藏 |
| 边界值测试 | 0+0、100+0、50+50、0-0、100-100、100-0等 |

## 技术栈

- **后端**: Python 3.x + Flask + ABC抽象基类
- **前端**: HTML5 + CSS3 + JavaScript (Fetch API)
- **设计模式**: 策略模式、迭代器模式
- **测试**: unittest
- **端口**: 5002
