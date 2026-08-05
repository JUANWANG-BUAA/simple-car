# SimpleCar — QWEN 上下文参考

## 项目概述

SimpleCar 是一套面向数据采集车平台的 Python 控制系统，将底盘、云台、升降台、传感器管理统一到一个可观测、可测试、可远程操作的 Web 控制台。

**核心能力：**
- 底盘控制：前进/后退/转向/急停/电池/里程计
- 云台控制：Yaw / Pitch / Roll 三轴姿态
- 升降控制：位置控制 / 点动 / 预设高度
- 传感器管理：ROS 节点启停、录制、回放、状态监控
- 序列编排：基于 JSON timeline 的自动动作执行
- 仿真回退：Windows / macOS 默认走 simulation；Linux 按配置切换
- Web 控制面：FastAPI 后端 + Vue 3 前端 + WebSocket 实时状态广播
- Linux ROS bridge：`sensor.start()` 后发布 `/simplecar/gimbal_attitude` 与 `/simplecar/lift_height`

**目标平台：** NVIDIA Jetson (ARM64 Linux) / Ubuntu 18.04+ / Windows / macOS (仿真)

---

## 技术栈

| 层 | 技术 | 版本 |
|---|---|---|
| 后端语言 | Python | 3.10+ |
| Web 框架 | FastAPI + Uvicorn | 0.109.0 / 0.27.0 |
| CAN 通信 | python-can | 4.6.1 |
| 前端框架 | Vue 3 + Pinia + Vue Router | 3.4+ / 2.1+ / 4.6+ |
| 3D 渲染 | Three.js | 0.184.0 |
| 构建工具 | Vite | 4.5.x |
| 类型检查 | TypeScript + vue-tsc | ~5.3 / 3.3+ |
| 样式 | SCSS (sass) | 1.71+ |
| 代码质量 | ESLint + Stylelint + Prettier | 8.57 / 15.11 / 3.8 |
| 状态持久化 | pinia-plugin-persistedstate | 3.2.3 |
| 测试 | pytest | — |

---

## 五层架构

```
前端展示层   Vue / Pinia / WebSocket / Three.js
    ↓
API 接入层   FastAPI HTTP / WebSocket
    ↓
服务编排层   HardwareManager / SequenceService / SensorControlService
    ↓
控制与设备层  chassis / damiao / lift / sensor / orchestrator
    ↓
物理接口层   CAN / ROS / Linux process
```

控制流和状态流是分开的：
- **控制流**：用户操作 → HTTP/WS 命令 → 服务层 → 设备模块 → CAN/ROS
- **状态流**：硬件/传感器状态 → 状态聚合 → WebSocket 广播 → 前端 Store → 页面展示

---

## 目录结构

```
SimpleCar/
├── main.py                      # 根入口（启动 uvicorn）
├── base.py                      # HardwareSingleton / BaseDummyLog / RepeatedLogLimiter 共享基类
├── can_utils.py                 # CAN 总线工具函数（bring_up / fallback / send）
├── requirements.txt             # Python 依赖
├── pytest.ini                   # pytest 配置（pythonpath=., testpaths=tests）
├── .env.example                 # 环境变量示例
├── start.sh                     # 生产启动脚本（ROS env + conda + main.py）
├── ros_query.sh                 # ROS 节点/话题查询脚本
├── ROS_BRIDGE_DEPLOYMENT.md     # ROS bridge 部署说明
├── SIMPLECAR_DEVELOPMENT_SKILL.md # 接手开发必读
│
├── chassis/                     # 底盘控制（CAN 通道 can2, 500kbps）
│   ├── __init__.py              # _ChassisSingleton 单例导出
│   ├── controller.py            # ChassisController 类 + 里程计
│   ├── config.py                # CAN ID、控制参数、默认值
│   └── enums.py                 # Gear 枚举 (P/R/N/D)
│
├── damiao/                      # 云台控制（DM10010L 伺服电机, CAN 通道 can3）
│   ├── __init__.py              # _MotorsSingleton 单例导出
│   ├── controller.py            # MotorController 类
│   ├── config.py                # CAN ID、角度限位、DmActData
│   └── enums.py                 # DM_Motor_Type / Control_Mode
│
├── lift/                        # 升降控制（CAN 通道 can1, 250kbps, SDO 协议）
│   ├── __init__.py              # _LiftSingleton 单例导出
│   ├── controller.py            # LiftController 类
│   ├── config.py                # CAN ID、SDO 命令、单位换算
│   └── enums.py                 # ControlMode (RELATIVE/ABSOLUTE)
│
├── sensor/                      # ROS 传感器管理
│   ├── __init__.py              # get_sensor_service / get_sensor_manager
│   ├── core.py                  # SensorManagerV2 主实现
│   ├── interfaces.py            # SensorService 抽象
│   ├── factory.py               # 单例工厂
│   ├── models.py                # 数据类（ProcessInfo, SensorNodeInfo 等）
│   ├── enums.py                 # SensorStatus, RecordStatus 枚举
│   ├── ros_query.py             # ROS XML-RPC 查询工具
│   ├── runtime.py               # 传感器子进程运行时辅助
│   ├── state.py                 # 传感器状态视图构建
│   ├── updater.py               # 自动更新线程（ROS 信息刷新）
│   ├── bridge_runtime.py        # 录制 bridge 会话辅助
│   ├── file_browser.py          # 录制文件浏览
│   ├── system_monitor.py        # 系统资源监控
│   ├── utils.py                 # 工具函数
│   ├── AGENTS.md                # 传感器模块专属约定
│   └── providers/               # ROS Master XML-RPC 客户端
│       └── xmlrpc_query.py
│
├── orchestrator/                # 序列编排器（开环速度预设）
│   ├── __init__.py              # Orchestrator / Point 导出
│   └── core.py                  # Orchestrator 类
│
├── log/                         # 彩色日志系统（ANSI）
│   ├── __init__.py              # Logger / ModuleInterface 导出
│   └── core.py                  # Logger 实现（560 行）
│
├── web_backend/                 # FastAPI 后端
│   ├── run.py                   # 后端入口（uvicorn）
│   └── app/
│       ├── main.py              # FastAPI 应用 + lifespan + CORS + 静态文件 + SPA
│       ├── core/
│       │   ├── hardware.py      # HardwareManager 单例
│       │   ├── hardware_mode.py # 运行模式策略（sim/real/auto）
│       │   ├── auth.py          # Bearer Token 鉴权
│       │   ├── log_stream.py    # 日志流广播
│       │   └── cleanup.py       # 信号处理与资源清理
│       ├── api/
│       │   ├── http.py          # HTTP 路由（全部 REST 端点）
│       │   ├── websocket.py     # WebSocket 入口
│       │   ├── websocket_commands.py  # 命令注册表（gimbal/lift/chassis/sensor/sequence）
│       │   ├── websocket_payloads.py  # Payload 校验辅助
│       │   └── websocket_runtime.py   # 运行时 WebSocket 工具
│       └── services/
│           ├── broadcast.py         # 状态广播服务
│           ├── logs.py              # 日志文件浏览服务
│           ├── sensor_broadcast.py  # 传感器状态广播
│           ├── sensor_control.py    # 传感器控制（start/stop/record/replay）
│           ├── sequence.py          # 序列执行服务
│           ├── sequence_validation.py # JSON 序列校验与规范化
│           ├── state.py             # 系统状态聚合
│           ├── websocket.py         # WebSocket 连接管理器
│           └── _broadcast_base.py   # 回调广播基类
│
├── web_frontend/                # Vue 3 前端
│   ├── package.json             # NPM 依赖与脚本
│   ├── vite.config.ts           # Vite 构建配置（输出到 web_backend/app/static）
│   ├── tsconfig.json            # TypeScript 配置
│   └── src/
│       ├── main.ts              # 入口
│       ├── App.vue              # 根组件（控制台布局）
│       ├── router/index.ts      # 路由定义（8 条，懒加载）
│       ├── stores/              # Pinia stores（Composition API）
│       │   ├── hardware.ts      # 硬件状态
│       │   ├── sensors.ts       # 传感器状态 + ROS 图
│       │   ├── logs.ts          # 日志查看器
│       │   ├── logStream.ts     # 实时日志流
│       │   ├── settings.ts      # 用户设置（持久化）
│       │   └── toast.ts         # Toast 通知
│       ├── views/               # 页面组件（8 个视图）
│       │   ├── DashboardView.vue
│       │   ├── GimbalView.vue
│       │   ├── LiftView.vue
│       │   ├── ChassisView.vue
│       │   ├── SensorView.vue
│       │   ├── SequenceManageView.vue
│       │   ├── LogsView.vue
│       │   ├── LogStreamView.vue
│       │   └── AGENTS.md        # 视图专属约定
│       ├── types/index.ts       # TypeScript 接口定义
│       ├── utils/
│       │   ├── websocket.ts     # WebSocket 客户端单例
│       │   ├── api.ts           # HTTP API 辅助
│       │   ├── auth.ts          # Token 鉴权辅助
│       │   ├── helpers.ts       # 通用辅助
│       │   └── theme.ts         # 主题工具
│       ├── composables/         # Vue 组合式函数
│       │   ├── useCommandLifecycle.ts
│       │   ├── useLocalStorage.ts
│       │   └── useSensorStatusSync.ts
│       ├── components/ui/       # 可复用 UI 组件
│       │   ├── AttitudeBall.vue  # 3D 姿态球（Three.js）
│       │   ├── Badge.vue
│       │   ├── Button.vue
│       │   ├── Card.vue
│       │   ├── Icon.vue
│       │   ├── PageHeader.vue
│       │   ├── ToastContainer.vue
│       │   └── index.js
│       └── styles/              # SCSS 样式
│           ├── variables.scss
│           ├── mixins.scss
│           ├── mixins-v2.scss
│           ├── global.scss
│           ├── design-system.scss
│           └── animations.scss
│
├── tests/                       # 测试（42 个文件）
│   ├── test_chassis.py / test_chassis_simple.py     # 底盘测试
│   ├── test_damiao.py / test_damiao_lift.py         # 云台测试
│   ├── test_lift.py / test_lift_stop_robustness.py  # 升降测试
│   ├── test_ros_query.py                            # ROS 查询测试
│   ├── test_sensor_*.py (12 个)                     # 传感器测试套件
│   ├── test_sequence_*.py (3 个)                    # 序列测试套件
│   ├── test_runtime_*.py (2 个)                     # 运行时测试
│   ├── test_websocket_command_registry.py           # WebSocket 命令测试
│   ├── test_api_integration.py                      # API 集成测试
│   ├── test_broadcast_base.py                       # 广播基类测试
│   ├── test_connection_manager.py                   # 连接管理测试
│   ├── test_log_service.py / test_log_stream_service.py / test_log_throttling.py
│   ├── test_state_service.py                        # 状态服务测试
│   ├── test_shutdown_scenarios.py                   # 关闭场景测试
│   ├── test_p0_safety_hardening.py                  # 安全加固测试
│   ├── test_safe_stop_semantics.py                  # 停止语义测试
│   └── test_bridge_runtime.py                       # Bridge 运行时测试
│
├── docs/                        # 项目文档（35 篇）
│   ├── API_REFERENCE.md
│   ├── RUNTIME_CONFIGURATION.md
│   ├── DOCUMENTATION_GUIDE.md
│   ├── PROJECT_OPTIMIZATION_TODOLIST.md
│   ├── CODE_QUALITY_REPORT.md
│   ├── DEPLOYMENT_VERIFICATION.md
│   ├── ROS_BRIDGE_MIN_DEPLOYMENT.md
│   ├── UBUNTU18_ROS_FULLCHAIN_TODOLIST.md
│   └── ... (各类报告、指南)
│
├── analysis/                    # 代码质量分析脚本
│   ├── analyze_pylint.py
│   ├── analyze_quality.py
│   ├── analyze_radon.py
│   └── architecture_advantage_report.py
│
├── tools/                       # 实用工具脚本
│   ├── query_sensor_graph.py
│   ├── shutdown_sensor_node.py
│   └── start_vm_ros_record_chain.sh
│
├── ros_dummy/                   # ROS 仿真传感器包
│   └── simplecar_dummy_sensors/
│
└── ros_bridge_py2/              # Python 2 ROS bridge（遗留）
    └── gimbal_lift_bridge/
```

---

## 构建与运行

### 环境准备

```bash
# Python 虚拟环境
python -m venv venv
source venv/bin/activate   # Linux/macOS
# venv\Scripts\activate    # Windows
pip install -r requirements.txt

# 前端依赖
cd web_frontend
npm install
```

### 启动方式

**方式 1：前后端分离开发（推荐开发时）**

```bash
# 终端 1 — 后端
cd web_backend && python run.py

# 终端 2 — 前端
cd web_frontend && npm run dev
```

浏览器访问 `http://localhost:8000`

**方式 2：前端构建后只跑后端（生产/答辩）**

```bash
cd web_frontend && npm run build
cd ../web_backend && python run.py
```

**方式 3：Linux 生产启动（带 ROS 环境）**

```bash
# start.sh 会自动 source ROS setup、conda activate、设置环境变量
./start.sh
```

### 验证命令

```bash
# 后端测试
python -m pytest tests -q

# 前端类型检查
cd web_frontend && npm run type-check

# 前端构建
cd web_frontend && npm run build

# 前端 lint
cd web_frontend && npm run lint

# 前端格式检查
cd web_frontend && npm run format:check

# 前端质量报告
cd web_frontend && npm run quality:report
```

---

## 环境变量

| 变量 | 作用 | 默认值 |
|---|---|---|
| `SIMPLECAR_HARDWARE_MODE` | 硬件运行策略 | Windows/macOS → `simulation`，Linux → `auto` |
| `SIMPLECAR_AUTH_TOKEN` | HTTP/WS Bearer Token | 未设置时关闭鉴权；`real-strict` 下必填 |
| `SIMPLECAR_ALLOWED_ORIGINS` | CORS 白名单（逗号分隔） | 内置本机开发地址 |
| `SIMPLECAR_SENSOR_PROFILE` | 传感器配置档位 | `real` |
| `SIMPLECAR_SENSOR_WORKSPACE` | 传感器工作区 | `/home/nvidia/Documents/camera/src` |
| `SIMPLECAR_SENSOR_BAG_PATH` | rosbag/kitti 数据目录 | `/home/nvidia/Documents/camera/kitti_data` |
| `SIMPLECAR_SENSOR_ROS_PATH` | ROS setup 脚本路径 | `/opt/ros/melodic/setup.bash` |
| `SIMPLECAR_RECORD_BRIDGE_ENABLED` | 是否启用 ROS bridge 录制 | `0` |
| `SIMPLECAR_PY2_EXECUTABLE` | Python 2 解释器路径 | `python2.7` |
| `SIMPLECAR_RECORD_BRIDGE_HZ` | Bridge 发布频率 | `50` |

**硬件模式说明：**
- `simulation` — 始终仿真，适合无硬件开发
- `auto` — Windows/macOS 自动仿真；Linux 优先真实硬件，允许回退
- `real-strict` — 禁止仿真兜底，必须配置 `SIMPLECAR_AUTH_TOKEN`

---

## API 速查

### HTTP 端点

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/auth/status` | 鉴权状态 |
| GET | `/api/state` | 全系统状态快照 |
| POST | `/api/emergency_stop` | 紧急停止 |
| GET | `/api/sequences` | 列出序列文件 |
| GET | `/api/sequence?file=...` | 获取单个序列 |
| POST | `/api/sequences/save` | 保存序列 |
| GET | `/api/sensors/status` | 传感器状态 |
| POST | `/api/sensors/start` | 启动传感器 |
| POST | `/api/sensors/stop` | 停止传感器 |
| POST | `/api/sensors/record` | 开始录制 |
| POST | `/api/sensors/stop_record` | 停止录制 |
| POST | `/api/sensors/replay` | 开始回放 |
| POST | `/api/sensors/stop_replay` | 停止回放 |
| POST | `/api/sensors/kill_all` | 强制终止全部 |
| GET | `/api/recordings/folders` | 录制文件夹列表 |
| GET | `/api/recordings/folder/{name}` | 文件夹内容 |
| GET | `/api/log-stream` | 实时日志历史（分页） |
| GET | `/api/logs` | 日志文件列表 |
| GET | `/api/logs/{path}` | 日志文件内容 |
| GET | `/api/network` | 网络接口信息 |

### WebSocket 端点

| 路径 | 说明 |
|---|---|
| `/ws` | 主控制通道 |
| `/ws/logs` | 实时日志流 |

### WebSocket 命令

- **云台**：`gimbal.set_pos`, `gimbal.set_multi`, `gimbal.home`, `gimbal.stop`, `gimbal.enable`, `gimbal.disable`, `gimbal.recover`
- **升降**：`lift.move_to`, `lift.home`, `lift.stop`, `lift.enable`, `lift.disable`, `lift.recover`
- **底盘**：`chassis.move`, `chassis.stop`, `chassis.reset_odometry`
- **序列**：`sequence.run`, `sequence.status`, `sequence.stop`
- **传感器**：`sensor.start`, `sensor.stop`, `sensor.record`, `sensor.stop_record`, `sensor.replay`, `sensor.stop_replay`, `sensor.kill_all`, `sensor.status`, `sensor.subscribe`
- **全局**：`hardware.status`, `enable_all`, `disable_all`, `get_enabled_status`, `get_state`, `emergency_stop`

---

## 开发约定

### Python

- **命名**：类 PascalCase，函数/方法 snake_case，常量 UPPER_SNAKE_CASE，私有方法前导下划线
- **类型提示**：函数参数和返回值使用类型提示
- **单例模式**：每个硬件模块使用 `HardwareSingleton` 基类（`base.py`），双重检查锁定
- **日志**：使用 `BaseDummyLog` 或自定义 Logger，支持 ANSI 彩色输出
- **日志限流**：`RepeatedLogLimiter` 用于抑制重复日志，`throttle_error_log` 用于错误日志限流
- **CAN 工具**：复用 `can_utils.py` 中的 `bring_up_can_interface` / `init_can_with_fallback` / `send_can_frame`
- **仿真优先**：每个设备模块必须支持 `simulation=True` 参数，Windows/macOS 默认仿真
- **测试**：使用 pytest，配置在 `pytest.ini`，`pythonpath = .`

### 前端

- **组件**：所有 Vue 组件使用 `<script setup lang="ts">`
- **状态管理**：Pinia Composition API 风格（`defineStore` + refs/computed），支持 `pinia-plugin-persistedstate` 持久化
- **路径别名**：`@/` 映射到 `src/`
- **样式**：SCSS，变量在 `styles/variables.scss`，混入在 `styles/mixins.scss` 和 `styles/mixins-v2.scss`
- **WebSocket**：客户端单例在 `utils/websocket.ts`
- **类型**：集中定义在 `types/index.ts`
- **UI 组件**：`components/ui/` 下有 AttitudeBall（Three.js 3D 姿态球）、Badge、Button、Card、Icon、PageHeader、ToastContainer
- **组合式函数**：`composables/` 下有 `useCommandLifecycle`、`useLocalStorage`、`useSensorStatusSync`
- **路由**：8 条路由，全部懒加载

### 代码组织

- 每个硬件模块遵循：`__init__.py`（单例导出）→ `controller.py`（控制逻辑）→ `config.py`（配置）→ `enums.py`（枚举）
- 服务层在 `web_backend/app/services/`，负责状态聚合、广播、序列执行等
- 前端页面在 `web_frontend/src/views/`，8 个视图对应 8 条路由
- Vite 构建输出到 `web_backend/app/static/`，后端直接托管静态文件（SPA 模式）

---

## 测试

| 类型 | 文件 | 运行方式 |
|---|---|---|
| 单元测试 (pytest) | `tests/test_damiao.py`, `test_lift.py`, `test_ros_query.py`, `test_sensor_*.py`, `test_sequence_*.py` 等 | `pytest tests/test_xxx.py` |
| 集成测试 | `tests/test_chassis_simple.py`, `test_complex_motion.py`, `test_damiao_lift.py`, `test_openloop_orchestrator.py` | `python tests/test_xxx.py` |
| 全部测试 | — | `python -m pytest tests -q` |

当前验证状态（2026-05-07）：`265 passed`

---

## CAN 总线配置

| 接口 | 子系统 | 波特率 | 用途 |
|---|---|---|---|
| `can1` | 升降系统 | 250,000 | 升降台 SDO 协议控制 |
| `can2` | 车辆控制 | 500,000 | 底盘运动命令 |
| `can3` | 云台电机 | 250,000 | Yaw/Pitch/Roll 伺服控制 |

---

## ROS Bridge / KITTI 录制

Linux + ROS Melodic 环境下的桥接链路：

- `sensor.start()` → 启动 ROS 传感器图 + gimbal/lift bridge 发布
- `sensor.record()` → 启动 `kitti_recorder`，写 `rosbag/` 和 `simplecar_pose/`
- Windows / macOS 保持仿真，不启用 Linux ROS 录制链

部署说明见 `ROS_BRIDGE_DEPLOYMENT.md` 和 `docs/ROS_BRIDGE_MIN_DEPLOYMENT.md`。

---

## 推荐阅读顺序

1. `README.md` — 项目概览与启动方式
2. `AGENTS.md` — AI 代理知识库（详细架构、API、代码风格）
3. `SIMPLECAR_DEVELOPMENT_SKILL.md` — 接手开发必读（方法论、入口、避坑）
4. `ROS_BRIDGE_DEPLOYMENT.md` — ROS bridge 部署说明
5. `docs/RUNTIME_CONFIGURATION.md` — 运行配置与环境变量
6. `docs/API_REFERENCE.md` — API 参考
7. `docs/PROJECT_OPTIMIZATION_TODOLIST.md` — 优化路线图

---

## 关键入口文件速查

| 入口 | 文件路径 |
|---|---|
| 进程启动 | `main.py` |
| 后端入口 | `web_backend/run.py` |
| FastAPI 装配 | `web_backend/app/main.py` |
| 鉴权 | `web_backend/app/core/auth.py` |
| 硬件管理 | `web_backend/app/core/hardware.py` |
| 运行模式策略 | `web_backend/app/core/hardware_mode.py` |
| HTTP 路由 | `web_backend/app/api/http.py` |
| WebSocket 入口 | `web_backend/app/api/websocket.py` |
| WebSocket 命令注册 | `web_backend/app/api/websocket_commands.py` |
| WebSocket Payload 校验 | `web_backend/app/api/websocket_payloads.py` |
| 底盘控制器 | `chassis/controller.py` |
| 云台控制器 | `damiao/controller.py` |
| 升降控制器 | `lift/controller.py` |
| 传感器运行时 | `sensor/core.py` |
| 传感器工厂 | `sensor/factory.py` |
| ROS 查询 | `sensor/ros_query.py` |
| Bridge 运行时 | `sensor/bridge_runtime.py` |
| 序列编排器 | `orchestrator/core.py` |
| 日志核心 | `log/core.py` |
| CAN 工具 | `can_utils.py` |
| 共享基类 | `base.py` |
| 前端根组件 | `web_frontend/src/App.vue` |
| 前端路由 | `web_frontend/src/router/index.ts` |
| 前端类型定义 | `web_frontend/src/types/index.ts` |
| WebSocket 客户端 | `web_frontend/src/utils/websocket.ts` |

---

## 注意事项

- **不要把旧报告当当前事实**：`docs/` 下部分文档是历史快照，验证状态以本文档和 README 为准
- **仿真模式是一等公民**：不要把仿真做成另一套系统，必须与真实模式共享主线架构
- **控制流和状态流必须分离**：前端只能通过后端控硬件，不能直接访问设备层
- **monkeypatch 兼容**：WebSocket 相关测试依赖对 `ws_api.manager` 和 `ws_api.hardware` 的 monkeypatch 访问方式
- **前端构建输出**：`npm run build` 输出到 `web_backend/app/static/`，后端直接托管静态文件（SPA 回退）
- **Node 版本要求**：`>=16.20.0`（见 `package.json` engines 字段）
- **Vite 开发代理**：开发模式下 `/api` 和 `/ws` 自动代理到 `localhost:8000`
- **sub-AGENTS.md**：`sensor/AGENTS.md` 和 `web_frontend/src/views/AGENTS.md` 包含子模块专属约定，工作在这些目录时优先参考
