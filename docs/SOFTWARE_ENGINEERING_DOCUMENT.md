# SimpleCar 数据采集车辆控制系统 —— 软件工程文档

> **文档版本**: 2.0 | **日期**: 2026-06-04 | **状态**: 正式发布
>
> **项目名称**: SimpleCar — 机场跑道场景嵌入式采集软件 (Data Collection Vehicle Control System for Airport Runway Scenes)
>
> **运行平台**: NVIDIA Jetson AGX Xavier (ARM64 Linux) / Ubuntu 18.04+ / Windows 10+ (仿真模式)
>
> **技术栈**: Python 3.10+ (核心控制) | TypeScript + Vue.js 3 + Pinia (Web 前端) | CAN Bus (硬件通信) | FastAPI + WebSocket + uvicorn (服务端) | ROS Melodic (传感器中间件)
>
> **代码规模**: 55 个 Python 源文件, 9,523 行 | 334+ pytest 测试用例 | 8 个前端视图, 6 个 Pinia Store | 20 HTTP 路由, 32 WebSocket 命令

---

## 目录

1. [项目概述](#1-项目概述)
2. [问题驱动的软件再工程](#2-问题驱动的软件再工程)
3. [需求分析](#3-需求分析)
4. [系统架构设计](#4-系统架构设计)
5. [模块详细设计](#5-模块详细设计)
6. [接口规范](#6-接口规范)
7. [数据设计](#7-数据设计)
8. [非功能性需求与质量属性](#8-非功能性需求与质量属性)
9. [测试策略与质量保证](#9-测试策略与质量保证)
10. [实验验证与系统评估](#10-实验验证与系统评估)
11. [部署与运维](#11-部署与运维)
12. [安全设计](#12-安全设计)
13. [设计经验与教训](#13-设计经验与教训)
14. [技术债务与演进路线](#14-技术债务与演进路线)
15. [附录](#15-附录)

---

## 1. 项目概述

### 1.1 项目背景

SimpleCar 是一套运行于 NVIDIA Jetson AGX Xavier 嵌入式计算平台上的**数据采集车辆控制系统**。系统通过三路 CAN 总线控制移动车辆平台的**三轴云台 (Gimbal)**、**垂直升降机构 (Lift)** 和**运动底盘 (Chassis)**，构成六自由度运动控制体系，同时集成五类多模态传感器——ZED2 双目相机、Livox HAP 激光雷达、L640 红外相机、WIS2000 组合惯导和 GPS——实现机场跑道场景数据的自动化同步采集。

本项目选题来源于实验室专项项目——**基于多源融合自主起降的视觉监视技术研究**。实验室已拥有一台集成了多源传感器与六自由度运动控制系统的数据采集车，但其车载嵌入式软件存在一系列结构性缺陷：工程结构混乱、日志系统缺失、传感器同步采集不可靠、电机偶发失控、不具备远程遥控功能。本文设计与开发的软件系统填补了这一关键缺口，使现有硬件平台能够稳定高效地服务于智能飞行算法的数据采集需求。

该系统设计的核心挑战在于：**在嵌入式资源受限环境中，实现硬件依赖的彻底解耦，同时不牺牲实时控制性能**——这一矛盾贯穿全部设计决策。

### 1.2 项目目标与创新点

1. **统一的硬件抽象接口**: 为三大电机系统（云台、升降、底盘）和五类传感器设计统一的四文件包结构，将 CAN 帧组装、总线管理和协议差异封装在模块内部，对外暴露语义化 API。
2. **基于策略模式的同构仿真架构**: 仿真与真实模式共享同一类实例和 API，平台差异集中封装在约 60 行策略模块中，控制代码在 Windows 仿真环境完成全部逻辑编写与验证后，无须修改即可部署至 Linux 工控机。
3. **前后端分离的 Web 远程控制**: 基于 FastAPI + WebSocket 双通道设计，操作人员通过标准浏览器即可在安全距离外操控采集车，从架构层面强制落实关注点分离。
4. **分级可观测性日志系统**: "会话—模块—类型"三级目录架构，磁盘持久化、控制台 ANSI 彩色输出和 WebSocket 实时广播三向分流。
5. **JSON 时间线序列化自动采集引擎**: 操作人员预设各时刻目标状态，引擎按时间顺序自动执行，每个序列点实施独立超时保护。

### 1.3 关键指标

| 指标 | 数值 | 说明 |
|------|------|------|
| Python 源码文件 | 55 | 核心控制与后端模块 |
| 总代码行数 (Python) | 9,523 | 含传感器仿真节点 |
| 平均文件行数 | 173.1 | 旧架构 807.6 行, 降幅 79% |
| 最大文件行数 | 714 (orchestrator/core.py) | 旧架构 2,352 行, 降幅 70% |
| pytest 测试用例 | 367 个静态函数, 377 passed | 旧架构仅 19 个 |
| WebSocket 命令 | 32 | 涵盖全部控制面 |
| HTTP API 路由 | 20 | RESTful 接口 |
| 状态广播频率 | 20 Hz | 50ms 间隔实时推送 |
| Pylint 评分 | 9.28/10 | 旧架构 7.23, 提升 2.05 |
| 圈复杂度平均 | 2.80 (A级) | 旧架构 3.66, 降幅 23.5% |
| 可维护性指数 (MI) | 66.09 | 旧架构 33.71, 提升 96% |
| 类型标注覆盖率 | 68.5% | 旧架构 28.7% |
| 云台控制稳态误差 | ≤0.06° | 实机测量 (Yaw 轴, 15° 行程) |
| 控制指令端到端延迟 | ~8 ms | WiFi 局域网环境, 满足 100ms 实时性指标 |
| 仿真开发占比 | 90% | 90% 编码调试在仿真环境完成, 真实硬件仅用于最终集成确认 |

### 1.4 术语定义

| 术语 | 定义 |
|------|------|
| CAN Bus | Controller Area Network, 车辆内部设备通信总线, 本项目使用三路独立 CAN 通道 |
| SocketCAN | Linux 内核 CAN 子系统, 提供网络设备风格的 CAN 接口 |
| 云台 (Gimbal) | 达妙三轴电动姿态调节机构 (Yaw/Pitch/Roll, ±30°), 控制传感器指向 |
| 升降 (Lift) | 风得垂直高度调节执行器 (0–1000mm), 控制传感器安装高度 |
| 底盘 (Chassis) | 车辆运动平台 (P/R/N/D 档, 0–2.0 m/s, ±32° 转向), 控制行进姿态 |
| 同构仿真 | 仿真与真实模式共享同一类实例和 API, 上层代码无法也无须区分当前运行模式 |
| 策略模式 | 将硬件模式判定逻辑集中封装, 通过不可变 dataclass 返回策略参数 |
| 序列 (Sequence) | JSON 格式定义的时间线编排自动化采集任务 |
| 四文件包结构 | 每个硬件模块遵循 `__init__.py` + `controller.py` + `config.py` + `enums.py` 的统一组织方式 |
| 双重检查锁定 | 线程安全单例模式: 外层检查避免锁竞争, 内层检查保证唯一实例 |
| 哑元 (Dummy) | 仿真环境下替代真实硬件的虚拟实现, 遵循与真实实现相同的接口契约 |

---

## 2. 问题驱动的软件再工程

### 2.1 既有软件结构性缺陷分析

实验室既有数据采集车虽然在硬件层面已集成了多源传感器与六自由度运动控制系统, 但其车载嵌入式软件在多次实际采集任务中暴露出一系列问题。经静态分析 (Pylint/Flake8/Radon) 和人工审查, 既有代码暴露了五类结构性缺陷:

**缺陷 1: 目录结构扁平。** 硬件驱动、业务逻辑、GUI 渲染、测试脚本全部平铺于同一目录, 缺少层级组织和明确的程序入口。7 个 Python 文件之间无任何包结构, 所有模块通过直接 import 相互引用, 形成隐式的全连接依赖图。

**缺陷 2: 巨型单体文件, 职责过载。** `remoteCtl.py` 长达 2,352 行, 混杂了 PyQt6 GUI 渲染、CAN 总线配置、电机控制逻辑、传感器数据读取和采集任务调度——表现层、业务层和硬件控制层被压缩在同一文件内。该文件的 `init_ui` 函数长达 943 行, 圈复杂度 E(37), 任何修改都可能引发不可预知的连锁反应。

**缺陷 3: 代码重复, 信息密度低。** CAN 总线初始化、参数配置和状态查询等公共逻辑在 `vehicleCtl.py`、`damiao.py`、`upDown.py` 中反复出现。每次下发控制指令前都重复执行底层总线准备 (导入 can 库、创建 Bus 实例、配置通道和波特率), 约 5 行模板代码中与业务意图直接相关的仅最后一行。日志输出以零散的 `print()` 散布各处, 无统一接口和格式。

**缺陷 4: 并发与资源管理不安全。** 共享 CAN 总线资源未加锁保护; 异常处理大量使用裸 `except Exception` 吞没堆栈追踪; 线程启动后未设 `join()` 超时; 传感器通过 `subprocess` 启动后不保存进程引用; 同一 CAN 总线接口在多处被独立实例化, 未实施单例保护。CAN 总线连接的创建和销毁完全依赖 Python GC, 异常退出时 GC 可能不执行, 导致 CAN 物理连接残留, 电机在程序退出前未收到失能指令, 存在失控风险。

**缺陷 5: 缺乏类型安全与结构化日志。** 无类型注释, 配置数据硬编码为全局变量。日志系统虽名为 `logging_system.py`, 实际仅对 `print()` 进行简单包装——无磁盘持久化、无时间戳和错误等级、无远程访问能力, 系统运行状态无从记录和追溯。

### 2.2 既有软件静态分析量化

| 指标 | 数值 | 反映的问题 |
|------|------|-----------|
| Pylint 综合评分 | 7.23/10 | 大量重构项和警告, 规范性不足 |
| PEP 8 违规数 | 853 | 编码风格严重偏离社区标准 |
| 平均圈复杂度 | 3.66 | 分支逻辑偏多, 增加测试难度 |
| 复杂度 D/E/F 块 | 5 个 | 存在难以测试和维护的代码块 |
| 可维护性指数 (MI) | 33.71 | 处于低可维护性区间 (<40) |
| 文件数量 | 7 | 功能高度集中, 无模块划分 |
| 最大文件行数 | 2,352 | 单文件混杂 GUI、控制与通信 |
| 平均每文件行数 | 807.6 | 粒度过粗, 远超可维护阈值 |
| 测试文件数 | 9 | 测试覆盖不足 |
| 静态测试函数数 | 19 | 自动化测试近乎空白 |

### 2.3 日志机制的结构性缺陷

| 维度 | 既有软件现状 | 缺失的后果 |
|------|-------------|-----------|
| 输出目标 | 仅终端 stdout, 无磁盘持久化 | 崩溃后信息不可恢复, 无故障复盘能力 |
| 分级分类 | 全部以 `print()` 平等输出 | 无法按模块/严重程度过滤, 故障定位靠猜测 |
| 远程访问 | 必须在工控机终端前查看 | 离开实验室后系统状态完全不可知 |

### 2.4 重设计决策依据

上述分析汇总起来指向同一个判断: 既有软件的问题不是个别功能缺失或某几处代码错误, 而是**架构层面的结构性缺陷**。渐进式重构 (在不改变外部行为的前提下逐步改善内部结构) 并非可行选项: 既有架构中各模块的职责边界已完全模糊, 任何局部修改都可能通过隐式的共享状态传播到全系统。选择全面重写, 是为了从架构层面重新确立关注点分离、依赖倒置和逐层解耦这些基础性约束——它们无法通过局部修补来事后追加。

问题—需求—设计—验证追踪矩阵详见附录 A。

---

## 3. 需求分析

### 3.1 功能需求

#### 3.1.1 运动控制 (FR-MC-001 ~ FR-MC-008)

| ID | 需求描述 | 优先级 |
|----|----------|--------|
| FR-MC-001 | 云台三轴 (Yaw/Pitch/Roll) 独立位置控制, 角度范围 ±30° | P0 |
| FR-MC-002 | 云台多轴同步位置设定, 支持可配置运动速度 | P0 |
| FR-MC-003 | 升降高度控制, 范围 0–1000mm, 支持绝对位置移动和速度设定 | P0 |
| FR-MC-004 | 底盘运动控制 (P/R/N/D 档位), 速度 0.0–2.0 m/s, 转向 ±32° | P0 |
| FR-MC-005 | 各电机独立使能/失能操作, 支持热重启 (失能后重新使能并重建通信) | P0 |
| FR-MC-006 | 三个子系统急停操作, 独立于正常控制链路的无锁路径 | P0 |
| FR-MC-007 | 底盘实时反馈档位/速度/转向/电池电压/电池 SOC/里程计 (x, y, θ) | P0 |
| FR-MC-008 | CAN 通信中断后自动检测并恢复, 恢复后重建使能状态和目标位置 | P1 |

#### 3.1.2 远程访问与安全 (FR-RA-001 ~ FR-RA-005)

| ID | 需求描述 | 优先级 |
|----|----------|--------|
| FR-RA-001 | 通过标准浏览器完成全部控制操作, 适配 PC、平板和手机三种屏幕尺寸 | P0 |
| FR-RA-002 | Web 界面实时显示六自由度运动状态 (20Hz 刷新), 含 3D 姿态球可视化 | P0 |
| FR-RA-003 | 可选的 Bearer Token 访问认证, 同时保护 HTTP API 和 WebSocket 连接 | P1 |
| FR-RA-004 | real-strict 模式下强制要求配置认证 Token, 启动时即检查 | P1 |
| FR-RA-005 | Token 比对应使用 `hmac.compare_digest` 常量时间比较, 防止时序攻击 | P2 |

#### 3.1.3 数据采集与管理 (FR-DA-001 ~ FR-DA-007)

| ID | 需求描述 | 优先级 |
|----|----------|--------|
| FR-DA-001 | 五类传感器统一启停与同步采集 (ZED2/Livox HAP/L640/WIS2000/GPS) | P0 |
| FR-DA-002 | 传感器数据按 KITTI 标准格式存储 (含各传感器独立子目录和时间戳命名) | P1 |
| FR-DA-003 | 基于 JSON 时间线的序列化自动采集, 每序列点独立超时保护 | P0 |
| FR-DA-004 | 序列执行过程中实时推送进度状态 (当前点/总点数/目标值/实际值) | P0 |
| FR-DA-005 | 序列文件结构化校验 (时间单调、数值范围、方向枚举) | P1 |
| FR-DA-006 | 同一时刻仅允许一个序列执行 (互斥保护) | P1 |
| FR-DA-007 | 传感器录制文件浏览和管理接口 | P2 |

### 3.2 非功能需求

参照 ISO/IEC 25010 系统与软件质量模型, 结合既有软件的短板, 新软件的非功能需求聚焦于六个维度:

| ID | 类别 | 需求描述 | 量化指标 |
|----|------|----------|----------|
| NFR-TT-001 | 可测试性 | 每个硬件模块在仿真模式下即可执行全量自动化测试, 仿真与真实模式 API 完全一致 | 100% 模块仿真可测 |
| NFR-OB-001 | 可观测性 | 分级 (DEBUG~CRITICAL)、分类 (业务日志/状态数据/传感器数据/CAN 帧)、持久化的日志能力 | 四类日志 + 三向输出 |
| NFR-MT-001 | 可维护性 | 单文件原则上控制在 500 行左右, 各硬件模块遵循统一的四文件包结构, 模块间无循环依赖 | Pylint ≥9.0 |
| NFR-RM-001 | 远程可访问性 | 前后端通过 HTTP/WebSocket 通信, 可部署于不同物理节点, 所有功能通过浏览器访问 | 桌面 + 移动端适配 |
| NFR-CP-001 | 跨平台可移植性 | 源代码同时兼容 Windows (开发与仿真) 和 Linux (工控机部署), 平台差异由系统运行时自动适配 | 零代码修改即可迁移 |
| NFR-RT-001 | 实时性 | 控制指令端到端延迟 ≤100ms, 状态广播周期 50ms (20Hz) | 实测 ~8ms (WiFi LAN) |

---

## 4. 系统架构设计

### 4.1 四层分层架构

SimpleCar 采用**表现层—服务层—控制层—硬件层**的四层分层架构, 各层之间通过明确的接口边界实现职责分离。这一分层是本文的核心架构决策, 直接回应了既有软件"GUI 渲染、CAN 通信和电机控制逻辑混杂在单一文件内"的根本缺陷。

```
┌─────────────────────────────────────────────────────────────────┐
│                     表现层 (Presentation)                        │
│   Vue.js 3 + Pinia + TypeScript + Vite                          │
│   8 个视图页面, 6 个 Pinia Store, 自建 UI 组件库                  │
│   3D 姿态球 (Three.js) + 实时遥测 (20Hz WebSocket)               │
├─────────────────────────────────────────────────────────────────┤
│                     HTTP / WebSocket 接入层                       │
│   FastAPI + uvicorn (端口 8000)                                  │
│   HTTP REST: 20 个路由 (资源访问)                                 │
│   WebSocket: /ws (32 条实时命令), /ws/logs (日志流)               │
│   Bearer Token 认证中间件 + CORS 策略                            │
├─────────────────────────────────────────────────────────────────┤
│                      服务层 (Services)                            │
│   HardwareManager (硬件门面 + run_in_executor 线程池桥接)          │
│   CallbackBroadcastService[T] (泛型广播基类, 异常隔离)            │
│   BroadcastService / SensorBroadcastService /                    │
│   StateService / SequenceService / LogService /                   │
│   WebSocketService / SensorControlService                        │
├─────────────────────────────────────────────────────────────────┤
│                      硬件控制层 (Hardware Control)                │
│   ┌──────────┐  ┌──────────┐  ┌──────────┐                      │
│   │ chassis/ │  │ damiao/  │  │  lift/   │   四文件包结构        │
│   │ (底盘)   │  │ (云台)   │  │ (升降)   │   __init__/controller  │
│   │ CAN2     │  │ CAN3     │  │ CAN1     │   /config/enums       │
│   └──────────┘  └──────────┘  └──────────┘                      │
│   ┌──────────────┐  ┌──────────────────┐                        │
│   │ orchestrator/│  │    sensor/       │  序列引擎 + 传感器管理   │
│   │ (时间线编排) │  │ (进程管理框架)   │                        │
│   └──────────────┘  └──────────────────┘                        │
├─────────────────────────────────────────────────────────────────┤
│                      共享基础设施层                               │
│   base.py (HardwareSingleton 泛型单例 + BaseDummyLog)            │
│   can_utils.py (CAN 初始化/回退/帧发送/错误频率限制)              │
│   hardware_mode.py (策略模式三态判定, ~60 行)                    │
│   log/ (ANSI 日志系统, ModuleInterface 工厂)                      │
└─────────────────────────────────────────────────────────────────┘
```

### 4.2 架构设计原则

1. **关注点分离与逐层解耦**: 每层仅依赖其直接下层, 通过接口而非实现通信。表现层不包含硬件控制逻辑, 控制层不包含界面渲染代码——这一约束从架构层面强制实施。

2. **依赖倒置与依赖注入**: WebSocket 命令处理器通过 `register_default_commands()` 接收 `hardware_getter`、`manager_getter`、`send_message` 等可调用对象, 不直接导入硬件或连接管理器。日志系统通过构造函数参数或 `set_logger()` 方法注入, 硬件模块不直接实例化日志器。

3. **泛型基础设施复用**: `base.py` 提供 `HardwareSingleton` 泛型单例基类和 `BaseDummyLog` ANSI 日志回退实现, 消除三个硬件模块约 140 行重复样板代码。`can_utils.py` 统一 CAN 总线初始化、帧发送和错误频率限制。

4. **边界处验证 (Validate at Boundaries)**: WebSocket 命令的 payload 在入口处通过 `websocket_payloads.py` 的共享验证函数完成类型和范围校验。序列文件在上传和执行前均经过 `sequence_validation.py` 的结构化校验。

5. **异常隔离与韧性 (Resilience)**: 服务层的 `CallbackBroadcastService[T]` 泛型基类对每个回调独立进行异常捕获, 单个回调失败不影响其他订阅者和广播循环。34 处锁/串行化调用, 40 处超时标记, 128 处异常处理器, 裸 except 已清零。

6. **渐进式抽象**: 遵循"自顶向下定义接口契约, 自底向上根据实际需求渐进式引入抽象"的混合式开发流程, 在"过度设计"与"无设计"之间寻找平衡点——这一原则的建立源于初版方案的失败教训 (详见第 13 章)。

### 4.3 CAN 总线拓扑与通信协议

```
┌──────────────────┐   CAN1 (250kbps, CANopen SDO)   ┌──────────────────┐
│ Jetson AGX Xavier │─────────────────────────────────│  风得升降执行器   │
│  (工控机)         │  ID: 0x601(TX)/0x581(RX)       │                  │
│                  │                                  └──────────────────┘
│                  │   CAN2 (500kbps, 自主周期广播)    ┌──────────────────┐
│                  │─────────────────────────────────│  底盘控制器       │
│                  │  控制: 0x98C4D2D0 (扩展帧)       │  (速度/转向/档位) │
│                  │  反馈: 0x18C4xxxx (周期广播)      │                  │
│                  │                                  └──────────────────┘
│                  │   CAN3 (250kbps, 查询-响应)        ┌──────────────────┐
│                  │─────────────────────────────────│  达妙三轴云台     │
│                  │  查询: 0x7FF (广播, 命令 0xCC)    │  Yaw: 0x001/0x701│
│                  │  控制: 0x001-0x003 (三轴独立)      │  Pitch:0x002/702 │
│                  │  反馈: 0x701-0x703 (状态诱骗)      │  Roll: 0x003/703 │
└──────────────────┘                                  └──────────────────┘
```

三个子系统的 CAN 通信协议存在本质差异:

| 子系统 | CAN 通道 | 波特率 | 通信协议 | 特点 |
|--------|---------|--------|----------|------|
| 升降 | CAN1 | 250kbps | CANopen SDO | SDO 发送/接收 (0x601/0x581), 位置/速度/使能控制 |
| 底盘 | CAN2 | 500kbps | 自主周期广播 | 扩展帧 0x98C4D2D0 控制命令 (含 Alive 计数与校验和); 电池/轮速通过 0x18C4xxxx 周期广播, 主机被动监听 |
| 云台 | CAN3 | 250kbps | 查询-响应 | 通过广播 ID 0x7FF (命令字节 0xCC) 主动查询, 各轴在 0x701-0x703 返回位置/速度/力矩数据 (状态诱骗机制) |

### 4.4 基于策略模式的同构仿真架构

#### 4.4.1 设计动机

既有软件的开发-调试-部署循环完全依赖单一 Linux 工控机——任何代码修改的验证都要求物理连接全部硬件, 开发者每修改一行代码, 必须经过 SCP 传输至工控机、物理连接 CAN 总线和传感器、启动全部 ROS 节点和硬件驱动后, 才能执行一次验证。单次调试周期的有效编码时间占比不足 20%, 其余时间消耗在环境准备和故障恢复上。陈定君等将此问题归结为嵌入式软件开发的"环境侵蚀"效应——开发行为本身持续劣化生产环境, 形成恶性循环。

"同构仿真"架构的核心思想是: 仿真与真实模式向上层业务暴露**完全一致的调用接口**, 上层代码无法也无须区分当前运行模式——两项关键设计决策使这一目标得以实现。

#### 4.4.2 三要素设计

**要素 1: 平台差异集中封装。** 由 `hardware_mode.py` 模块 (约 60 行) 实现三态策略:

```
SIMPLECAR_HARDWARE_MODE 环境变量
    │
    ├─ "simulation" ──► force_simulation=True,  auto_sim_fallback=True
    │                    (Windows/macOS 默认)
    │
    ├─ "auto"        ──► force_simulation=False, auto_sim_fallback=True
    │                    (Linux 默认, CAN 失败自动回退仿真)
    │
    └─ "real-strict" ──► force_simulation=False, auto_sim_fallback=False
                         (禁用仿真, 严格要求硬件就绪, 必须配置 Token)
```

策略模式返回不可变 dataclass `HardwareModePolicy`, 包含 `force_simulation` 和 `auto_sim_fallback` 两个布尔标志。所有硬件控制器仅依赖这两个标志决定行为, 不执行任何平台分支判断——平台差异被集中封装在该策略模块中, 而非散布在数千行控制代码里。

**要素 2: 统一类架构 (同构性的核心保证)。** 传统仿真方案通常采用双类隔离架构——`SimulatedMotor` 和 `RealMotor` 各自独立实现, 两套代码分别维护。本软件采用**统一类架构**: 仿真与真实共享同一类实例、同一组状态变量、同一套 API, 唯差异在于 `self.simulation` 布尔标志——为真时 CAN 帧序列化为日志、状态由内置模型推演; 为假时 CAN 帧通过 socketcan 发送至物理总线。两种模式下状态存储、操作接口和限幅校验完全共享, 差异仅在底层执行语义。这意味着开发者在仿真模式下测试通过的每一条 API 路径, 在真实模式下具有完全相同的控制流——唯一变化的仅是最底层 CAN 帧的发送目标 (日志文件或物理总线)。

**要素 3: 内置轻量运动学模型。** 底盘仿真以 Δt=10ms 步长运行开环速度预设, 位置采用航位推算更新; 云台和升降以恒定速度逐步逼近目标。仿真模型为刚体运动假设下的简化推演, 目的在于部署前验证控制逻辑的正确性和边界条件 (超速检测、越界保护、序列超时告警), 而非追求物理仿真的高保真度。

```
底盘航位推算 (仿真步长 Δt=10ms):
  x(t+Δt) = x(t) + v(t) · cos(θ(t)) · Δt
  y(t+Δt) = y(t) + v(t) · sin(θ(t)) · Δt
```

#### 4.4.3 对开发流程的革命性改变

基于同构仿真架构, 开发流程从既有架构的"编辑—部署—崩溃—重启"循环重构为 **Windows 编写 → 仿真验证 → 工控机直接部署**的单向线性流动。

在本项目实践中, 上机调试真实硬件的时长仅占总开发时长的 **10%**——即 90% 的编码、调试和逻辑验证工作在仿真环境中完成, 真实硬件仅用于最终集成确认。这一比例与既有架构"80% 时间消耗在环境准备和故障恢复上"形成鲜明对照。

该架构的开发流程变革具有两重深层价值:

1. **面向抽象接口的并行开发**: 硬件调试与软件开发得以并行推进, 显著压缩了系统集成阶段的等待时间。上层业务逻辑仅依赖驱动模块暴露的统一抽象接口, 而非具体硬件实现。

2. **内置运动学模型的防御性设计**: 仿真模式内部集成的简化运动学模型能够依据指令输入实时推演电机的预期运动轨迹。若指令序列存在超速、越界或异常跳变等潜在风险, 运动学模型的输出将先行暴露问题, 从而在代码部署至真实硬件前完成逻辑修正——为物理设备构建了一道软件层面的安全前置屏障。

### 4.5 数据流架构

```
┌──────────┐  WebSocket    ┌──────────────┐  run_in_executor  ┌──────────┐
│  Browser │◄─────────────►│  FastAPI      │────────────────►│ Hardware │
│ (Vue.js) │   JSON 消息    │  (uvicorn)    │  线程池桥接      │ Modules  │
└──────────┘               └──────────────┘                 └──────────┘
                                  │                               │
                                  │ HTTP                          │ CAN Bus
                                  ▼                               ▼
                           ┌──────────────┐              ┌──────────────┐
                           │  REST API    │              │  物理执行器   │
                           │  /api/*      │              │  传感器节点   │
                           └──────────────┘              └──────────────┘

状态广播 (20Hz):
  Hardware Modules ──► StateService ──► BroadcastService ──► WebSocket ──► Browser

控制命令 (实时):
  Browser ──► WebSocket ──► Command Registry (装饰器路由) ──► HardwareManager ──► Hardware

日志流 (三向分流):
  Hardware/Service Modules ──► ModuleInterface ──► 磁盘 (持久化) + 控制台 (ANSI) + WebSocket (远程)

序列执行 (时间线编排):
  Browser ──► SequenceService ──► Orchestrator ──► Chassis/Gimbal/Lift ──► CAN
```

### 4.6 关键设计决策对比

| 决策点 | 方案选项 | 选择 | 决策理由 |
|--------|----------|------|----------|
| 仿真架构 | 双类隔离 vs 统一类架构 | 统一类架构 | 消除代码重复、维护漂移和 API 路径差异, 从根本上保证仿真验证与真实部署的行为一致性 |
| 抽象层次 | 深层继承链 vs 扁平四文件包 | 扁平四文件包 | 初版三层继承链过度设计 (详见第 13 章), 最终方案以"极简、统一、可替换"为原则 |
| 控制协议 | WebSocket vs REST 轮询 | WebSocket | 20Hz 状态广播需服务端主动推送, REST 轮询开销过大; WebSocket 双向通信天然适合实时控制 |
| 前端部署 | 独立部署 vs 内嵌后端 | 内嵌后端 (生产) | 开发时独立 Vite dev server, 生产构建产物嵌入后端静态目录, 简化部署为单端口 |
| 序列编排 | 开环速度预设 vs 闭环 PID | 开环速度预设 | 数据采集场景对轨迹精度要求适中, 开环实现简单可靠; 后续可引入闭环控制 |
| 传感器集成 | 同进程 Python API vs 子进程管理 | 子进程管理 | ROS Melodic 仅原生支持 Python 2.7, Python 3 必须通过子进程桥接 |
| 认证方案 | 无认证 vs JWT vs Bearer Token | Bearer Token | 无状态、部署简单; 常量时间比较防时序攻击; 与运行模式联动 (real-strict 强制) |

---

## 5. 模块详细设计

### 5.1 共享基础设施层

#### 5.1.1 base.py — 共享基类

**职责**: 为所有硬件模块提供统一的单例模式实现和日志回退机制。

`HardwareSingleton` (泛型双重检查锁定单例基类):
- `_create_controller(simulation) -> Any`: 抽象工厂方法, 子类必须重写
- `_get_instance()`: 双重检查锁定获取单例。外层 `if` 检查避免每次调用获取锁 (性能优化), 内层 `if` 确保多线程同时通过外层检查时仅创建一个实例 (安全性保证)。首次调用时根据策略模块返回的 `force_simulation` 标志决定是否进入仿真模式
- `configure_runtime(*, force_simulation, auto_sim_fallback)`: 运行时配置, 必须在首次 `_get_instance()` 之前调用, 否则抛出 RuntimeError (配置冻结)
- `close()`: 持有锁关闭实例并清空引用, 防止并发竞争——关闭时持有 `_lock`, 清空 `_instance`, 保证 `_get_instance()` 不会获取到已关闭的实例

`BaseDummyLog` (ANSI 彩色控制台日志回退):
- 当未提供正式 Logger 时, 各模块使用此类的子类输出带颜色前缀的控制台日志
- 支持 `info`/`debug`/`warning`/`error`/`state`/`can_tx`/`can_rx` 等方法
- ANSI 颜色编码: DEBUG 灰/INFO 绿/WARNING 黄/ERROR 红

`RepeatedLogLimiter`: 按 key 追踪重复日志, 超过间隔 (默认 1.0s) 才输出, 并附带被抑制的计数。

#### 5.1.2 can_utils.py — CAN 总线工具

**职责**: 统一三个硬件模块中重复的 CAN 总线初始化、帧发送和错误频率限制逻辑。

核心函数:
- `bring_up_can_interface(channel, bitrate, check) -> Bus`: 通过 `ip link` 配置 SocketCAN 接口 (down → type can bitrate → up), 各步骤间有适当延迟确保硬件就绪
- `init_can_with_fallback(channel, bitrate, auto_sim_fallback, log, check) -> Tuple[Optional[Bus], bool]`: 尝试初始化真实 CAN 总线, 失败时根据策略返回的标志自动切换仿真模式
- `send_can_frame(bus, log, can_id, data, extended) -> bool`: 发送 CAN 帧, 仿真模式下仅记录日志
- `throttle_error_log(log, last_log_time, message, interval) -> float`: 频率限制错误日志, 防止 CAN 通信异常时日志洪泛

#### 5.1.3 hardware_mode.py — 硬件模式策略 (~60 行)

**职责**: 集中封装平台检测和模式判定逻辑, 其他模块不执行任何平台分支判断。

`resolve_hardware_mode_policy()`:
- 读取 `SIMPLECAR_HARDWARE_MODE` 环境变量
- 空值时根据 `platform.system()` 自动判定: Windows/macOS → simulation, Linux → auto
- 验证模式值在合法集合 {simulation, auto, real-strict} 中
- 返回不可变 dataclass `HardwareModePolicy(mode, force_simulation, auto_sim_fallback)`

#### 5.1.4 log/ — 分级可观测性日志系统

**核心设计**: "会话—模块—类型"三级目录架构:

```
logs/
└── 2026-05-21_14-32-05/          # 会话目录 (启动时间戳)
    ├── meta.json                  # 元数据 (PID, 功能开关)
    ├── backend/                   # 后端聚合 (接收所有模块日志副本)
    │   ├── app.log               # 业务逻辑与异常 (logging 框架)
    │   ├── state.log             # 周期性状态快照
    │   ├── sensor.log            # 高频传感器原始数据
    │   └── can.log               # CAN 收发原始帧 (十六进制)
    ├── chassis/
    ├── damiao/
    ├── lift/
    └── orchestrator/
```

**三向输出流** (一次记录, 三端消费):
1. **磁盘持久化**: `flush()` 机制确保每次写入同步刷新, 关键状态变更后立即强制刷新
2. **控制台输出**: ANSI 转义序列按级别着色, 状态关键词和数值参数高亮标注
3. **WebSocket 实时推送**: 通过全局广播接口 `sys._log_broadcaster` 推送至前端

**线程安全**: `threading.Lock` 保护会话目录创建; `state_lock`/`sensor_lock`/`can_lock` 分别保护对应文件的并发写入; `_app_lock` 确保日志缓冲区的批量刷新操作原子性。

**松耦合集成**: 日志系统遵循依赖倒置原则——硬件模块不直接实例化日志器, 而是通过构造函数参数或 `set_logger()` 方法接收 `ModuleInterface` 实例的注入。仿真模式与真实模式使用完全相同的日志抽象, 日志行为跨平台一致。

### 5.2 硬件控制层 — 四文件包结构

每个硬件设备被封装为独立的 Python 包, 内部严格遵循四文件结构:

| 文件 | 职责 |
|------|------|
| `__init__.py` | 暴露线程安全的对外 API, 保证模块全局唯一实例 (双重检查锁定单例) |
| `controller.py` | 仿真/真实双模式控制逻辑, 后台线程管理 (_recv_loop / _sim_loop) |
| `config.py` | 集中管理 CAN ID 映射、限幅值、单位换算常量 |
| `enums.py` | 定义模块专属枚举 (档位/轴/方向等) |

三个硬件模块的目录结构完全对称——当开发者在 `chassis/` 中找到 `config.py` 时, 可直接推断 `damiao/` 和 `lift/` 中同名文件承担相同职责。

#### 5.2.1 chassis/ — 底盘控制系统

**CAN 通道**: CAN2 (500kbps, 自主周期广播协议)

**核心类**: `ChassisController`

关键 CAN ID 映射 (封装在 `config.py`):

| CAN ID | 功能 | 说明 |
|--------|------|------|
| 0x98C4D2D0 | 控制命令 (扩展帧) | 速度/转向/档位/制动, 含 Alive 计数与校验和 |
| 0x18C4E1EF | 电池状态反馈 | 电压/电流/剩余容量 (周期广播) |
| 0x18C4E2EF | 电池安全反馈 | 保护标志/SOC/温度 (周期广播) |
| 0x18C4D6EF–0x18C4D9EF | 四轮轮速反馈 | 左前/左后/右后/右前 轮速脉冲 (周期广播) |

底盘电机自主周期广播状态帧, 主机被动监听即可获取电池、轮速反馈——这与云台模块的查询-响应协议形成鲜明对比, 两种协议差异被封装在各模块内部。

单例接口:
```python
from chassis import chassis, Gear
chassis.forward(speed=0.5)        # 语义化 API
chassis.stop()
chassis.reset_odometry()
print(chassis.speed, chassis.steering, chassis.odom_x)
```

#### 5.2.2 damiao/ — 云台控制系统

**CAN 通道**: CAN3 (250kbps, 查询-响应协议)

**核心类**: `MotorController`

关键 CAN ID 映射:

| CAN ID | 功能 |
|--------|------|
| 0x7FF | 状态查询广播 (命令字节 0xCC, 向三轴广播查询指令) |
| 0x001 / 0x701 | Yaw 轴 位置/速度指令发送, 状态反馈接收 |
| 0x002 / 0x702 | Pitch 轴 位置/速度指令发送, 状态反馈接收 |
| 0x003 / 0x703 | Roll 轴 位置/速度指令发送, 状态反馈接收 |

**API 调用链设计** (以 `motors.set_pos('yaw', 15)` 为例):

1. **第一层 (__init__.py)**: `motors` 是 `MotorController` 的单例实例。`set_pos()` 接收字符串轴名和浮点角度值, 内部将轴名映射为 CAN ID 和电机类型枚举, 转发至 `controller.py` 的 `_set_pos_vel()` 私有方法。

2. **第二层 (controller.py: _set_pos_vel)**: 执行限幅检查 (±30° 范围), 将角度值从度转换为 0.01 度单位的整数表示, 包装为 8 字节 CAN 数据帧。根据 `self.simulation` 布尔标志判断执行路径: 仿真模式下将 CAN 帧序列化为日志记录; 真实模式下调用 `self.bus.send(msg)` 通过 socketcan 发送至物理总线。

3. **第三层 (controller.py: _recv_loop / _sim_loop)**: 后台线程持续监听 CAN 总线反馈帧 (真实模式) 或以 10ms 步长更新虚拟状态 (仿真模式)。状态变更通过线程安全的数据结构暴露给上层查询接口 `get_pos()` 和 `get_all_pos()`。

从 5 行到 2 行的简化背后是三项关键设计决策: **自初始化**——模块在首次导入时自动探测运行环境; **语义化接口**——以字符串标识 `'yaw'`/`'pitch'`/`'roll'` 替代 CAN ID (0x001/0x002/0x003); **信息隐藏**——角度转换、CAN 帧组装和总线管理全部封装在 `controller.py` 内部。

**新旧架构 API 对比**:
```python
# 既有架构: 每次电机控制需 5 行, 包含底层 CAN 帧细节
import can, math
from damiao import control_pos_vel
bus = can.interface.Bus(channel='can0', bitrate=250000, bustype='socketcan')
control_pos_vel(bus, 0x001, math.radians(15), 0.5)
bus.shutdown()

# 新架构: 语义化 API 仅需 2 行
from damiao import motors
motors.set_pos('yaw', 15)
```

**显式的资源生命周期管理**: 云台控制器实现上下文管理器协议 (`__enter__`/`__exit__`), 退出代码块时确定性地触发清理: 清除运行标志位 → 等待后台线程安全退出 (`join(timeout=1.0)`) → 向电机发送失能指令 → 关闭 CAN 总线。额外实现**俯仰安全保护**: 关闭前检查 Pitch 轴角度, 若高于安全阈值 (-10°) 则自动下压至 -30°, 以防断电后重力下坠损坏设备。

#### 5.2.3 lift/ — 升降控制系统

**CAN 通道**: CAN1 (250kbps, CANopen SDO 协议)

**核心类**: `LiftController`

关键 CAN ID 映射:

| CAN ID | 功能 |
|--------|------|
| 0x601 (SDO 发送) | 位置/速度/使能控制与查询 |
| 0x581 (SDO 接收) | 状态反馈接收 |

单例接口:
```python
from lift import lift, mm_to_pulse
lift.move_to(500, speed=500)      # 移动到 500mm 位置
lift.home()                        # 回零
lift.stop(reason="安全区域边界")   # 停止, 可选审计原因
```

#### 5.2.4 sensor/ — 传感器进程管理框架

**特殊约束**: ROS Melodic 仅原生支持 Python 2.7, 与项目整体的 Python 3.10+ 环境不兼容。因此传感器模块必须通过命令行工具 (`roscore`、`roslaunch`、`rosbag`) 以**子进程方式**管理传感器节点。

**进程管理框架设计**:
- 对每个传感器节点记录 PID 和进程组 ID (PGID)
- 启动时将节点加入独立进程组 (`start_new_session=True`)
- 停止时通过 `killpg()` 按组递归终止, 确保子进程的完整清理
- 状态查询采用 **XML-RPC 优先 + Shell 回退** 的双轨策略:
  - XML-RPC API (`getSystemState`、`getTopicTypes`、`lookupNode`) 与 Python 版本无关, Python 3 的 `xmlrpc.client` 可直接调用
  - 仅在 XML-RPC 不可达时回退至 Shell 命令

**虚拟传感器 Profile**: 与电机仿真架构共享同一设计原则——接口同构和模式透明。当运行环境无 ROS (如 Windows 开发机) 或显式设置仿真 Profile 时, 模块自动切换至虚拟模式, 以 6 个虚拟 ROS 节点 (dummy_gps、dummy_camera_publisher、dummy_camera_compress、dummy_zed2、dummy_livox、dummy_health) 替代真实传感器驱动。虚拟节点与真实节点对外暴露完全相同的 Topic 名称和消息类型。

#### 5.2.5 orchestrator/ — JSON 时间线序列编排引擎

**核心类**: `Orchestrator`

**执行策略**: 开环速度预设 — 计算 distance / duration 得到速度, 发送一次控制命令。

**两阶段执行流程**:
1. **初始定位阶段 (time0)**: 移动到第一个点的位置, 采用闭环等待到位
2. **主时间线循环**: 按时间顺序依次发送各子系统控制命令, 逐点超时保护

**Point 数据类**:
```python
@dataclass
class Point:
    time: float           # 目标时间 (s)
    car_speed: float      # 目标速度 (m/s)
    car_direction: str    # 目标方向 (forward/backward/stop)
    car_steering: float   # 目标转向角 (度)
    yaw: float            # 目标偏航角 (度)
    pitch: float          # 目标俯仰角 (度)
    roll: float           # 目标横滚角 (度)
    height: float         # 目标高度 (mm)
```

**复杂度控制**: `Orchestrator.run` 通过抽取 `_position_to_first_point` 和 `_execute_timeline_loop` 两个阶段方法, 从重构前的 E(34) 降至 C(13), 函数职责清晰可测。

### 5.3 服务层

#### 5.3.1 HardwareManager — 硬件门面 (外观模式)

**职责**: 将 chassis、damiao、lift、sensor 和 orchestrator 五个独立模块的操作接口聚合为统一异步入口。

**核心设计挑战**: 桥接同步 CAN 操作与异步 Web 服务。硬件控制器的 CAN 帧收发是同步阻塞操作, 而 FastAPI 路由函数运行于 asyncio 事件循环中。解决方案为通过 `run_in_executor()` 将同步硬件操作提交至默认线程池, 异步路由函数通过 `await` 等待结果返回。紧急停止函数绕过全局操作锁并采用更短超时 (2.0s), 确保其不受其他硬件操作排队影响——这是急停无锁路径的核心实现。

#### 5.3.2 CallbackBroadcastService[T] — 泛型广播基类

**职责**: 管理回调注册/注销和周期性异步广播循环。

核心特性:
- 泛型设计: `register_callback(Callable[[T], None])`
- 异常隔离: 每个回调独立 try-catch + `asyncio.wait_for(timeout=1.0)`, 单回调失败不影响广播循环
- 错误退避: 广播循环异常后使用 `error_backoff` 退避重试
- 支持同步和异步回调混合注册

### 5.4 Web 接入层 — 命令注册架构

#### 5.4.1 装饰器命令注册表

WebSocket 命令处理器遵循**开闭原则**——对扩展开放, 对修改封闭。区别于将命令硬编码为 `if-elif-else` 链的做法, 本软件采用基于装饰器的命令注册表:

```python
COMMAND_REGISTRY = {}  # type -> async handler

@register_command("gimbal.set_pos")
async def handle_gimbal_set_pos(websocket, data):
    # Payload 已在入口处验证, 此处假定数据有效
    ...
```

32 条 WebSocket 命令均通过一行装饰器声明其监听类型, 新增命令仅需定义函数并添加装饰器。命令注册函数、硬件访问器和消息发送器通过依赖注入传入, 可在单元测试中替换为 Mock 对象。

#### 5.4.2 Payload 验证

每个命令有对应的 `validate_*` 函数 (定义在 `websocket_payloads.py`), 在入口处完成类型检查、范围校验和默认值填充。验证失败抛出 `PayloadValidationError`, 由统一异常处理器捕获并返回格式化的 `error` 消息。后续代码可假定数据有效, 无需重复校验。

### 5.5 Web 前端层

**技术栈**: Vue.js 3 + TypeScript + Pinia + Vite + Three.js

**视图结构**:

| 视图 | 路由 | 核心功能 |
|------|------|----------|
| Dashboard | `/` | 系统总览, 各子系统状态摘要, 醒目急停按钮 |
| Chassis | `/chassis` | 底盘方向/速度/转向控制, 里程计显示, 电池状态 |
| Gimbal | `/gimbal` | 三轴姿态控制, Three.js 3D 姿态球实时可视化 |
| Lift | `/lift` | 升降高度控制, 预设高度快捷操作 |
| Sensor | `/sensor` | 传感器启停/录制/回放, 状态监控面板 |
| Logs | `/logs` | 日志文件按模块浏览和历史查看 |
| LogStream | `/log-stream` | 实时日志流, 支持按模块和级别过滤 |
| Sequence | `/sequence` | JSON 编辑器, 序列执行控制, 进度监控 |

**设计系统**: Industrial Control Panel v4.0
- 色彩: 暖奶油底色 (`#faf9f5`)、陶土色强调 (`#c56a4a`)、去饱和子系统色
- 字体: Sans (界面/导航) + Mono (遥测/时间戳/PID)
- 布局: 桌面优先, 1360px 最大宽度, 24px 网格间距
- 组件: 自建 UI 组件库 (Badge, Button, Card, Icon, PageHeader, AttitudeBall), 不依赖第三方 UI 库
- 页面布局标准: PageHeader (eyebrow + h1 + subtitle) → Action Bar (48–56px) → Main Area (feedback + control panels) → Secondary (presets/logs/file list)

---

## 6. 接口规范

### 6.1 协议选择原则

系统采用两种通信协议分别覆盖资源访问和实时交互两种数据交换模式:
- **HTTP REST**: 负责无状态资源访问 (状态快照、文件管理、认证查询)
- **WebSocket**: 负责实时控制指令下发和状态持续推送 (32 条命令, 20Hz 广播)

选择 WebSocket 而非 HTTP 轮询的核心理由: WebSocket 的持久连接使服务端可以主动推送——新客户端连接时立即获得一份完整状态快照, 后续仅需处理增量更新, 避免了轮询模式下客户端持续发送请求的网络开销和延迟。

### 6.2 HTTP API

**基础信息**: 端口 8000, 内容类型 `application/json`, OpenAPI 文档 `/docs`

| 类别 | 方法 | 路径 | 认证 |
|------|------|------|------|
| 认证 | GET | `/api/auth/status` | 否 |
| 状态 | GET | `/api/state` | 按配置 |
| 状态 | POST | `/api/emergency_stop` | 按配置 |
| 日志 | GET | `/api/logs` | 按配置 |
| 日志 | GET | `/api/log-stream?lines=N&offset=N` | 按配置 |
| 日志 | GET | `/api/logs/{path}?lines=N` | 按配置 |
| 序列 | GET | `/api/sequences` | 按配置 |
| 序列 | GET | `/api/sequence?file=xxx.json` | 按配置 |
| 序列 | POST | `/api/sequences/save` | 按配置 |
| 传感器 | GET | `/api/sensors/status` | 按配置 |
| 传感器 | POST | `/api/sensors/start` / `stop` / `record` / `stop_record` / `replay` / `stop_replay` / `kill_all` | 按配置 |
| 录制 | GET | `/api/recordings/folders` | 按配置 |
| 录制 | GET | `/api/recordings/folder/{name}` | 按配置 |
| 网络 | GET | `/api/network` | 按配置 |

### 6.3 WebSocket API

**端点**: `/ws` (主控制通道, JSON 消息), `/ws/logs` (实时日志流, ANSI 文本)

**命令总览** (32 条):

| 子系统 | 命令类型 | 数量 |
|--------|----------|------|
| 云台 | `gimbal.set_pos`, `gimbal.set_multi`, `gimbal.home`, `gimbal.stop`, `gimbal.enable`, `gimbal.disable`, `gimbal.recover` | 7 |
| 升降 | `lift.move_to`, `lift.home`, `lift.stop`, `lift.enable`, `lift.disable`, `lift.recover` | 6 |
| 底盘 | `chassis.move`, `chassis.stop`, `chassis.reset_odometry` | 3 |
| 序列 | `sequence.run`, `sequence.stop`, `sequence.status` | 3 |
| 传感器 | `sensor.start`, `sensor.stop`, `sensor.record`, `sensor.stop_record`, `sensor.replay`, `sensor.stop_replay`, `sensor.kill_all`, `sensor.status`, `sensor.subscribe` | 9 |
| 系统 | `enable_all`, `disable_all`, `get_enabled_status`, `get_state`, `emergency_stop` | 5 |

**认证**: 启用 Token 后, `/ws` 支持三种认证方式 (查询参数 `?token=` / HTTP 头 `Authorization: Bearer` / 首条 `auth` 命令)。未认证前仅接受 `auth` 命令。

**消息格式**:
```json
{"type": "command.or.event", "data": {}}
```

**服务端事件**: `status` (20Hz 广播), `state` (一次性响应), `sequence.update`, `sensor.status.update`, `emergency_stop`, `auth.result`, `error` 等。

### 6.4 序列文件格式规范

```json
{
  "name": "跑道采集序列",
  "timeline": [
    {
      "time": 0.0,
      "car": {"speed": 0.0, "direction": "forward", "steering": 0.0},
      "gimbal": {"yaw": 0.0, "pitch": 0.0, "roll": 0.0},
      "lift": {"height": 0.0}
    }
  ]
}
```

**校验规则**: `timeline` 非空, `timeline[0].time` 必须为 0, `timeline.time` 单调不减, `car.speed` [0, 2.0], `car.steering` [-32, 32], `car.direction` ∈ {forward, backward, stop}, `gimbal` 各轴 [-30, 30], `lift.height` [-500, 1000]。

---

## 7. 数据设计

### 7.1 核心数据模型

底盘状态 `ChassisState`: speed (m/s), steering (°), gear (P/R/N/D), battery_voltage (V), battery_soc (%), odom_x (m), odom_y (m), odom_theta (rad), enabled

云台状态 `GimbalState`: yaw (°), pitch (°), roll (°), enabled

升降状态 `LiftState`: position_mm, target_mm, enabled

传感器状态 `SensorManagerState`: mode (idle/recording/replaying), available, node_states[], recording, replaying

序列点 `Point`: time, car_speed, car_direction, car_steering, yaw, pitch, roll, height

### 7.2 前端状态管理 (6 个 Pinia Store)

| Store | 职责 |
|-------|------|
| `hardware` | 硬件状态缓存 (从 WebSocket `status` 事件更新) |
| `sensors` | 传感器状态管理 |
| `toast` | 通知消息队列 |
| `logStream` | 实时日志缓冲管理 |
| `auth` | 认证状态管理 |
| `sequence` | 序列编辑和执行状态 |

---

## 8. 非功能性需求与质量属性

### 8.1 性能

| 指标 | 目标 | 实测 |
|------|------|------|
| 状态广播延迟 | ≤50ms | 50ms (20Hz) |
| 控制指令端到端延迟 | ≤100ms | ~8ms (WiFi LAN) |
| Web 首屏加载 | ≤3s | 通过 (Vite + 代码分割) |
| CAN 帧发送延迟 | ≤10ms | 单帧直接 SocketCAN 发送 |

### 8.2 可靠性

- **CAN 自动恢复**: 模块在每次 CAN 帧发送后检查 SocketCAN 发送缓冲区状态, 若连续 3 次发送失败或检测到 BUS-OFF 状态, 自动执行恢复流程 (关闭套接字 → 重新绑定接口 → 重新使能 → 恢复目标位置)。完整恢复周期约 2–3 秒。
- **异常隔离**: 每个 WebSocket 回调独立 try-catch, 单回调失败不影响 20Hz 广播循环
- **超时保护**: 序列编排逐点超时, 异步回调 1.0s 超时
- **信号处理**: SIGINT 委托 uvicorn 优雅关闭 (timeout_graceful_shutdown=3s); SIGBREAK 强制 os._exit 防止卡死
- **安全保护**: 云台关闭前俯仰安全保护 (Pitch > -10° 则自动下压至 -30°)
- **运行韧性**: 34 处锁/串行化调用, 40 处超时标记, 128 处异常处理器, 裸 except 已清零

### 8.3 可维护性 (量化对比)

| 指标 | 既有架构 | 新架构 | 改进 |
|------|----------|--------|------|
| Pylint 评分 | 7.23 | 9.28 | +2.05 (+28%) |
| PEP 8 违规 | 853 | 0 | 清零 |
| 平均圈复杂度 | 3.66 | 2.80 | -23.5% |
| A/B 级占比 | 93.1% | 97.2% | +4.1pp |
| D/E/F 级函数 | 5 | 0 | 清零 |
| 可维护性指数 (MI) | 33.71 | 66.09 | +96% |
| 文件数 | 7 | 55 | +686% |
| 平均文件行数 | 807.6 | 173.1 | -79% |
| 最大文件行数 | 2,352 | 714 | -70% |
| 模块化率 (文件/千行) | 1.3 | 5.8 | +346% |

### 8.4 可测试性

- 所有硬件模块支持仿真模式独立测试, 无需真实 CAN 硬件
- 367 个静态测试函数, 377 个运行时实例 (含参数化展开)
- WebSocket 命令处理器通过依赖注入解耦, 可独立测试
- 测试使用 `pytest.ini` 配置 `pythonpath = .`, 无需安装即可运行

---

## 9. 测试策略与质量保证

### 9.1 测试金字塔

```
        ┌──────────┐
        │ 实车验证  │  手动端到端: 运动控制精度, 传感器同步, 序列执行
        ├──────────┤
        │ 集成测试  │  API 集成, WebSocket 集成, 序列编排集成 (8 文件)
        ├──────────┤
        │ 单元测试  │  367 函数: 硬件模拟, 服务逻辑, 验证函数, 边界条件
        └──────────┘
```

### 9.2 测试覆盖按模块分层

| 模块层 | 测试文件数 | 覆盖特征 |
|--------|-----------|----------|
| 硬件控制层 | 6 | 核心控制逻辑密集覆盖, 仿真模式可完整测试 |
| 传感器管理层 | 10 | 状态管理、进程调度和 ROS 查询全覆盖 |
| Web 服务层 | 9 | 所有业务服务均有单元测试 |
| Web API 层 | 5 | HTTP 和 WebSocket 端点通过集成测试覆盖 |
| Web 核心层 | 4 | 硬件管理器和 WebSocket 连接全覆盖 |

### 9.3 代码质量门禁

| 工具 | 当前状态 | CI 门禁 |
|------|----------|---------|
| Flake8 | 0 违规 (853→0) | 零违规 |
| Pylint | 9.28/10 | ≥9.0 |
| Radon CC | 2.80 (A级) | 无新增 D/E/F |
| vue-tsc | 通过 | 零类型错误 |
| pytest | 377 passed | 全部通过 |

---

## 10. 实验验证与系统评估

### 10.1 六自由度运动控制精度

**测试平台**: NVIDIA Jetson AGX Xavier (ARM64 Linux, 真实 CAN 硬件)

**云台 Yaw 轴指令-响应测试** (Pitch/Roll 轴误差均不超过 Yaw 轴):

| 目标行程 | 目标值 (°) | 实际到达值 (°) | 稳态误差 (°) |
|----------|-----------|---------------|-------------|
| 0° → 15° | 15 | 14.94 | 0.06 |
| 15° → 0° | 0 | 0.01 | 0.01 |
| 0° → -15° | -15 | -14.98 | 0.02 |
| -15° → 0° | 0 | -0.05 | 0.05 |

Yaw 轴在云台三轴中具有最大的行程范围和惯性负载, 其误差水平是三轴中最高的。四组行程全部被正确接收并执行, **最大稳态误差 ≤0.06°**, 验证了统一硬件抽象接口在实际硬件上的有效性。

### 10.2 CAN 总线通信可靠性

云台和升降模块各自集成了 CAN 驱动自动恢复机制。在人为断开 CAN 总线连接线的测试中:
- 断开后 2 秒内检测到异常
- 重连后 2 秒内恢复正常通信与控制
- 完整故障检测到恢复可控周期约 2–3 秒
- 期间上层控制指令进入队列缓存, 恢复后自动执行

### 10.3 远程控制延迟

**测试环境**: WiFi 局域网

| 指标 | 测试结果 | 实时性要求 | 判定 |
|------|----------|-----------|------|
| 控制指令端到端延迟 | ~8 ms | ≤100 ms | 通过 |
| 状态广播周期 | 50 ms | 50 ms | 通过 |
| 状态广播频率 | 20 Hz | 20 Hz | 通过 |

### 10.4 同构仿真跨平台验证

同一份控制代码在 Windows 仿真环境 (Python 3.10, 无 CAN 硬件) 与 Linux 真实 CAN 环境 (Jetson AGX Xavier, 三路 SocketCAN) 之间**无须任何代码修改**即可运行。开发效率数据显示: **90% 的编码、调试和逻辑验证工作在仿真环境中完成**, 真实硬件仅用于最终集成确认——与既有架构"80% 时间消耗在环境准备和故障恢复上"形成鲜明对照。

### 10.5 架构质量多维度雷达评估

九个核心质量维度的新旧架构对比 (各维度归一化至 0–100):

| 维度 | 既有架构 | 新架构 |
|------|----------|--------|
| Pylint 评分 | 72 | 93 |
| Flake8 合规 | 0 | 100 |
| 圈复杂度 | 63 | 72 |
| 可维护性 | 34 | 66 |
| 模块化程度 | 13 | 58 |
| 类型标注覆盖 | 29 | 69 |
| 测试覆盖 | 19 | 367 |
| 韧性机制 | 26 | 504 |
| 架构边界 | 0 | 76 |

---

## 11. 部署与运维

### 11.1 运行环境

| 组件 | 要求 |
|------|------|
| 计算平台 | NVIDIA Jetson AGX Xavier (ARM64) 或 x86_64 Linux |
| 操作系统 | Ubuntu 18.04+ / Windows 10+ (仿真) |
| Python | 3.10+ |
| Node.js | 16+ (仅构建前端) |
| CAN 接口 | 3 路 SocketCAN (can1/can2/can3) |
| ROS (可选) | Melodic + 五类传感器驱动 |

### 11.2 部署流程 (四步)

```bash
# 1. 环境准备
python3.10 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cd web_frontend && npm install

# 2. 配置 CAN (需 root)
sudo ip link set can1 type can bitrate 250000 && sudo ip link set can1 up
sudo ip link set can2 type can bitrate 500000 && sudo ip link set can2 up
sudo ip link set can3 type can bitrate 250000 && sudo ip link set can3 up

# 3. 构建前端
cd web_frontend && npm run build   # 产物 → web_backend/app/static/

# 4. 启动服务
SIMPLECAR_HARDWARE_MODE=real-strict SIMPLECAR_AUTH_TOKEN=<token> python main.py
```

### 11.3 systemd 服务

```ini
[Unit]
Description=SimpleCar Backend
After=network.target

[Service]
Type=simple
User=nvidia
WorkingDirectory=/home/nvidia/SimpleCar/web_backend
Environment=PYTHONPATH=/home/nvidia/SimpleCar
Environment=SIMPLECAR_HARDWARE_MODE=real-strict
Environment=SIMPLECAR_AUTH_TOKEN=<your-random-token>
Environment=SIMPLECAR_ALLOWED_ORIGINS=http://127.0.0.1:8000,http://192.168.1.10:8000
ExecStart=/home/nvidia/SimpleCar/venv/bin/python run.py
Restart=always

[Install]
WantedBy=multi-user.target
```

### 11.4 部署验证清单

| 验证项 | 方法 | 预期 |
|--------|------|------|
| 后端启动 | `systemctl status` 或终端 | 无报错, 监听 8000 |
| HTTP 状态 | `curl http://127.0.0.1:8000/api/state` | JSON 状态 |
| 认证状态 | `curl http://127.0.0.1:8000/api/auth/status` | required 状态 |
| WebSocket | 浏览器访问控制台 | WS 连接, 状态栏可见 |
| 日志流 | 浏览器 LogStream 页面 | 收到 ANSI 日志 |
| CAN 接口 | `ip link show can1 can2 can3` | 状态 UP |
| 真实控制 | 发送命令 | 硬件响应 + 状态回流 |

---

## 12. 安全设计

### 12.1 认证架构

```
SIMPLECAR_AUTH_TOKEN 已配置? ──是──► 全部接口需要认证
    │
    否 ──► real-strict 模式? ──是──► 启动失败 (必须配置 Token)
    │
    否 ──► 无需认证 (开发/演示模式)
```

### 12.2 安全实践

| 层面 | 措施 |
|------|------|
| Token 比较 | `hmac.compare_digest()` 常量时间比较, 防止时序侧信道攻击 |
| Fail-Fast | real-strict 模式启动时即检查 Token 配置 |
| 日志安全 | 不在日志中记录 Token 内容 |
| 急停无锁 | 紧急停止不经过线程池, 直接调用硬件停止 |
| 序列互斥 | 同一时刻仅允许一个序列运行 |
| 配置冻结 | `configure_runtime()` 在首次 `_get_instance()` 后抛出 RuntimeError |
| 信号处理 | SIGBREAK 强制 os._exit 防止僵尸进程 |
| 传感器清理 | `killpg()` 按进程组递归终止, 确保子进程完整清理 |

---

## 13. 设计经验与教训

### 13.1 初版方案的过度设计

在硬件模块重新设计的初版方案中, 以"全面、安全、可复用"为目标, 采用了 `AbstractMotor` → `AbstractCANMotor` → `DamiaoMotor` 三层继承链, 之上还叠加了 CAN 通信抽象层、异常处理适配层和日志注入层。这一设计在理论上是完备的, 但在实际编码中迅速暴露三个问题:

1. **模块过重**: 单个 damiao 模块代码量远超既有 `damiao.py` (551 行), 繁杂的工程结构使开发者需要花费更多时间理解模块本身
2. **过度抽象**: 构建 `AbstractCANMotor` 基类时需预先考虑所有后续电机的共有接口, 部分提前定义的抽象方法沦为无意义的空实现或 `raise NotImplementedError` 占位符, 单次 API 调用需跨越 4–5 个文件
3. **认知过载**: 简单的 `motors.set_pos('yaw', 15)` 调用涉及单例获取 → 有效性检查 → 模式判断 → CAN 帧组装 → 总线发送 → 日志记录 → 异常捕获等 7 个步骤, 分散在 4 个文件中

### 13.2 提炼的工程原则

**渐进式抽象——抽象层次必须与对问题域的理解深度同步增长。** 在尚未对全部硬件设备的行为特征和通信协议建立完整认知之前, 贸然进行多层抽象无异于在流沙上建塔。这也印证了 GoF 设计模式书中"优先使用对象组合而非类继承"的原则——继承层次一旦在早期被固化, 后续调整的代价远高于基于组合的扁平结构。

**混合式开发流程**: 自顶向下定义模块间的接口契约和依赖方向, 自底向上在实现过程中根据实际需求渐进式引入抽象——在"过度设计"与"无设计"之间寻找平衡点。最终方案放弃深层继承链, 转向扁平化的四文件包结构, 以"极简、统一、可替换"为原则, 在满足信息隐藏的前提下将抽象层次控制在最浅。

**单文件行数是代理指标, 不是绝对红线。** 新架构中 `orchestrator/core.py` (714 行) 和 `sensor/core.py` (626 行) 突破了 500 行的非功能需求约束, 但其内部通过类内职责划分维持了清晰的结构——真正决定可维护性的是文件内部的职责聚焦程度, 而非机械的行数阈值。

### 13.3 收敛于"三个一"的组合方案

经过完整的开发周期验证, 本项目收敛出一套可复用的组合方案: **一个四文件包结构** (硬件抽象) + **一个策略模式** (同构仿真) + **一个分级日志系统** (可观测性)。这套方案对于同类 CAN 总线多电机嵌入式采集系统的软件重构具有可复用价值——它不依赖特定的处理器架构、不绑定特定的 CAN 协议细节、也不需要特定的前端技术栈。

---

## 14. 技术债务与演进路线

### 14.1 已知技术债务

| 项目 | 严重程度 | 说明 | 建议 |
|------|----------|------|------|
| 仿真逼真度 | 中 | 当前仿真基于刚体运动假设, 未考虑库仑摩擦、黏滞阻尼等非线性因素 | 引入真实噪声样本和非线性动力学模型 |
| 传感器 ROS 版本耦合 | 中 | 仅支持 ROS Melodic (Python 2.7), 需子进程桥接 | 评估 ROS 2 迁移, 原生 Python 3 支持 + DDS 通信 |
| 前端状态同步 | 中 | WebSocket 断线重连后需全量拉取状态 | 实现增量同步和离线队列 |
| 硬件急停联锁 | 中 | 当前安全机制集中在软件层面 | 将硬件急停信号接入 GPIO 中断与软件状态机形成双层联锁 |
| 连续运行验证 | 低 | 缺少 24 小时连续运行压力测试 | 监测内存占用趋势和 CAN 帧累计错误数 |
| Pitch/Roll 轴精度 | 低 | 实机精度测量仅以 Yaw 轴为代表给出详细数据 | 补充同等级别的双轴测量 |
| CI/CD 流水线 | 低 | 当前无自动化 CI/CD | 固化为"提交即验证、通过即部署"的自动化闭环 |

### 14.2 演进路线

**短期 (1–3 月)**: CI/CD + 端到端测试 + 24 小时压力测试 + 电气层定量测试

**中期 (3–6 月)**: 闭环控制序列编排 (PID) + 非线性仿真模型 + 多车辆协同

**长期 (6–12 月)**: ROS 2 迁移 + 云端管理平台 + 数字孪生仿真环境 + 基于强化学习的自适应采集策略

---

## 15. 附录

### 附录 A: 问题—需求—设计—验证追踪矩阵

| 既有问题 | 功能/非功能需求 | 设计方案 | 验证方式 |
|----------|---------------|----------|----------|
| 巨型单体文件 (2,352 行) | NFR-MT-001 | 四文件包结构, 55 源文件 | 静态分析 (平均 173.1 行/文件) |
| 目录扁平, 无模块边界 | NFR-MT-001 | 四层分层架构, 显式架构边界 | 20 HTTP 路由, 32 WS 命令, 10 service 文件 |
| CAN 代码重复 | FR-MC-001~008 | can_utils.py 统一工具函数 | 三个硬件模块共享, 测试覆盖 |
| 无硬件仿真 | NFR-TT-001, NFR-CP-001 | 策略模式同构仿真 | 90% 开发在仿真完成; Windows↔Linux 无修改迁移 |
| 日志缺失 (无持久化/分级/远程) | NFR-OB-001 | 三级目录 + 三向分流日志 | 磁盘/控制台/WebSocket 三端验证 |
| 缺乏远程控制 | FR-RA-001 | FastAPI + WebSocket Web 架构 | 浏览器多端适配, ~8ms 延迟 |
| 并发不安全 (裸 except, 无锁) | FR-MC-006 | 双重检查锁定, 线程池桥接, 信号处理 | 34 处锁, 128 处异常处理器, 裸 except 清零 |
| 无自动化测试 | NFR-TT-001 | pytest 367 函数, 分层测试体系 | 377 passed, 前端类型检查通过 |

### 附录 B: 项目目录树

```
SimpleCar/
├── base.py                     # HardwareSingleton + BaseDummyLog + RepeatedLogLimiter
├── can_utils.py                # bring_up_can_interface, init_can_with_fallback, send_can_frame
├── main.py                     # 顶层启动器 (web_backend)
├── chassis/                    # 底盘: CAN2, 500kbps, 自主周期广播
├── damiao/                     # 云台: CAN3, 250kbps, 查询-响应
├── lift/                       # 升降: CAN1, 250kbps, CANopen SDO
├── sensor/                     # 传感器进程管理 (XML-RPC + Shell 双轨)
├── orchestrator/               # JSON 时间线序列编排
├── log/                        # 分级可观测性日志
├── web_backend/app/
│   ├── api/                    # HTTP + WebSocket (命令注册表)
│   ├── core/                   # auth, cleanup, hardware, hardware_mode, log_stream
│   └── services/               # _broadcast_base (泛型) + 6 个具体服务
├── web_frontend/src/           # Vue.js 3 + Pinia + Three.js
├── tests/                      # 367 静态函数, 377 运行时实例
├── analysis/                   # 代码质量分析 + 图表生成
├── tools/                      # CLI 工具
├── ros_dummy/                  # 6 个虚拟 ROS 传感器节点
├── docs/                       # API 参考, 架构报告, 部署指南, 本软件工程文档
└── seq_*.json                  # 序列定义文件
```

### 附录 C: 常用命令速查

```bash
# 环境
python3.10 -m venv venv && source venv/bin/activate && pip install -r requirements.txt
cd web_frontend && npm install

# 开发 (两终端)
python main.py                          # Terminal 1: 后端
cd web_frontend && npm run dev          # Terminal 2: 前端 (5173)

# 测试
pytest tests/ -q                        # 全量
pytest tests/test_chassis.py -v         # 单文件
pytest tests/ --cov=. --cov-report=html # 覆盖率

# 质量
python -m flake8 chassis/ damiao/ lift/ log/ orchestrator/ sensor/ web_backend/ base.py can_utils.py --max-line-length=120
python -m pylint chassis/ damiao/ lift/ orchestrator/ web_backend/ base.py can_utils.py --disable=C0114,C0115,C0116
cd web_frontend && npm run type-check

# 生产
cd web_frontend && npm run build
SIMPLECAR_HARDWARE_MODE=real-strict SIMPLECAR_AUTH_TOKEN=<token> python main.py
```

### 附录 D: 故障排查

| 问题 | 可能原因 | 解决方案 |
|------|----------|----------|
| CAN 接口初始化失败 | SocketCAN 未配置/权限不足 | `sudo ip link set canX up` 或加入 `can` 组 |
| 后端启动失败 (real-strict) | 未设置 AUTH_TOKEN | 设置 `SIMPLECAR_AUTH_TOKEN` |
| WebSocket 连接 401 | Token 缺失或错误 | 检查 Token 配置和传递方式 |
| 前端页面空白 | 未执行 `npm run build` | 先构建前端再启动后端 |
| 传感器状态无响应 | ROS 环境未就绪 | 检查 `ROS_MASTER_URI` |
| 电机偶发失控 | CAN 总线 BUS-OFF | 模块自动恢复 (2-3s), 检查物理连接 |

### 附录 E: 相关文档索引

| 文档 | 说明 |
|------|------|
| `docs/API_REFERENCE.md` | 完整 HTTP + WebSocket 接口规范 |
| `docs/ARCHITECTURE_ADVANTAGE_METRICS.md` | 新旧架构量化对比 |
| `docs/DEPLOYMENT_VERIFICATION.md` | 工控机部署操作指南 |
| `docs/CODE_QUALITY_REPORT.md` | 静态分析详情 |
| `web_frontend/DESIGN_SPEC.md` | 前端视觉设计系统 |
| `skills/simplecar-embedded-project-dev/SKILL.md` | 开发者上手文档 |
| `docs/thesis_code_mapping.md` (graduate/) | 论文章节↔源文件映射 |

---

> **文档编制**: 本文档基于 SimpleCar 项目源代码 (2026-06-04) 及学位论文《机场跑道场景嵌入式采集软件设计与实现》系统性地编制, 涵盖问题驱动的软件再工程方法、四层分层架构设计、同构仿真策略模式、四文件包硬件抽象、分级日志系统、前后端分离 Web 控制架构、实验验证数据以及设计经验与教训。文档随项目持续更新。
