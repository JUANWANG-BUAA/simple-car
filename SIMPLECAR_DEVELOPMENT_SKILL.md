# SimpleCar 接手开发 Skill

> 这是放在仓库根目录的“接手开发必读”文档。  
> 目标不是重复 README，而是让后续开发者或 AI 代理尽快学到这个项目真正的方法、当前系统的实际入口，以及继续开发时不能踩的坑。

---

## 1. 先给结论

`SimpleCar` 最值得学的，不是某个具体页面，而是它已经把一个多执行器、多传感器的嵌入式控制项目，从“设备能动”推进到了“系统可控、可观测、可验证、可部署”的状态。

如果你后续要接着做，先记住四件事：

1. **控制链路和状态链路是分开的**
2. **仿真模式和真实模式是共存的**
3. **底层设备模块、服务编排层、Web 接入层、前端展示层已经明确分层**
4. **部署、鉴权、测试、日志都属于主系统，不是附属功能**

---

## 2. 这个文档适合什么时候看

适用：

- 你第一次接手 `SimpleCar`
- 你想继续开发这类嵌入式/工控控制项目
- 你想把这个项目的方法抽象出来迁移到别的项目
- 你要判断“下一步该改哪里，不该改哪里”

不适用：

- 裸机 MCU 固件
- 强实时 RTOS 内核级开发
- 只有算法、没有设备控制链路的纯软件项目

---

## 3. 接手时的推荐阅读顺序

1. `README.md`、`docs/WINDOWS_QUICKSTART.md`
2. `docs/LEARNING_HANDOFF.md`
3. `AGENTS.md`、本文
4. `docs/RUNTIME_CONFIGURATION.md`、`docs/API_REFERENCE.md`
5. `docs/ENGINEERING.md`、`docs/VERIFICATION_2026-10-21.md`
6. `docs/PROJECT_OPTIMIZATION_TODOLIST.md` 顶部

如果你只看一个文件就开始改代码，后面大概率会误判当前系统边界。

---

## 4. 当前系统到底是什么

一句话定义：

> 一个运行在 Linux / Jetson / Windows / macOS 仿真环境上的“多执行器 + 多传感器”控制系统，后端负责设备控制与状态聚合，前端负责操作台与实时状态可视化。

### 4.1 系统主线能力

- 底盘控制：前进、后退、转向、急停、电池状态、里程计
- 云台控制：Yaw / Pitch / Roll 三轴姿态控制
- 升降控制：位置控制、点动控制、预设高度
- 传感器管理：ROS 节点启动/停止、录制、回放、状态监控
- 序列编排：基于 JSON timeline 的自动动作执行
- 仿真回退：Windows / macOS 默认仿真，Linux 可按运行模式切换
- Web 控制面：FastAPI + Vue 3 + WebSocket 实时广播

### 4.2 五层结构

```text
前端展示层
Vue / Pinia / WebSocket
    ↓
API 接入层
FastAPI HTTP / WebSocket
    ↓
服务编排层
HardwareManager / SequenceService / SensorControlService
    ↓
控制与设备层
chassis / damiao / lift / sensor / orchestrator
    ↓
物理接口层
CAN / ROS / Linux process
```

这个结构不是为了“看起来高级”，而是为了让每层只回答一个问题：

- 前端层：操作员怎么看、怎么点
- API 层：请求怎么进入系统
- 服务层：系统怎么统一调度
- 设备层：每类硬件怎么各自控制
- 物理层：CAN、ROS、子进程怎么交互

---

## 5. 当前代码入口在哪里

这是最实际的一部分，接手时先认清入口。

### 5.1 进程启动入口

- 根入口：`main.py`
- 后端入口：`web_backend/run.py`
- FastAPI 装配入口：`web_backend/app/main.py`

### 5.2 后端主线

- 鉴权边界：`web_backend/app/core/auth.py`
- 硬件总入口：`web_backend/app/core/hardware.py`
- HTTP API：`web_backend/app/api/http.py`
- WebSocket 主入口：`web_backend/app/api/websocket.py`
- WebSocket 命令注册：`web_backend/app/api/websocket_commands.py`
- 状态聚合：`web_backend/app/services/state.py`
- 状态广播：`web_backend/app/services/broadcast.py`
- 连接管理：`web_backend/app/services/websocket.py`
- 序列服务：`web_backend/app/services/sequence.py`
- 序列校验：`web_backend/app/services/sequence_validation.py`

### 5.3 设备与编排主线

- 底盘：`chassis/controller.py`
- 云台：`damiao/controller.py`
- 升降：`lift/controller.py`
- 传感器运行时：`sensor/core.py`
- 序列编排器：`orchestrator/core.py`

### 5.4 前端主线

- 根组件：`web_frontend/src/App.vue`
- 路由：`web_frontend/src/router/index.ts`
- WebSocket 客户端：`web_frontend/src/utils/websocket.ts`
- 硬件状态 store：`web_frontend/src/stores/hardware.ts`
- 传感器状态 store：`web_frontend/src/stores/sensors.ts`
- 关键页面：
  - `web_frontend/src/views/DashboardView.vue`
  - `web_frontend/src/views/ChassisView.vue`
  - `web_frontend/src/views/LiftView.vue`
  - `web_frontend/src/views/GimbalView.vue`
  - `web_frontend/src/views/SensorView.vue`
  - `web_frontend/src/views/SequenceManageView.vue`

---

## 6. 这个项目真正的方法是什么

### 6.1 设备模块先独立，再统一收口

`SimpleCar` 不是先写一个万能控制器，而是先拆成：

- `chassis/`
- `damiao/`
- `lift/`
- `sensor/`

然后再通过 `HardwareManager` 统一调度。

这背后的方法比代码本身更重要：

1. 每类设备先有自己的语义边界
2. 每类设备先能单独初始化、控制、查询、关闭
3. 再做统一聚合层

### 6.2 底层同步，外层异步

当前项目一个很实用的做法是：

- 底层设备模块尽量贴近控制逻辑
- 外层服务层统一暴露异步接口

这让 Python 在“设备控制 + Web 服务”场景下更容易落地，而不用强行把所有底层都异步化。

### 6.3 控制流和状态流必须分离

#### 控制流

```text
用户操作
→ HTTP / WebSocket 命令
→ 服务层
→ 设备模块
→ CAN / ROS / 子进程
```

#### 状态流

```text
硬件状态 / 传感器状态 / 序列状态
→ 状态聚合
→ WebSocket 广播
→ 前端 Store
→ 页面展示
```

这是控制系统和“遥控玩具脚本”的根本区别。

### 6.4 仿真模式必须是一等公民

这个项目最值得复制的方法之一就是：

- Windows / macOS 默认仿真可跑
- 没有真实硬件也能走主流程
- 测试默认可以依托仿真/假对象
- 真实模式和仿真模式共享一套主线架构

经验总结：

> 真实硬件是目标，仿真模式是开发入口；两者必须在同一套系统里，而不是两套平行实现。

### 6.5 运行模式提前定义，而不是后补

当前运行模式：

- `simulation`
- `auto`
- `real-strict`

这不是普通配置项，而是系统边界定义：

- 什么时候允许仿真兜底
- 什么时候必须连接真实硬件
- 什么时候缺少 token 必须拒绝启动

### 6.6 序列编排先求稳，不先追理论最优

当前序列编排采用开环速度预设，这不是“不会做闭环”，而是有意识的工程取舍：

1. 当前各执行器反馈模型并不统一
2. 先把时间线、停止语义、状态回流做完整
3. 先得到一个可验证、可演示、可维护的编排器

如果后续再升级，也应该是“稳定架构上的局部闭环”，而不是推倒重来。

---

## 7. 开发顺序应该怎么排

如果以后你要扩展这套系统，推荐顺序是：

### 第一步：先定义设备清单和运行边界

至少先回答：

1. 有哪些执行器和传感器
2. 哪些走 CAN，哪些走 ROS，哪些是 Linux 子进程
3. 哪些状态必须实时回流
4. 什么算仿真可用
5. 什么算真实部署可用

### 第二步：先做单设备模块

每类设备至少具备：

- 初始化
- 基本控制
- 状态查询
- stop/close
- enable/disable 或等价状态
- 仿真回退

### 第三步：再做统一服务层

服务层至少处理：

- 统一状态快照
- 统一启动/关闭
- 统一广播
- 统一超时与异常
- 统一序列执行入口

### 第四步：先做最小 API 边界

顺序建议：

1. `GET /api/state`
2. 主命令 WebSocket
3. 日志流
4. 页面级高级交互

### 第五步：最后把前端做成可信的操作台

前端重点不是“炫”，而是：

- 操作员能快
- 反馈能信
- 状态能看懂
- 失败能被看见

---

## 8. 当前版本的实际验证门槛

2026-10-21 在 macOS / Python 3.13 隔离环境：998 项测试通过，语句覆盖率 99.54%；Ruff、Pyright、前端门禁和真实服务冒烟通过。详细命令和平台限制见 [核验记录](docs/VERIFICATION_2026-10-21.md)，不要把它解释为实车或 Windows 已完成现场验收。

### 8.1 接手后自己复现

```bash
python tools/bootstrap.py --setup-only --dev
.venv/bin/python tools/check.py all
.venv/bin/python -m pip_audit
.venv/bin/python tools/audit_frontend.py
```

Windows 用 `start.bat --setup-only --dev` 和 `.\.venv\Scripts\python.exe`。真实设备另走 [部署验证](docs/DEPLOYMENT_VERIFICATION.md)。CI 与本地共用统一脚本，覆盖率下限 95%，Pyright 已是门禁。

---

## 9. 当前继续开发时最有价值的方向

1. 在 Windows runner 与真实 Gitee/Jenkins 中执行流水线并保存运行证据。
2. 完善 request ID、命令 pending/结果和手动/序列执行权仲裁。
3. 在真实 Jetson 上记录停止延迟、CAN 故障、恢复与开环误差，再决定控制优化。
4. 完善 Python 依赖锁定和目标平台兼容性，按期复审开发工具审计例外。

底盘 Gear 日志映射和缺失测试依赖已经修复，不再作为待办。详细优先级、验收条件见 [优化队列](docs/PROJECT_OPTIMIZATION_TODOLIST.md) 顶部。扩展时保留清晰分层和现有视觉设计；闭环改造需先明确反馈和时序契约。

---

## 10. 继续开发时最容易踩的坑

### 坑 1：把旧报告当成当前事实

当前仓库已经把文档分成了“当前有效文档”和“历史快照文档”。  
如果你还拿早期报告里的“WS 未鉴权”“type-check 失败”当现状，判断会直接跑偏。

### 坑 2：只改命令发送，不改状态回流

控制系统不只是能发命令，还必须让状态可信地回来。

### 坑 3：让前端直接决定硬件策略

前端只能负责交互，不能承担硬件策略、鉴权策略和运行模式策略。

### 坑 4：把仿真逻辑做成另一套系统

这样后面一定会漂移。

### 坑 5：以为“页面能打开”就等于系统正常

至少还要验证：

- `/api/state`
- `/ws`
- `/ws/logs`
- 一条真实控制命令
- 一条状态回流链路

### 坑 6：忽略 monkeypatch 友好的测试边界

WebSocket 相关重构时，要注意兼容测试对 `ws_api.manager` 和 `ws_api.hardware` 的 monkeypatch 访问方式。这个约束不漂亮，但很实际。

---

## 11. 后续接手者的最小工作流

### 11.1 改代码前

1. 先读 `README.md`
2. 再读 `AGENTS.md`
3. 再读本文件
4. 再读 `docs/RUNTIME_CONFIGURATION.md`
5. 再跑验证命令

### 11.2 改动时

1. 先确认这是高 ROI 收口，还是低价值重构
2. 优先改单一边界，不要跨层乱动
3. 改完后至少跑对应验证
4. 同步更新当前有效文档

### 11.3 合并前

至少确认：

1. 测试或最小验证通过
2. 文档没有和代码打架
3. 没把历史快照文档改成“伪当前文档”

---

## 12. 应避免的反模式

### 反模式 1：企业级空转式过度设计

对这类项目，上来就做过多抽象、过多配置、过多框架，收益很低。

### 反模式 2：真实模式和仿真模式两套系统

后续一定分叉。

### 反模式 3：前端成功提示不可信

如果发送失败、后端失败、超时都不显示，控制台就不可信。

### 反模式 4：只做控制，不做状态回流

这会让系统永远停在“会发命令”的层面，而不是“可观测控制系统”。

### 反模式 5：只写代码，不收部署边界

没有运行模式、认证、环境变量、部署文档的项目，很难真正交付。

---

## 13. 一页式速查版

以后接手同类项目时，先问自己这 12 个问题：

1. 设备边界是不是分清了
2. 控制流和状态流是不是分开了
3. 有没有统一状态模型
4. 仿真模式是不是一级能力
5. 真实模式是不是有明确门槛
6. 前端是不是只能通过后端控硬件
7. 命令失败是不是对操作员可见
8. stop/close/cleanup 语义是不是清楚
9. 序列编排是不是先求稳再求最优
10. API / WebSocket / 日志流边界是不是清楚
11. 文档有没有分“当前有效”和“历史快照”
12. 测试有没有覆盖命令路径、状态路径、失败路径

如果这 12 条大部分答不上来，说明你还没真正把项目学到手。

---

## 14. 最后一条建议

以后接手 `SimpleCar`，不要问“要不要把它重写得更高级”。  
先问：

> 现有这套系统的控制边界、状态边界、验证边界和部署边界，我有没有完全理解？

如果这个问题还答不上来，就先别重构。
