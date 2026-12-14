# SimpleCar 数据采集车控制系统

SimpleCar 将底盘、三轴云台、升降平台和 ROS 传感器统一到 Web 操作台，支持手动控制、JSON 时间线编排、状态监控、录制管理和日志追踪。真实设备运行在 Linux / Jetson；Windows、macOS 和 Linux 可用相同后端运行软件仿真。

代码仓库：[GitHub / simple-car](https://github.com/JUANWANG-BUAA/simple-car) · [Gitee / simple-car](https://gitee.com/juanwangshere/simple-car)。后端为 Python + FastAPI，前端为 Vue 3 + TypeScript + Pinia，设备通过 CAN 与 ROS 接入。

## 给接手学习的同学

先运行，再沿一条控制链阅读代码。无需第一遍背 CAN 报文字节。

1. [Windows 快速启动与演示](docs/WINDOWS_QUICKSTART.md)：安装、双击启动、离线演示准备、排障。
2. [设计与面试学习交接](docs/LEARNING_HANDOFF.md)：业务约束、架构取舍、并发、失联保护、序列、ROS、面试追问、七天学习安排。
3. [工程交付与 CI/CD](docs/ENGINEERING.md)：统一门禁、Gitee + Jenkins 接入、跨平台流水线、依赖审计、交付与回滚。
4. [文档导航](docs/DOCUMENTATION_GUIDE.md)：区分当前文档和历史报告。

## Windows 一次启动

准备 Git、Python 3.12/3.13（最低 3.10）、Node.js 22.12+ 或 24 LTS，然后在 PowerShell 中执行：

```powershell
git clone https://gitee.com/juanwangshere/simple-car.git
cd simple-car
.\start.bat
```

也可双击 `start.bat`。脚本创建 `.venv`、安装依赖、构建前端，服务就绪后打开 `http://127.0.0.1:8000`。首次需要联网；之后可用 `.\start.bat --skip-install` 快速演示。按 `Ctrl+C` 退出；端口占用时用 `--port 8001`。

macOS / Linux 本地仿真：

```bash
python3 tools/bootstrap.py
```

这两个启动入口明确强制软件仿真、关闭 ROS bridge，仅监听本机。真实设备部署使用下文的独立流程。`.env.example` 是配置参考，应用不会自动读取 `.env`。

## 核心设计

| 模块 | 职责 | 设计要点 |
|---|---|---|
| `chassis/`、`damiao/`、`lift/` | 底盘、云台、升降 CAN 驱动 | 独立协议、单例生命周期、线程安全、统一仿真入口 |
| `sensor/` | ROS 节点/进程、录制、回放与状态 | 进程生命周期和 ROS 图分开观测，长操作独立调度 |
| `orchestrator/` | JSON 时间线校验与执行 | 初始定位 + 开环速度预设，停止和失败向上传播 |
| `web_backend/` | FastAPI HTTP / WebSocket | 认证与运行策略、异步 facade、线程池、状态广播 |
| `web_frontend/` | Vue 操作台 | 页面、共享状态、连接与命令交互；硬件策略属于后端 |
| `tests/`、`tools/` | 回归、启动、审计与打包 | 仿真门禁和真实服务冒烟，可追溯源码与前端交付包 |

控制命令和状态回流是两条链。`success=true` 表示对应处理/发送成功，不能直接解释为机械到位。手动底盘运动有连接归属、心跳租约和看门狗；软件急停同时停止序列生产者与设备。线程超时不等于底层任务已被取消。

本项目提供上位机控制与系统集成，没有实现自主导航或硬实时控制。仿真测试不证明实车制动距离、负载性能与多轴同步误差。

## 开发与验证

准备开发环境：

```bash
python tools/bootstrap.py --setup-only --dev
.venv/bin/python tools/check.py all
```

Windows 第二条用 `.\.venv\Scripts\python.exe tools\check.py all`。统一门禁包括 Ruff、Pyright、全量 pytest / 95% 覆盖率、前端类型/规范/格式/构建，以及启动真实服务的 HTTP / WebSocket 冒烟。可用 `python`、`frontend`、`smoke` 参数分别检查，详见 [贡献指南](CONTRIBUTING.md)。

需要前端热更新时，两个终端分别运行：

```bash
# 终端一：本地仿真后端
SIMPLECAR_HARDWARE_MODE=simulation .venv/bin/python main.py --host 127.0.0.1
```

```bash
# 终端二：Vite 热更新
cd web_frontend
npm run dev
```

开发页面访问 `http://localhost:5173`，代理到后端 `8000`。`8000` 提供已构建的页面，前端源码修改后需要重新 build。

## 验证状态与持续交付

2026-10-21 在 macOS / Python 3.13 隔离环境实测：**998 项通过，语句覆盖率 99.54%**；Ruff、Pyright、前端门禁、真实服务冒烟均通过。Python 依赖与 npm 运行依赖审计无已知命中；npm 开发工具存在一项有到期时间的公告例外，参见 [工程说明](docs/ENGINEERING.md)。完整口径与限制见 [核验记录](docs/VERIFICATION_2026-10-21.md) 和 [覆盖率基线](docs/COVERAGE_BASELINE.md)。

仓库提供 Python 3.10/3.13 × Windows/Linux 的 GitHub Actions、前端矩阵、仿真交付流水线，以及 Gitee 可接入的 `Jenkinsfile`。**Gitee push 不会执行 GitHub Actions**；远端执行结果需要对应 CI 平台记录，接入步骤见 [ENGINEERING.md](docs/ENGINEERING.md)。

已提交且验证过的版本可以运行 `python tools/build_release.py`，生成包含源码、静态前端、版本清单与 SHA256 的 zip。交付包不含 Python 解释器和平台依赖，不是离线安装器。

## 真实设备部署

CAN 配置：`can1` 升降 250 kbit/s，`can2` 底盘 500 kbit/s，`can3` 云台 250 kbit/s。构建前端后由后端单进程提供页面；真实模式使用 `SIMPLECAR_HARDWARE_MODE=real-strict` 并配置 `SIMPLECAR_AUTH_TOKEN` 和允许的来源。

- [运行配置](docs/RUNTIME_CONFIGURATION.md)：模式、认证、环境变量和 systemd。
- [部署验证](docs/DEPLOYMENT_VERIFICATION.md)：Linux / Jetson 环境与实车检查。
- [ROS bridge / KITTI 部署](ROS_BRIDGE_DEPLOYMENT.md)：Python 3 → Python 2 sidecar → ROS 录制链。
- [API 参考](docs/API_REFERENCE.md)：HTTP、WebSocket 与序列格式。

`real-strict` 约束 CAN fallback 与认证；传感器仍有独立的环境检测，必须另外检查真实 ROS 节点、数据发布和文件落盘，不能只看模式名称。

[贡献指南](CONTRIBUTING.md) · [开发约定](AGENTS.md) · [优化队列](docs/PROJECT_OPTIMIZATION_TODOLIST.md) · [安全策略](SECURITY.md) · [行为准则](CODE_OF_CONDUCT.md) · [MIT License](LICENSE)
