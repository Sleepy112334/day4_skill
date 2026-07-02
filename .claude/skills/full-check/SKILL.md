---
name: full-check
description: "全链路质量验证 — 自动 lint、格式检查、测试执行与覆盖率分析，生成可视化报告"
when_to_use: "提交代码前、合并 PR 前、定期质量检查"
---

# /full-check — 全链路质量验证

## 使用方式

在 Claude Code 中调用：

```
/full-check
```

## 执行指令

```bash
python .claude/skills/full-check/scripts/run_full_check.py 2>&1
```

## 执行步骤

### 1. 代码格式检查
```bash
black --check backend/ 2>&1
```

### 2. Lint 检查
```bash
ruff check backend/ 2>&1
```

### 3. 运行测试
```bash
python -m pytest backend/tests -v --tb=short 2>&1
```

### 4. 生成报告
```bash
python -m pytest backend/tests -q --tb=short 2>&1
```

## 输出

- 格式检查结果（通过/失败）
- Lint 问题列表
- 测试通过/失败统计
- 整体质量评级：🟢 优秀 / 🟡 需改进 / 🔴 不合格

## 失败处理

- 如果 black 检查失败 → 执行 `black backend/` 自动修复
- 如果 ruff 检查失败 → 执行 `ruff check backend/ --fix` 自动修复
- 如果测试失败 → 输出失败详情和堆栈
