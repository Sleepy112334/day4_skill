---
description: "运行项目测试，自动反馈测试结果"
---

# /tests — 运行项目测试

## 执行指令

```bash
python -m pytest backend/tests -v --tb=short -q 2>&1
```

## 功能说明

- 自动运行 `backend/tests/` 目录下的所有测试
- 显示详细测试结果（通过/失败/跳过）
- 如有失败，显示失败原因和堆栈

## 期待结果

- ✅ 全部通过：显示测试摘要
- ❌ 有失败：显示失败详细信息和错误位置
