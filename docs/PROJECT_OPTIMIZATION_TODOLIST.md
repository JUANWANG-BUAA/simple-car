# SimpleCar 项目优化执行总路线图

## 当前交付与持续优化队列（2026-10-21）

本轮目标：完成安全契约审查与修复、设计型学习交接、Windows 仿真入口和可执行 CI/CD，以实际测试验证并分阶段提交到 Gitee。goal 用于本次持续工作，不代表后台定时优化服务。

已完成的代码与文档：

- [x] 审查并单独提交此前已有未提交改动；补齐发送失败、失联归属、看门狗/接管竞态、急停与序列错误传播回归。
- [x] 发送失败不更新“已发送”状态或转移运动归属；过期心跳不可复活租约；急停同时停止序列生产者。
- [x] 序列使用单调时钟；保留启动前 stop，空闲 stop 不污染下次；任务/发送失败阻断完成状态。
- [x] 显式 simulation 覆盖传感器环境探测，Linux 桌面仿真也不会启动 ROS。
- [x] 编写设计学习交接、面试追问、七天安排、Windows 快速启动和工程交付指南，统一文档入口与当前证据。
- [x] Windows `start.bat` + 跨平台 bootstrap，统一质量门禁、真实服务冒烟、带版本/哈希的交付包。
- [x] 升级存在安全公告的后端与前端工具链、补齐干净环境测试依赖；独立审计运行依赖，对无补丁的开发工具公告设置精确且到期的例外。
- [x] 配置 Windows/Linux GitHub 矩阵、质量门禁后的交付包、Gitee 可接入 Jenkinsfile。平台启用和远端结果仍需实际记录。

本轮证据见 [核验记录](VERIFICATION_2026-10-21.md)；指标不在历史章节重复更新。

| 优先级 | 下一项 | 验收条件与边界 |
|---|---|---|
| P1 | Windows 与 Gitee/Jenkins 首次远端运行 | 保存安装、全门禁、真实服务冒烟和产物记录；配置存在不算通过 |
| P1 | 手动/序列执行权仲裁 | 明确互斥与抢占策略，覆盖多浏览器、手动接管、急停后旧任务迟到；当前归属只约束手动心跳 |
| P1 | 前端命令 request ID 与完整结果反馈 | 成功/失败/超时/busy 对应具体请求，乱序与断连可恢复，避免发送成功被当作执行成功 |
| P1 | 真实设备兼容性与停止测量 | Jetson 隔离安装、CAN 断开/恢复、超时、关机、停止延迟和反馈来源有记录；无需靠仿真推断物理性能 |
| P1 | 到期审计例外 | 2026-11-21 前复审 GHSA-vfj7-8cjw-p6xm；补丁可用即升级并移除例外，新公告始终失败 |
| P2 | Python 依赖可重建与离线准备 | 按 Python / OS / ARM64 产生经验证的锁定或约束与 wheel 清单，保留校验和；当前 requirements 仍有范围依赖 |
| P2 | 时序与开环协调改进 | 先测周期抖动、负载和误差，再定义可达性/误差阈值，决定局部闭环，避免仅凭高覆盖率宣称同步精度 |
| P2 | 传感器严格策略一致性 | 明确真实 ROS 必须存在的部署策略与 fail-fast 契约；目前 real-strict 主要约束 CAN 与认证 |

`damiao-rust/` 仍为不可构建实验，不能计作交付。下面保留旧轮次原始记录，其中日期、行号、测试数字和“本轮”均属于历史。

---

## 历史迭代记录（截至 2026-08-05）


> 更新日期：2026-07-18
> 本轮依据：四路并行代码审查（web_backend / web_frontend / 硬件控制层 / sensor+log+依赖+测试），全部条目经读码验证
> 上一轮（2026-05-07）结论仍有效：项目可演示、可答辩；本轮在其基础上做全方位缺陷收口。
>
> **本轮执行结果（2026-07-18 当日完成）**：下列 P0、P1 及"本轮执行"组 P2 已全部修复并通过验证——
> `pytest` 423 passed 全绿（含原 2 个 Windows-only 测试修复）；前端 type-check / lint / stylelint / build 全部通过（lint 由 2 error 归零）。
> "暂缓"组条目未动，原因见各条目说明。
>
> **R2 设计与工程化轮（2026-07-21 完成）**：在缺陷收口之后，按 Serif Editorial Console（control-room / cool）规范与软件工程标准做第二轮：
> ① SensorView.vue 2686 行单体拆分为组合根（477 行）+ `components/sensor/` 四组件（SensorControlBar / SensorBriefing / RosGraphPanel / RecordingPanel），样式从纯 CSS 硬编码全量迁移到设计系统 token；
> ② SequenceManageView.vue 1235 行拆分为组合根（410 行）+ `components/sequence/` 三组件 + `types.ts`；
> ③ 字体刻度收敛（14/16/18/26px 等刻度外取值全部归入 13/15/17/22/29 token）；
> ④ 新增 `composables/useCommandSender.ts`，消除 Gimbal/Lift/Chassis/Sequence 四页重复的 sendCommand；
> ⑤ 序列校验从 web_backend 下沉到 `orchestrator/sequence_validation.py`（消除分层倒置，原 import 路径保留兼容 re-export）。
> 验证：pytest 423 passed；type-check / lint / stylelint / build 全绿；桌面端明/暗双主题 + 关键页面截图走查通过。

---

## 一、本轮验证基线

- `python -m pytest tests -q`：409 passed, 2 failed（2 个失败为 Windows-only 测试假设，本轮修复）
- `npm run type-check`：通过（但 DashboardView/SensorView 未加 `lang="ts"`，逃逸检查）
- `npm run lint`：**2 error**（`no-unused-expressions`，本轮修复）
- `npm run build`：通过（Sass legacy API 警告、vendor-three 体积告警仍在）

---

## 二、P0：安全/正确性（本轮必须修）

- [x] **P0-1 CAN 发送失败被吞，所有运动指令谎报成功**（含急停链路）
  - `chassis/controller.py:197→215`、`damiao/controller.py:395→397`、`lift/controller.py:415/449/480/512`
  - `can_utils.send_can_frame()` 失败已返回 False，但三层控制器全部丢弃，单例包装（`lift/__init__.py:73-82`、`damiao/__init__.py:96-106`）再吞成 None
  - 后果：`web_backend/app/core/hardware.py:487` 的 `emergency_stop()` 在总线断开时仍报告成功
  - 修法：控制器→单例→后端全链路返回/聚合布尔结果，急停任一失败时明确上报
- [x] **P0-2 传感器命令 pending 状态永久死锁（前端）**
  - `web_frontend/src/composables/useCommandLifecycle.ts:28-31`：`clearAllPendingCommands` 只清定时器不清 store 的 `pendingCommand`
  - 用户在 sensor.start（75s 超时）期间切页后，所有传感器按钮静默失效，只能刷新页面
  - 修法：一行——`clearAllPendingCommands` 内 `config.setPendingCommand(null)`

---

## 三、P1：逻辑缺陷（本轮修）

### 硬件控制层

- [x] **P1-H1 damiao 仿真循环每个电机每拍更新两次**（`damiao/controller.py:414`，`self.motors` 双键同对象未去重）→ 仿真速度为命令值 2 倍
- [x] **P1-H2 damiao 默认速度单位混乱**（`damiao/__init__.py:67`）：显式 velocity 按度/秒换算，缺省 `_vel_default=0.5` 却是弧度/秒（≈28.6°/s），差 57 倍；`velocity=0` 被 falsy 吞掉
- [x] **P1-H3 lift 自定义速度在驱动器上驻留不恢复**（`lift/controller.py:408/442/476`）：维护 `_last_sent_speed`，速度变化才发帧
- [x] **P1-H4 lift RELATIVE 模式 stop 发"相对移动 0"不可靠**（`lift/controller.py:511-514`）：改用 controlword halt 位；并在文档注明
- [x] **P1-H5 chassis brake 参数从未写入 CAN 帧**（`chassis/controller.py:154/190`）：刹车指令静默无效；按协议编入字节，无该字段则删参数
- [x] **P1-H6 chassis 车轮速度解析无符号扩展**（`chassis/controller.py:392-395`）：倒车可能被解析为 ~4046（40 m/s），里程计报废——**需对照底盘协议手册核实编码后修**
- [x] **P1-H7 Gear 调试标签残留 `0:"N"`**（`chassis/controller.py:35`）：非法原始值 0 静默显示为 N，掩盖异常数据；旧映射漂移已在 5df8d65 修复，AGENTS.md 条目过期需更新
- [x] **P1-H8 编排器初始定位期间 stop 被误报为超时错误**（`orchestrator/core.py:328-349`）：返回错误前先查 `_stopped`
- [x] **P1-H9 编排器开环速度向下取整**（`orchestrator/core.py:483-485`）：`int()` 改 `math.ceil`，否则到位系统性晚于时间线

### 后端

- [x] **P1-B1 畸形 payload 直接掐断控制 WebSocket**（`web_backend/app/api/websocket.py:224`）：`ensure_data_dict` 在 try 外，校验异常断开整个连接而非回错误帧
- [x] **P1-B2 WS token 走 query string 被 uvicorn 访问日志记录**（`websocket_runtime.py:14-18`）：自定义日志配置抹掉 query string，部署文档标注
- [x] **P1-B3 传感器长操作饿死所有运动命令**（`services/sensor_control.py:37-42` + `core/hardware.py:192-220`）：60s sensor 命令与运动命令共用全局锁且锁获取无超时；sensor 与 CAN 无共享资源，拆独立锁
- [x] **P1-B4 Python 3.10 下 lifespan 关断超时异常逃逸**（`main.py:93-97` + `hardware.py:159-184`）：3.10 中 `asyncio.TimeoutError ≠ TimeoutError`，补元组捕获
- [x] **P1-B5 日志读取端点同步读全文件 + offset 无上限**（`api/http.py:71-81` + `services/logs.py:75-90`）：大 offset 可拖垮事件循环/内存；加上限并走 executor
- [x] **P1-B6 sequence.stop 与任务启动竞态丢停止信号**（`services/sequence.py:146-163`）：stop 落在 create_task 与 `_running=True` 之间时干等 5s 后超时，序列继续跑完
- [x] **P1-B7 手动 chassis.move 无速度上限**（`websocket_payloads.py:117-125`）：控制器仅按 65.5 m/s 截断，序列校验却是 0–2.0 m/s；WS 层对齐 2.0 m/s

### 前端功能

- [x] **P1-F1 急停按钮零可见反馈**（`App.vue:351-355,193`、`stores/hardware.ts:67-71`）：结果只写无人消费的 `hardware.logs`；接 toast
- [x] **P1-F2 同一错误双重 toast**（`App.vue:254-294` 与各视图 handler 重复弹窗）：App 层只兜底无人认领的结果，recover 加入跳过清单
- [x] **P1-F3 实时日志"暂停"实为丢弃**（`stores/logStream.ts:23-38`）：暂停期日志永不补回但 UI 暗示已排队；缓存后 flush 或改文案
- [x] **P1-F4 移动端断点 JS/CSS 不一致**：JS 768px（`App.vue:297`）vs SCSS mixin 640px（`mixins-v2.scss:377`），641–768px 布局错乱；统一为 768px（改动面最小）
- [x] **P1-F5 云台/升降 recover 无超时兜底**（`GimbalView.vue:240-249`、`LiftView.vue:291-300`）：结果帧丢失则按钮永久禁用；加 30s 超时复位
- [x] **P1-F6 日志搜索滚动定位错误**（`LogsView.vue:347-359`）：正序 findIndex 用于倒序 DOM，目标行错位
- [x] **P1-F7 日志下载文件名 undefined + 排序无效**（`LogsView.vue:364-374,200`）：误用 `name`/`mtime` 字段，实际返回 `file`
- [x] **P1-F8 底盘页卸载/断连不发停止**（`ChassisView.vue:169-209`）：底盘运动是后端锁存，按住方向键切页/关标签后车辆持续运动（安全相关）；onUnmounted 补发 chassis.stop
- [x] **P1-F9 lint 质量门红**：2 个 `no-unused-expressions`（`ChassisView.vue:170`、`LiftView.vue:246`）

### sensor 模块

- [x] **P1-S1 replay 管道死锁**（`sensor/runtime.py:46-48` + `core.py:555`）：`rosbag play` stdout PIPE 无读者，写满 64KB 后回放停摆；改 log_path 落盘或 DEVNULL
- [x] **P1-S2 `_real_start` 异常路径泄漏已启动进程**（`sensor/core.py:399-401`）：except 分支补 `_real_stop()` 兜底（防递归）
- [x] **P1-S3 bridge 采样线程无异常保护 + 健康检查盲区**（`bridge_runtime.py:242-249,91-94`）：线程静默死亡后 is_healthy 仍报健康；循环包 try/except，is_healthy 纳入线程存活
- [x] **P1-S4 `close()` 并发竞态**（`sensor/core.py:769-797`）：第二个调用者在资源未释放时提前返回；清理全程持锁或 Event 等待
- [x] **P1-S5 replay 无重复启动防护**（`sensor/core.py:533-561`）：覆盖句柄产生孤儿 rosbag play；启动前查存活，sim 分支对称补判断

---

## 四、P2：健壮性/可维护性（本轮选做高 ROI 项）

### 本轮执行

- [x] requirements.txt 显式声明 `pydantic>=2,<3`，统一 LF 行尾；新建 `requirements-dev.txt`（pytest、pytest-asyncio≥0.23）
- [x] pytest.ini 加 `asyncio_mode = auto` 防新增异步测试静默跳过
- [x] 修复 2 个 macOS 失败测试（`test_p0_safety_hardening.py:154` SIGBREAK 平台守卫；`test_log_service.py:133` 或更深防御——`logs.py` 拦截 Windows 风格绝对路径，跨平台一致）
- [x] `log/core.py`：`error()` 走 `_log` 统一镜像/计数（:386）；`state()/sensor()` None 防护（:408/427）；`close()` 关闭并摘除 logging FileHandler（:327）；CAN flush 线程异常告警（:287）
- [x] `sensor/models.py:36` 补 `SensorStatus` import 删 noqa；`sensor/system_monitor.py:31` psutil 缺失 warning 走节流
- [x] `sensor/runtime.py:186` 日志路径锚定项目根而非 CWD；`runtime.py:82-85` kill 末尾 wait 捕获 TimeoutExpired；`ros_query.py` 删冗余 except 与 `_get_topic_info` 死代码
- [x] `orchestrator/core.py:437-447` 去掉 `wait+cancel` 死代码伪装（with 块退出仍 wait=True）
- [x] `damiao/controller.py:284-288` 帧解析补 DLC 长度检查；`damiao/__init__.py:63-64` roll 限幅改 ROLL_MIN/MAX；`_sim_loop` 持锁 sleep 移出锁
- [x] `chassis/controller.py:448-450` `get_wheels()` 深拷贝内层 dict；`:169-174` Gear.R 负速度处理对称化
- [x] `lift/controller.py:394/428` `distance<=0` 直接返回（不再静默 1mm）；`lift/__init__.py:126` close 默认 disable_on_close 与安全警告的矛盾加注释或改默认
- [x] 后端契约一致性：`http.py:188-194` save 序列校验失败改 400；`sensor_control.py:79`/`http.py:310-314` 录制文件夹类型标注更正；`websocket.py:50-72` 认证 setup 失败补 disconnect；`websocket.py:239`/`http.py:163` 对外错误文案通用化
- [x] 后端死代码清理：`websocket.py:242-262`、`log_stream.py:208-255`、`http.py:325`
- [x] 前端：删除死代码 `stores/settings.ts`、`hardware.logs`、`mixins.scss`；`LogsView`/`DashboardView`/`SensorView` 补 `lang="ts"` 与类型；toast 去重节流；number 输入清空校验（`Number.isFinite`）；HTTP 列表加载失败 toast；replay 未选 bag 禁用；router 加 404 catchAll；`/ws/logs` 1008 停止重连
- [x] 前端设计一致性：SensorView scoped 样式接入设计系统 token（radius/duration/字号/间距）；删除四页重复的 `.page-heading` 死 CSS；升降范围文案三处统一；Dashboard 升降进度条支持负值；移动端急停按钮补 aria-label；可点击 div 补键盘可达（seq-item/file-item/folder-card/tree-header）；dpad 补键盘事件；`--text-quaternary` 对比度提升；ToastContainer z-index 走 token；Button 文字色走 `--text-inverse`

### 暂缓（需外部输入或边际收益低）

- P1-H6 依赖底盘协议手册（编码格式未确认前不动解析）
- `_broadcast_base.py` start 重入泄漏、`services/websocket.py:125` 单例无锁、`sequence_validation` 分层倒置、`sys._log_broadcaster` hack：当前无实际触发路径，记录备查
- `bridge_runtime.py` socket 文件权限/多实例（本地面、低风险）
- `updater.py` 锁释放/广播线程边缘竞态（窗口极小）
- vendor-three 瘦身、Sass 工具链升级、前端命令层进一步抽象（收益边际）
- SensorView 全面重构（2686 行单文件拆分）——本轮只做 token 对齐，不做结构重写

---

## 五、执行分组（本轮）

| 组 | 范围 | 内容 |
|----|------|------|
| G1 | `chassis/ damiao/ lift/ orchestrator/ can_utils.py` | P0-1 发送结果传播 + P1-H1~H9 + 对应 P2 |
| G2 | `web_backend/` | P1-B1~B7 + 急停失败上报消费 + 对应 P2 |
| G3 | `web_frontend/` | P0-2 + P1-F1~F9 + 设计一致性 P2 |
| G4 | `sensor/ log/ requirements* pytest.ini tests/` | P1-S1~S5 + 依赖/测试/日志 P2 |

跨组契约：硬件控制器与单例的运动/停止方法返回 `bool`（全部帧发送成功）；后端 `emergency_stop` 聚合并上报失败。

---

## 六、当前执行口径

1. 不做大规模架构重写；每个修复保持最小 diff
2. 每项修复必须带验证（相关测试 + 全量 pytest / type-check / lint / build 收尾）
3. 需协议手册确认的项（H5/H6）只做防御性处理并显式标注，不盲改协议字节
4. 历史文档冲突以代码与本文件为准
