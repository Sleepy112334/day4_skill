# Day4 全栈笔记应用 — CLAUDE.md

## 项目概述

基于 FastAPI + SQLAlchemy + SQLite 的全栈笔记管理应用。

## 技术栈

- **后端框架**: FastAPI (运行命令: `uvicorn backend.main:app --reload`)
- **ORM**: SQLAlchemy 2.0 (异步兼容，但本项目使用同步模式)
- **数据库**: SQLite (`backend/data.db`)
- **测试**: pytest + httpx (TestClient)
- **代码规范**: black 格式化 + ruff 检查

## 项目结构

```
day4/
├── backend/
│   ├── main.py              # 应用入口
│   ├── app/
│   │   ├── api/notes.py     # API 路由
│   │   ├── models/note.py   # 数据库模型
│   │   ├── schemas/notes.py # Pydantic schema
│   │   ├── services/        # 业务逻辑层
│   │   └── database.py      # 数据库连接
│   └── tests/               # 测试目录
├── docs/
│   ├── TASKS.md             # 任务清单
│   ├── API.md               # API 文档
│   └── writeupCN.md         # 实验报告
└── .claude/
    ├── commands/             # 自定义命令
    ├── skills/               # 技能包
    └── agents/               # 子代理配置
```

## 开发规范

### 命名规范
- API 路由: `backend/app/api/*.py`
- 数据模型: `backend/app/models/*.py`
- Schema: `backend/app/schemas/*.py`
- 测试文件: `backend/tests/test_*.py`

### 编码约束
- 使用 `black` 格式化代码
- 使用 `ruff` 进行 lint 检查
- 禁止使用 `print()` 调试，使用 logger
- 异常统一使用 HTTPException
- API 路由函数使用类型注解

### 工作流程（TDD）
1. 先写测试 (pytest)
2. 再写实现代码
3. 运行测试验证
4. 提交前执行 `/full-check`

### 安全约束
- 禁止执行 `rm -rf` 等破坏性命令
- 禁止修改系统级文件
- 修改前先确保测试通过
