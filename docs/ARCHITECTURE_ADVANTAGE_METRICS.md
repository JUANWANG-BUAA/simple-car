# SimpleCar 架构优势量化分析报告

> 生成方式：`python analysis/architecture_advantage_report.py`  
> 数据来源：当前 `F:\SimpleCar` 源码与旧架构 `F:\integrate` 源码静态扫描。  
> 中文图表字体：`Microsoft YaHei`。若在其他机器生成，应确认 matplotlib 可找到中文字体，避免图中文字变成方块。

## 1. 分析范围

本报告用于支撑论文/答辩中的“新旧架构对比”。比较对象定义如下：

- **SimpleCar 当前运行时代码**：`chassis/`、`damiao/`、`lift/`、`sensor/`、`log/`、`orchestrator/`、`web_backend/app/`。
- **integrate 旧架构核心文件**：`vehicleCtl.py`、`upDown.py`、`damiao.py`、`sequence_executor.py`、`remoteCtl.py`、`logging_system.py`、`motor_speed_coordinator.py`。
- **前端与测试**：不混入 Python LOC 主体比较，但作为架构边界和可测试性证据单独计数。

这个范围避免了“SimpleCar 因为多了 Web 前端所以 LOC 更多”造成的误读，重点比较控制系统运行时代码和工程边界。

## 2. 核心结论

1. SimpleCar 的优势不是“代码更少”，而是把旧架构中集中在巨型脚本和 GUI 线程里的职责拆成了设备包、服务层、API 层、前端状态层和测试层。
2. 旧架构最大文件 `remoteCtl.py` 为 2352 行，SimpleCar 当前最大运行时文件为 687 行；旧架构最大文件约为新架构的 3.4 倍。
3. 旧架构最大函数为 943 行，SimpleCar 最大函数为 278 行；函数级别职责显著收敛。
4. SimpleCar 有 19 个 HTTP 路由和 31 个 WebSocket 命令，旧架构没有服务化 API 边界。
5. SimpleCar 当前测试入口为 37 个 pytest 文件、341 个静态 test 函数；旧架构为 9 个测试脚本、19 个静态 test 函数。

## 3. 结构粒度指标

| 指标 | SimpleCar | integrate | 解释 |
| --- | --- | --- | --- |
| Python 文件数 | 55 | 7 | 模块化拆分程度 |
| 总 LOC | 9332 | 5653 | 新系统功能边界更多，不能只按行数评价 |
| 平均文件行数 | 169.7 | 807.6 | 旧架构约为新架构 4.8 倍 |
| 最大文件行数 | 687 (orchestrator\core.py) | 2352 (remoteCtl.py) | 旧架构最大文件约为新架构 3.4 倍 |
| 平均函数行数 | 12.3 | 25.7 | 函数粒度和可测试性 |
| 最大函数行数 | 278 (web_backend\app\api\websocket_commands.py:24:register_default_commands) | 943 (remoteCtl.py:941:init_ui) | 旧架构最大函数约为新架构 3.4 倍 |
| 类型标注覆盖 | 68.5% | 28.7% | 接口契约清晰度 |
| 模块 docstring 覆盖 | 92.7% | 57.1% | 模块职责可读性 |

## 4. 架构边界指标

| 指标 | SimpleCar | integrate | 解释 |
| --- | --- | --- | --- |
| HTTP 路由 | 19 | 0 | 服务化 API 边界 |
| WebSocket 命令 | 31 | 0 | 实时控制协议边界 |
| 后端 service 文件 | 10 | 0 | 服务层抽象 |
| 前端视图 | 8 | 0 | Web 控制台信息架构 |
| Pinia Store | 6 | 0 | 前端状态边界 |
| 测试文件 | 37 | 9 | 验证入口规模 |
| 静态 test 函数 | 341 | 19 | 可回归验证能力 |

## 5. 复杂度与可维护性

| 指标 | SimpleCar | integrate | 解释 |
| --- | --- | --- | --- |
| Radon 平均圈复杂度 | 2.78 | 3.66 | 越低越好 |
| 复杂度 A/B 占比 | 97.4% | 93.1% | 简单/中等复杂度代码比例 |
| 复杂度 D/E/F 数量 | 1 | 5 | 高风险复杂块数量 |
| 平均可维护性指数 MI | 66.94 | 33.41 | 越高越好 |
| MI A 级文件数 | 55 | 5 | 可维护性文件分布 |

## 6. 运行时韧性代理指标

| 指标 | SimpleCar | integrate | 解释 |
| --- | --- | --- | --- |
| 锁/串行化调用 | 32 | 3 | 并发控制显式化 |
| 超时标记 | 38 | 8 | 阻塞调用边界 |
| 异常处理器 | 125 | 73 | 异常隔离入口 |
| 裸 except | 0 | 1 | 越少越好 |
| 子进程调用 | 8 | 12 | 外部进程控制面 |
| 鉴权标记 | 9 | 1 | 部署安全边界 |
| 韧性机制标记 | 504 | 26 | 软失败/自愈相关代码代理指标 |

注意：韧性机制标记是静态代理指标，只能说明代码中存在更多并发控制、超时、异常隔离、鉴权和安全退出相关入口；是否真实可靠仍要结合 `pytest`、压力测试和硬件/仿真运行验证。

## 7. 论文级图表

![图1](thesis_charts/architecture_advantage_01_scale_granularity.png)
![图2](thesis_charts/architecture_advantage_02_radar.png)
![图3](thesis_charts/architecture_advantage_03_complexity_distribution.png)
![图4](thesis_charts/architecture_advantage_04_boundaries.png)
![图5](thesis_charts/architecture_advantage_05_resilience_markers.png)

## 8. 可用于论文的总结表述

与旧版 `integrate` 相比，SimpleCar 并不是简单地增加代码量，而是完成了从“桌面端巨型控制脚本”到“分层控制平台”的工程化迁移。旧架构中，车辆控制、升降控制、云台控制、序列执行和用户界面逻辑高度集中在少数大文件中，最大文件和最大函数规模都明显偏高，导致维护、测试和部署边界不清晰。SimpleCar 将这些职责拆分为硬件设备包、服务编排层、HTTP/WebSocket 接入层、前端状态层和测试体系，使控制流、状态流、日志流和部署边界可以被单独验证。

从量化指标看，SimpleCar 的平均文件行数、平均函数行数、最大文件规模和最大函数规模均显著低于旧架构，类型标注覆盖和模块文档覆盖更高；同时新增了明确的 HTTP API、WebSocket 命令注册、前端视图与状态管理边界。结合测试文件和 test 函数数量的增长，可以说明新架构更适合进行软件层压力测试、仿真验证和运行时韧性加固。

## 9. 本次交付验证快照

本报告在 2026-05-12 重新生成并完成以下自动化验证：

| 验证项 | 命令 | 结果 |
| --- | --- | --- |
| 架构量化报告生成 | `python -X utf8 analysis\architecture_advantage_report.py` | 通过；中文字体为 `Microsoft YaHei` |
| 脚本语法检查 | `python -m py_compile analysis\architecture_advantage_report.py` | 通过 |
| 后端/控制层回归测试 | `python -m pytest tests -q` | 350 passed in 71.61s |
| 前端类型检查 | `npm.cmd run type-check` | 通过 |
| 图表完整性 | matplotlib 读取 `docs/thesis_charts/architecture_advantage_*.png` | 5 张 PNG 均可读取 |

PowerShell 直接 `Get-Content` 时可能因控制台编码显示乱码；本文档和 JSON 文件均以 UTF-8 写入，已通过 Python UTF-8 读取校验。

## 10. 复现命令

```powershell
cd F:\SimpleCar
python -X utf8 analysis\architecture_advantage_report.py
python -m pytest tests -q
cd web_frontend
npm.cmd run type-check
```

生成文件：

- `docs/architecture_advantage_metrics.json`
- `docs/ARCHITECTURE_ADVANTAGE_METRICS.md`
- `docs/thesis_charts/architecture_advantage_*.png`
