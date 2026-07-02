#!/usr/bin/env python3
"""
full-check: 全链路质量验证脚本
自动执行 lint、格式检查、测试执行，生成可视化报告。
"""

import subprocess
import sys
import os
from pathlib import Path
from datetime import datetime


def eprint(*args, **kwargs):
    """Print with utf-8 encoding support on Windows."""
    text = " ".join(str(a) for a in args)
    try:
        print(text)
    except UnicodeEncodeError:
        print(text.encode("utf-8", errors="replace").decode("gbk", errors="replace"))


REPO_ROOT = Path(__file__).resolve().parents[4]
BACKEND_DIR = REPO_ROOT / "backend"
TEST_DIR = REPO_ROOT / "backend" / "tests"


BLACK_CMD = "python -m black"
RUFF_CMD = "python -m ruff"
PYTEST_CMD = "python -m pytest"


def run(cmd: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
    eprint(f"  $ {cmd}")
    return subprocess.run(cmd, cwd=cwd or REPO_ROOT, capture_output=True, text=True, shell=True)


def section(title: str):
    eprint(f"\n{'='*60}")
    eprint(f"  {title}")
    eprint(f"{'='*60}")


def main() -> int:
    start = datetime.now()
    eprint(f"[full-check] Begin -- {start.strftime('%Y-%m-%d %H:%M:%S')}\n")
    eprint(f"   项目路径: {REPO_ROOT}")

    results: dict[str, bool | None] = {}

    # ---- Step 1: Black 格式检查 ----
    section("Step 1/4: Black 格式检查")
    r = run(f"{BLACK_CMD} --check {BACKEND_DIR}")
    if r.returncode == 0:
        eprint("  [PASS] Black 通过")
        results["black"] = True
    else:
        eprint("  [FAIL] Black 检查失败，尝试自动修复...")
        fix = run(f"{BLACK_CMD} {BACKEND_DIR}")
        if fix.returncode == 0:
            eprint("  [FIXED] Black 自动修复成功")
            results["black"] = True
        else:
            eprint("  [FAIL] Black 修复失败")
            results["black"] = False
    if r.stdout:
        eprint(r.stdout)
    if r.stderr:
        eprint(r.stderr)

    # ---- Step 2: Ruff Lint 检查 ----
    section("Step 2/4: Ruff Lint 检查")
    r = run(f"{RUFF_CMD} check {BACKEND_DIR}")
    if r.returncode == 0:
        eprint("  [PASS] Ruff 通过")
        results["ruff"] = True
    else:
        eprint("  [FAIL] Ruff 发现问题，尝试自动修复...")
        fix = run(f"{RUFF_CMD} check --fix {BACKEND_DIR}")
        if fix.returncode == 0:
            eprint("  [FIXED] Ruff 自动修复成功")
            results["ruff"] = True
        else:
            eprint("  [FAIL] Ruff 修复后仍有问题")
            results["ruff"] = False
    if r.stdout:
        eprint(r.stdout)
    if r.stderr:
        eprint(r.stderr)

    # ---- Step 3: Pytest 测试 ----
    section("Step 3/4: Pytest 测试执行")
    r = run(
        f"{PYTEST_CMD} {TEST_DIR} -v --tb=short -q",
    )
    test_passed = r.returncode == 0
    results["test"] = test_passed
    if test_passed:
        eprint("  [PASS] 测试全部通过")
    else:
        eprint("  [FAIL] 测试存在失败")
    eprint(f"\n{r.stdout}")
    if r.stderr:
        eprint(f"stderr:\n{r.stderr}")

    # ---- Step 4: 生成报告 ----
    section("Step 4/4: 质量报告")

    passed_count = sum(1 for v in results.values() if v is True)
    total_count = len(results)
    score = passed_count / total_count * 100

    if score == 100:
        grade = "[GREEN] 优秀"
    elif score >= 66:
        grade = "[YELLOW] 需改进"
    else:
        grade = "[RED] 不合格"

    elapsed = (datetime.now() - start).total_seconds()

    eprint(f"""
+------------------------------------------------+
|              质量检查报告                        |
+------------------------------------------------+
|  检查项         状态                            |
|  Black 格式     {"[PASS]" if results.get("black") else "[FAIL]"}                         |
|  Ruff Lint      {"[PASS]" if results.get("ruff") else "[FAIL]"}                         |
|  Pytest 测试     {"[PASS]" if results.get("test") else "[FAIL]"}                         |
+------------------------------------------------+
|  综合评级:      {grade}                          |
|  耗时:          {elapsed:.1f}s                            |
+------------------------------------------------+
""")

    return 0 if score == 100 else 1


if __name__ == "__main__":
    sys.exit(main())
