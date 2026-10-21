# 软件主线覆盖率基线

2026-10-21，macOS ARM64 / Python 3.13.13 隔离环境，pytest 9.1.1、pytest-cov 7.1.0、coverage 7.16.2。对应本轮控制修复 `e4bb579` 与序列收尾补充 `23e81d3`；工程工具和依赖更新后的完整检查结果见 [核验记录](VERIFICATION_2026-10-21.md)。

## 运行口径

```bash
.venv/bin/python tools/check.py python
```

Windows 使用 `.\.venv\Scripts\python.exe`。统一入口先删除旧 `.coverage`，执行 Ruff、Pyright 和以下测量：

```bash
python -m pytest tests -q \
  --cov=chassis --cov=damiao --cov=lift --cov=sensor \
  --cov=web_backend --cov=orchestrator --cov=log \
  --cov=base --cov=can_utils \
  --cov-report=term-missing --cov-report=xml:reports/coverage.xml \
  --junitxml=reports/pytest.xml --cov-fail-under=95
```

`--cov=base` 和 `--cov=can_utils` 使用模块名，不能加 `.py`。不要在同一工作区同时跑两个覆盖率会话。报告位于 `reports/`，为本地产物或 CI artifact，不提交原始文件。

## 实测结果

- 998 项通过，131.71 秒。
- 6239 条可执行语句，覆盖 6210 条，未覆盖 29 条：**99.54%**。
- 门禁下限为 95%，没有为本轮新增逻辑降低门槛。

| 范围 | 语句数 | 未覆盖 | 语句覆盖率 |
|---|---:|---:|---:|
| `base.py` | 88 | 0 | 100.00% |
| `can_utils.py` | 44 | 0 | 100.00% |
| `chassis` | 439 | 0 | 100.00% |
| `damiao` | 511 | 0 | 100.00% |
| `lift` | 497 | 0 | 100.00% |
| `log` | 368 | 0 | 100.00% |
| `orchestrator` | 454 | 1 | 99.78% |
| `sensor` | 1843 | 5 | 99.73% |
| `web_backend` | 1995 | 23 | 98.85% |
| **总计** | **6239** | **29** | **99.54%** |

数据由本次 `.coverage` 的 `coverage json` 按目录聚合，与 pytest-cov 的总数一致；终端默认整数显示为 99%，不代表结果冲突。

## 范围与限制

`.coveragerc` 排除测试、前端/静态文件、ROS Python 2 sidecar、dummy ROS 包、实验 Rust、工具、分析、技能、运行日志、构建和虚拟环境。`main.py` 与 `tools/` 不在上述九个 `--cov` 来源中，启动链通过真实服务冒烟独立验证。

此指标是语句覆盖率，不是分支覆盖率或断言质量评分。大量 CAN/ROS 场景用 mock 或仿真；不能据此证明总线时序、制动距离、机械负载、录制数据正确性或目标机兼容性。`web_backend/run.py` 是未测的替代入口，其余遗漏可通过 `term-missing` 查到，不应只为了 100% 写无意义测试。

历史 928 项 / 6079 条语句 / 20 条遗漏为 2026-08-05 快照，本次更新后不再作为当前验收数字。后续如实报告不同系统、Python 版本的差异，并保留相同测量口径。
