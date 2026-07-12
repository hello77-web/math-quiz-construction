# 实验7：应用数据库 - 加减法口算练习系统

## 一、项目概述

本实验在前期OOP架构、CSV数据处理、Web交互基础上，引入 **SQLite数据库** 管理题目、答案、学生和使用记录，实现数据持久化存储和统计分析功能。

**技术栈**：Python + Flask + SQLite3 + HTML/CSS/JS

**核心功能**：
1. 将题目和答案引入SQLite数据库系统
2. 从同学答题记录中发现错误较多的题目
3. 总结普遍存在的问题（错误率统计、运算类型对比等）
4. 支持每位同学的使用记录（注册、答题历史、成绩趋势）

---

## 二、系统用例图和用例描述

### 2.1 系统用例图（文字描述）

```
┌─────────────────────────────────────────┐
│              口算练习系统                  │
│                                         │
│  ┌─────────┐                            │
│  │  学生    │──── 注册/登录              │
│  │         │──── 在线练习               │
│  │         │──── 查看个人成绩            │
│  │         │──── 查看错题记录            │
│  └─────────┘                            │
│                                         │
│  ┌─────────┐                            │
│  │  教师    │──── 查看统计分析           │
│  │         │──── 查看错误率统计          │
│  │         │──── 查看成绩排名            │
│  │         │──── 查看班级统计            │
│  └─────────┘                            │
└─────────────────────────────────────────┘
```

### 2.2 用例描述

| 用例名称 | 参与者 | 前置条件 | 主要流程 | 后置条件 |
|---------|-------|---------|---------|---------|
| 注册学生 | 学生 | 无 | 输入姓名和班级 → 提交 → 系统存入数据库 | 学生记录创建 |
| 在线练习 | 学生 | 已注册 | 选择类型和题量 → 系统从数据库抽题 → 逐题作答 → 提交批改 | 答题记录和成绩存入数据库 |
| 查看统计 | 教师 | 有答题数据 | 访问统计页面 → 系统查询数据库聚合统计 | 展示错误率、排名等 |
| 查看个人记录 | 学生 | 已有答题记录 | 选择学生 → 系统查询该生所有答题和成绩 | 展示使用记录和趋势 |
| 学生管理 | 教师 | 无 | 添加/删除学生 → 系统更新数据库 | 学生列表更新 |

---

## 三、数据字典

### 3.1 students（学生表）

| 字段名 | 类型 | 约束 | 说明 |
|-------|------|------|------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | 学生ID |
| name | TEXT | NOT NULL | 学生姓名 |
| class_name | TEXT | DEFAULT '' | 班级名称 |
| created_at | TEXT | NOT NULL DEFAULT now | 注册时间 |

### 3.2 questions（题目表）

| 字段名 | 类型 | 约束 | 说明 |
|-------|------|------|------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | 题目ID |
| operand1 | INTEGER | NOT NULL | 操作数1 |
| operand2 | INTEGER | NOT NULL | 操作数2 |
| operator | TEXT | NOT NULL, CHECK IN ('+','-') | 运算符 |
| answer | INTEGER | NOT NULL | 正确答案 |
| difficulty | TEXT | DEFAULT 'medium', CHECK IN ('easy','medium','hard') | 难度等级 |

### 3.3 exercises（练习卷表）

| 字段名 | 类型 | 约束 | 说明 |
|-------|------|------|------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | 练习卷ID |
| name | TEXT | DEFAULT '' | 练习名称 |
| type | TEXT | NOT NULL, CHECK IN ('addition','subtraction','mixed') | 练习类型 |
| created_at | TEXT | NOT NULL DEFAULT now | 创建时间 |

### 3.4 exercise_questions（练习-题目关联表）

| 字段名 | 类型 | 约束 | 说明 |
|-------|------|------|------|
| exercise_id | INTEGER | FK → exercises(id) | 练习卷ID |
| question_id | INTEGER | FK → questions(id) | 题目ID |
| | | PRIMARY KEY (exercise_id, question_id) | 联合主键 |

### 3.5 answers（答题记录表）

| 字段名 | 类型 | 约束 | 说明 |
|-------|------|------|------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | 记录ID |
| student_id | INTEGER | FK → students(id) | 学生ID |
| question_id | INTEGER | FK → questions(id) | 题目ID |
| user_answer | INTEGER | NOT NULL | 学生作答 |
| is_correct | INTEGER | NOT NULL, CHECK IN (0,1) | 是否正确 |
| answered_at | TEXT | NOT NULL DEFAULT now | 答题时间 |

### 3.6 results（练习结果表）

| 字段名 | 类型 | 约束 | 说明 |
|-------|------|------|------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | 结果ID |
| student_id | INTEGER | FK → students(id) | 学生ID |
| exercise_id | INTEGER | FK → exercises(id) | 练习卷ID |
| score | REAL | NOT NULL | 得分(0-100) |
| total | INTEGER | NOT NULL | 总题数 |
| completed_at | TEXT | NOT NULL DEFAULT now | 完成时间 |

---

## 四、数据概念设计（E-R模型）

### E-R模型描述

**实体**：
1. **学生（Student）**：id, name, class_name
2. **题目（Question）**：id, operand1, operand2, operator, answer, difficulty
3. **练习卷（Exercise）**：id, name, type
4. **答题记录（Answer）**：id, user_answer, is_correct, answered_at
5. **练习结果（Result）**：id, score, total, completed_at

**联系**：
1. **学生—答题—题目**（多对多）：一个学生可以答多道题，一道题可以被多个学生作答，通过 answers 表实现
2. **学生—练习—练习卷**（多对多）：一个学生可以完成多份练习卷，一份练习卷可以被多个学生完成，通过 results 表实现
3. **练习卷—包含—题目**（多对多）：一份练习卷包含多道题目，一道题目可以出现在多份练习卷中，通过 exercise_questions 表实现

**E-R图（文字表示）**：
```
[学生] ──答题──< [答题记录] >── [题目]
  │                                    │
  │                                    │
  └──完成──< [练习结果] >── [练习卷] ──包含──> [题目]
```

---

## 五、数据逻辑设计（关系模式）

将E-R模型转换为关系模式：

1. **students**（<u>id</u>, name, class_name, created_at）
2. **questions**（<u>id</u>, operand1, operand2, operator, answer, difficulty）
3. **exercises**（<u>id</u>, name, type, created_at）
4. **exercise_questions**（<u>exercise_id</u>, <u>question_id</u>）
   - exercise_id → exercises(id)（外键）
   - question_id → questions(id)（外键）
5. **answers**（<u>id</u>, student_id, question_id, user_answer, is_correct, answered_at）
   - student_id → students(id)（外键）
   - question_id → questions(id)（外键）
6. **results**（<u>id</u>, student_id, exercise_id, score, total, completed_at）
   - student_id → students(id)（外键）
   - exercise_id → exercises(id)（外键）

---

## 六、数据物理设计（SQLite建表SQL）

完整的建表SQL见 `sql/schema.sql`，包含：
- `PRAGMA foreign_keys = ON` 开启外键约束
- 6张表的 `CREATE TABLE IF NOT EXISTS` 语句
- 主键、外键、CHECK约束、DEFAULT值
- 索引创建语句

常用查询SQL见 `sql/queries.sql`，包含CRUD操作和统计分析查询。

---

## 七、使用SQLite数据库

### 7.1 数据库连接管理（单例模式）

`src/database/db_connection.py` 中的 `DatabaseConnection` 类：
- **单例模式**：`__new__` + 线程锁，全局唯一连接实例
- **上下文管理器**：支持 `with` 语句，自动管理事务
- **异常处理**：捕获 `sqlite3.Error`，自动回滚
- **外键约束**：连接时自动开启 `PRAGMA foreign_keys = ON`
- **Row工厂**：`row_factory = sqlite3.Row`，支持列名访问

```python
# 使用示例
with DatabaseConnection() as conn:
    cursor = conn.execute("SELECT * FROM students")
    rows = cursor.fetchall()
```

### 7.2 DAO模式（数据访问对象）

每个表对应一个DAO类，封装CRUD操作：
- `QuestionDAO`：题目增删改查
- `AnswerDAO`：答题记录管理
- `StudentDAO`：学生管理
- `ResultDAO`：练习结果管理

所有DAO使用 **参数化查询（?占位符）** 防止SQL注入。

---

## 八、数据处理语句（CRUD SQL）

详见 `sql/queries.sql`，包括：
1. 新增学生：`INSERT INTO students (name, class_name) VALUES (?, ?)`
2. 查询学生：`SELECT * FROM students ORDER BY created_at DESC`
3. 更新学生：`UPDATE students SET class_name = ? WHERE id = ?`
4. 删除学生：`DELETE FROM students WHERE id = ?`
5. 错误率统计：`SELECT ... SUM(CASE WHEN is_correct = 0 ...) / COUNT(...) ...`
6. 成绩排名：`SELECT ... AVG(r.score) ... GROUP BY s.id ORDER BY avg_score DESC`
7. 班级统计：`SELECT ... GROUP BY s.class_name`
8. 运算类型对比：`SELECT ... GROUP BY q.operator`

---

## 九、数据库链接设计

`DatabaseConnection` 类采用单例模式管理数据库连接：

```
DatabaseConnection（单例）
├── get_connection() → sqlite3.Connection  （惰性创建）
├── execute(sql, params) → cursor           （非查询，自动commit/rollback）
├── query(sql, params) → list[Row]          （查询，返回列表）
├── query_one(sql, params) → Row | None     （查询单条）
├── close()                                  （关闭连接）
├── __enter__ / __exit__                     （上下文管理器）
└── reset_instance()                         （重置单例，用于测试）
```

---

## 十、测试数据和单元测试

### 测试文件
- `tests/test_question_dao.py`：题目DAO测试
  - test_insert：插入题目
  - test_find_by_id：按ID查询
  - test_find_by_operator：按运算符查询
  - test_find_random：随机抽取
  - test_find_or_create：查找或创建（去重）
  - test_count：统计总数
  - test_sql_injection_prevention：SQL注入防护

- `tests/test_statistics_service.py`：统计分析服务测试
  - test_get_high_error_questions：错误率统计
  - test_get_student_ranking：学生排名
  - test_get_class_stats：班级统计
  - test_get_operator_accuracy：运算类型正确率
  - test_get_overview：系统概览
  - test_get_student_trend：学生成绩趋势

### 运行测试
```bash
cd tests
python test_question_dao.py
python test_statistics_service.py
```

---

## 十一、Git代码管理

项目使用Git进行版本管理，`.gitignore` 配置了忽略数据库文件(`*.db`)和Python缓存(`__pycache__/`)。

---

## 十二、文件结构

```
exp7-database/
├── app.py                          # Flask主应用（端口5007）
├── src/
│   ├── model/                      # 模型层（Question, Exercise, Answer, Student等）
│   ├── strategy/                   # 策略层（加法/减法策略）
│   ├── service/                    # 服务层（练习、判题、统计）
│   └── database/                   # 数据库层
│       ├── db_connection.py        # 单例连接管理
│       ├── db_initializer.py       # 建表初始化
│       ├── question_dao.py         # 题目DAO
│       ├── answer_dao.py           # 答案DAO
│       ├── student_dao.py          # 学生DAO
│       └── result_dao.py           # 结果DAO
├── sql/
│   ├── schema.sql                  # 建表SQL（物理设计）
│   └── queries.sql                 # 常用查询SQL
├── templates/                      # HTML模板
├── static/                         # CSS/JS静态资源
├── tests/                          # 单元测试
├── README.md
├── run.bat
└── .gitignore
```

---

## 十三、运行方式

```bash
# 方式1：使用run.bat
双击 run.bat

# 方式2：命令行运行
python app.py

# 访问地址
http://127.0.0.1:5007
```

### Python环境
- Python路径：`C:\Users\NewUser\.workbuddy\binaries\python\envs\default\Scripts\python.exe`
- 依赖：flask, sqlite3（内置）
