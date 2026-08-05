# SimpleCar 数据采集车控制系统

<!--
  CI 徽章为占位 URL：仓库推到 GitHub 后，把 <owner>/<repo> 替换为实际
  的 owner/repo（如 octocat/simple-car），徽章即会点亮并反映最新流水线状态。
-->
![CI - Python](https://github.com/<owner>/<repo>/actions/workflows/ci.yml/badge.svg)
![CI - Frontend](https://github.com/<owner>/<repo>/actions/workflows/frontend.yml/badge.svg)
![License](https://img.shields.io/badge/license-MIT-blue)

SimpleCar 是一个面向数据采集车平台的 Python 控制系统，核心目标是把底盘、云台、升降和传感器管理统一到一个可观测、可测试、可远程操作的 Web 控制台里。

> 文档导航与时效说明见 [docs/DOCUMENTATION_GUIDE.md](./docs/DOCUMENTATION_GUIDE.md)；
> 开发/贡献约定见 [CONTRIBUTING.md](./CONTRIBUTING.md)、[AGENTS.md](./AGENTS.md)。

当前仓库已经具备以下主线能力：

- 底盘控制：前进、后退、转向、急停、电池状态、里程计
- 云台控制：Yaw / Pitch / Roll 三轴姿态控制
- 升降控制：位置控制、点动控制、预设高度
- 传感器管理：ROS 节点启动/停止、录制、回放、状态监控
- 序列编排：基于 JSON timeline 的自动动作执行
- 仿真回退：Windows / macOS 默认走 simulation，Linux 可按配置切换
- Web 控制面：FastAPI 后端 + Vue 3 前端 + WebSocket 实时状态广播
- Linux ROS bridge：`sensor.start()` 后即可发布 `/simplecar/gimbal_attitude` 与 `/simplecar/lift_height`，`sensor.record()` 仅负责启动录制落盘

## 目录结构

```text
SimpleCar/
├── chassis/                # 底盘控制
├── damiao/                 # 云台控制
├── lift/                   # 升降控制
├── sensor/                 # 传感器管理
├── orchestrator/           # 序列编排
├── log/                    # 日志系统
├── web_backend/            # FastAPI 后端
├── web_frontend/           # Vue 3 前端
├── tests/                  # 自动化测试
└── docs/                   # 项目文档
```

## 环境准备

### Python

项目当前使用 `requirements.txt` 管理后端运行依赖：

```bash
python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
```

### 前端

```bash
cd web_frontend
npm install
```

## 启动方式

### 方式 1：前后端分离开发

终端 1：

```bash
cd web_backend
python run.py
```

终端 2：

```bash
cd web_frontend
npm run dev
```

浏览器访问：

```text
http://localhost:8000
```

### 方式 2：前端构建后只跑后端

```bash
cd web_frontend
npm run build

cd ../web_backend
python run.py
```

## 验证命令

后端测试：

```bash
python -m pytest tests -q
```

前端类型检查：

```bash
cd web_frontend
npm run type-check
```

前端构建：

```bash
cd web_frontend
npm run build
```

## 运行模式与认证

项目当前通过环境变量控制运行模式与鉴权边界，最关键的是：

- `SIMPLECAR_HARDWARE_MODE`
- `SIMPLECAR_AUTH_TOKEN`
- `SIMPLECAR_ALLOWED_ORIGINS`

详细说明见：

- [文档导航与时效说明](./docs/DOCUMENTATION_GUIDE.md)
- [运行配置说明](./docs/RUNTIME_CONFIGURATION.md)

## ROS Bridge / KITTI 录制

Linux + ROS Melodic 环境下，当前桥接链路已经固定为：

- `sensor.start()` 启动 ROS 传感器图和 gimbal/lift bridge 发布
- `sensor.record()` 启动 `kitti_recorder`，开始写 `rosbag/` 和 `simplecar_pose/`
- Windows / macOS 保持仿真，不建议启用这条 Linux ROS 录制链

虚拟机收尾流程、工控机最小改动清单、脚本入口与排障说明见：

- [ROS_BRIDGE_DEPLOYMENT.md](./ROS_BRIDGE_DEPLOYMENT.md)
- [docs/ROS_BRIDGE_MIN_DEPLOYMENT.md](./docs/ROS_BRIDGE_MIN_DEPLOYMENT.md)

如果使用 `real-strict`，必须配置 `SIMPLECAR_AUTH_TOKEN`。

## 关键接口

### HTTP

- `GET /api/auth/status`
- `GET /api/state`
- `POST /api/emergency_stop`
- `GET /api/sequences`
- `GET /api/sequence?file=...`
- `POST /api/sequences/save`
- `GET /api/sensors/status`

### WebSocket

- `/ws`：主控制通道
- `/ws/logs`：实时日志流

## 推荐阅读顺序

1. [AGENTS.md](./AGENTS.md)
2. [SIMPLECAR_DEVELOPMENT_SKILL.md](./SIMPLECAR_DEVELOPMENT_SKILL.md)
3. [ROS bridge / KITTI 部署说明](./ROS_BRIDGE_DEPLOYMENT.md)
4. [文档导航与时效说明](./docs/DOCUMENTATION_GUIDE.md)
5. [运行配置说明](./docs/RUNTIME_CONFIGURATION.md)
6. [API 参考](./docs/API_REFERENCE.md)
7. [项目优化路线图](./docs/PROJECT_OPTIMIZATION_TODOLIST.md)

## 项目状态与验证

截至 `2026-08-05`，仓库主线验证状态为：

- `python -m pytest tests -q`：**928 passed**（模拟模式，约 2 分钟）
- 覆盖率基线：**99%**（6079 stmts / 20 miss，按模块明细见 [docs/COVERAGE_BASELINE.md](./docs/COVERAGE_BASELINE.md)）
- `ruff check .`：全仓（含 tests/）全绿（仅 E9/F 规则，见 `ruff.toml`）；`pyright` 0 errors
- 前端门禁（type-check / lint / stylelint / build / quality）：通过
- CI：Python（3.10 + 3.13）+ Frontend（Node 20）双流水线，见 `.github/workflows/`（顶部徽章为占位 URL，推送后替换 `<owner>/<repo>` 即点亮）

> 注：`test_api_integration.py` 运行时会创建并清理根目录 `seq_test_save.json` / `seq_test_roundtrip.json`。这两个文件仍被 git 跟踪但属测试产物，提交时应删除跟踪（`git rm --cached`）。

项目已经处于“可演示、可答辩、可继续小步收口”的状态，后续重点放在高 ROI 收口与覆盖率攻坚，而不是大规模重写。

## 社区文档

- [贡献指南](./CONTRIBUTING.md) ｜ [行为准则](./CODE_OF_CONDUCT.md) ｜ [安全策略](./SECURITY.md) ｜ [License（MIT）](./LICENSE)
