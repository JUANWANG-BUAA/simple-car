# 覆盖率基线报告（Coverage Baseline）

> 生成日期：2026-08-05 ｜ 环境：macOS / Python 3.13.13 / pytest 9.0.3 / coverage 7.15.3 / pytest-cov 7.1.0
> 本报告为全仓覆盖率基线，用于衡量后续改动对测试覆盖的影响。数据来自下方权威命令的 `--cov-report=term` 输出，与独立 `coverage report` 重算口径一致（同一 `.coverage` 数据源）。

## 1. 运行方式

```bash
python -m pytest tests -q \
    --cov=chassis --cov=damiao --cov=lift --cov=sensor \
    --cov=web_backend --cov=orchestrator --cov=log \
    --cov=base --cov=can_utils \
    --cov-report=term-missing
```

> **命令说明**：coverage 会把带 `.py` 后缀的参数当作**模块名**解析，导致 "Module base.py was never imported" 警告。此处使用模块名 `--cov=base --cov=can_utils`（与仓库内 CI `.github/workflows/ci.yml` 一致），使两个文件真正计入基线。复测请使用本命令，保持口径一致。**测量前先 `rm -f .coverage`**，避免并行会话遗留的合并数据导致虚高。

覆盖率排除项配置在 `.coveragerc`（`[run] omit`）：`tests/`、`web_frontend/`、`web_backend/app/static/`、`damiao-rust/`、`ros_bridge_py2/`、`ros_dummy/`、`log_file/`、`build/`、`analysis/`、`tools/`、`skills/`、虚拟环境目录、`__pycache__/` 等非交付代码。

`pytest-cov>=4` 已写入 `requirements-dev.txt`；覆盖率产物（`.coverage`、`.coverage.*`、`coverage.xml`、`htmlcov/`、`.ruff_cache/`）已加入 `.gitignore`。

## 2. 结果摘要

- 测试结果：**928 passed**（124.57s，即 0:02:04；覆盖攻坚后测试数由 423 增至 928，运行时间相应上升）
- 总语句数：6079 ｜ 未覆盖：20
- 总覆盖率：**99%**（6079 句中 6059 覆盖）
- 附带 1 条 warning：`StarletteDeprecationWarning`（fastapi `TestClient` 的 `httpx` 用法提示），非失败项

## 3. 各模块覆盖率

| 模块 | 语句数 | 未覆盖 | 覆盖率 |
|------|-------|-------|-------|
| base.py | 88 | 0 | 100% |
| can_utils.py | 44 | 0 | 100% |
| chassis/`__init__`.py | 49 | 0 | 100% |
| chassis/config.py | 20 | 0 | 100% |
| chassis/controller.py | 313 | 0 | 100% |
| chassis/enums.py | 7 | 0 | 100% |
| damiao/`__init__`.py | 91 | 0 | 100% |
| damiao/config.py | 39 | 0 | 100% |
| damiao/controller.py | 359 | 0 | 100% |
| damiao/enums.py | 22 | 0 | 100% |
| lift/`__init__`.py | 83 | 0 | 100% |
| lift/config.py | 24 | 0 | 100% |
| lift/controller.py | 384 | 0 | 100% |
| lift/enums.py | 5 | 0 | 100% |
| log/`__init__`.py | 3 | 0 | 100% |
| log/core.py | 364 | 0 | 100% |
| orchestrator/`__init__`.py | 10 | 0 | 100% |
| orchestrator/core.py | 337 | 0 | 100% |
| orchestrator/sequence_validation.py | 78 | 0 | 100% |
| sensor/`__init__`.py | 13 | 0 | 100% |
| sensor/bridge_runtime.py | 283 | 0 | 100% |
| sensor/core.py | 562 | 0 | 100% |
| sensor/enums.py | 8 | 0 | 100% |
| sensor/factory.py | 29 | 0 | 100% |
| sensor/file_browser.py | 96 | 0 | 100% |
| sensor/interfaces.py | 5 | 0 | 100% |
| sensor/models.py | 53 | 0 | 100% |
| sensor/providers/`__init__`.py | 3 | 0 | 100% |
| sensor/providers/xmlrpc_query.py | 134 | 1 | 99% |
| sensor/ros_query.py | 155 | 0 | 100% |
| sensor/runtime.py | 154 | 1 | 99% |
| sensor/state.py | 93 | 0 | 100% |
| sensor/system_monitor.py | 67 | 2 | 97% |
| sensor/updater.py | 169 | 0 | 100% |
| sensor/utils.py | 17 | 0 | 100% |
| web_backend/app/`__init__`.py | 0 | 0 | 100% |
| web_backend/app/api/`__init__`.py | 0 | 0 | 100% |
| web_backend/app/api/http.py | 178 | 0 | 100% |
| web_backend/app/api/websocket.py | 150 | 0 | 100% |
| web_backend/app/api/websocket_commands.py | 226 | 0 | 100% |
| web_backend/app/api/websocket_payloads.py | 90 | 0 | 100% |
| web_backend/app/api/websocket_runtime.py | 20 | 0 | 100% |
| web_backend/app/core/`__init__`.py | 0 | 0 | 100% |
| web_backend/app/core/auth.py | 59 | 0 | 100% |
| web_backend/app/core/cleanup.py | 32 | 0 | 100% |
| web_backend/app/core/execution.py | 74 | 0 | 100% |
| web_backend/app/core/hardware.py | 247 | 0 | 100% |
| web_backend/app/core/hardware_mode.py | 27 | 0 | 100% |
| web_backend/app/core/log_stream.py | 137 | 0 | 100% |
| web_backend/app/core/motion.py | 103 | 0 | 100% |
| web_backend/app/core/runtime_log.py | 7 | 0 | 100% |
| web_backend/app/main.py | 108 | 0 | 100% |
| web_backend/app/services/`__init__`.py | 0 | 0 | 100% |
| web_backend/app/services/_broadcast_base.py | 67 | 0 | 100% |
| web_backend/app/services/broadcast.py | 13 | 0 | 100% |
| web_backend/app/services/logs.py | 62 | 2 | 97% |
| web_backend/app/services/sensor_broadcast.py | 6 | 0 | 100% |
| web_backend/app/services/sensor_control.py | 38 | 0 | 100% |
| web_backend/app/services/sequence.py | 105 | 0 | 100% |
| web_backend/app/services/sequence_validation.py | 3 | 0 | 100% |
| web_backend/app/services/state.py | 66 | 0 | 100% |
| web_backend/app/services/websocket.py | 86 | 0 | 100% |
| web_backend/run.py | 14 | 14 | 0% |
| **TOTAL** | **6079** | **20** | **99%** |

`web_backend/run.py` 为 dev 入口（仅 `uvicorn.run`），0% 属预期，不影响实际代码路径覆盖。

## 4. 剩余未覆盖行与说明

覆盖率攻坚后仅剩 **20 条语句、5 处**未覆盖，均为防御性/入口类分支：

| 位置 | 覆盖率 | 未覆盖行 | 原因 |
|------|-------|---------|------|
| web_backend/run.py | 0% | 5–25 | dev 入口（仅 `uvicorn.run`），不做单测，属预期 |
| sensor/providers/xmlrpc_query.py | 99% | 231 | `if __name__ == "__main__": raise SystemExit(main())` CLI 工具入口守卫 |
| sensor/runtime.py | 99% | 133 | `except subprocess.TimeoutExpired` 中 `proc is None` 的防御性分支（`Popen` 不可能为 None 后又超时，实际不可达） |
| sensor/system_monitor.py | 97% | 16–17 | `except ImportError: psutil = None` 回退分支；开发/CI 环境均安装 psutil，回退不触发 |
| web_backend/app/services/logs.py | 97% | 64–65 | 路径格式校验的异常分支（`Path` 构造极少抛异常），防御性代码 |

以上分支均可留白：覆盖它们需要人为构造环境缺失或内部异常，ROI 极低，且会为防御性代码引入测试噪音。

## 5. 备注

- 覆盖率随测试改动会小幅波动；复测请使用第 1 节的同一命令（先 `rm -f .coverage`），保证口径一致。
- CI（`.github/workflows/ci.yml`）使用同一组 `--cov` source 运行 `--cov-report=term --cov-fail-under=95` 门禁；当前实测 99% 远高于门禁阈值，未触发失败。
- 本基线为**模拟模式**（无真实 CAN/ROS）下测得；真实硬件路径（CAN 收发、ROS 启动、桥接进程）覆盖率天然偏低，属预期，不应据此削减相关测试。
- 本报告语句数/未覆盖为 2026-08-05 最终快照（R1–R4 全部轮次完成后）。
- 测试数为 **928 passed**（覆盖攻坚轮由 423 增至 928）；运行时间 124.57s，主要开销来自集成脚本与模拟器内的真实 `time.sleep` 时序等待。
