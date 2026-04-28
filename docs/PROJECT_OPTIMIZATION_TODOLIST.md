# SimpleCar 项目优化执行总路线图

> 更新日期：2026-04-28  
> 本轮依据：`AGENTS.md`、`CLAUDE.md`、现有质量报告、核心代码复核、全量 pytest、前端 type-check。  
> 当前结论：4 月 24 日 P0 的大部分后端安全硬化已落地，但仍存在控制面访问、前端命令可靠性、测试门禁、底层 sequence 边界和硬件状态一致性等亟需收口的问题。

---

## 一、本轮复核结果

### 已确认完成或基本完成

- [x] WS/HTTP 的 sequence 文件名入口已使用 `normalize_sequence_filename()`，可拒绝路径穿越和非 `.json`。
- [x] sequence timeline 内容已由 `validate_and_normalize_sequence_data()` 统一校验，覆盖空 timeline、time 起点/单调性、车速/转向/云台/升降范围。
- [x] `SequenceService.start_background()` 已做启动前预校验，并通过 `_start_lock` 避免并发启动。
- [x] `SequenceService.stop()` 已等待后台 task 终态，并在超时后抛出明确错误。
- [x] 已新增 `SIMPLECAR_HARDWARE_MODE=simulation|auto|real-strict`，并在 `/api/state` / WS `get_state` 暴露运行时硬件模式。
- [x] `sensor` 单例已迁移到 `sensor/factory.py`，使用双重检查锁创建。
- [x] CORS 不再默认 `["*"]`，默认只允许本机开发/生产端口，可通过 `SIMPLECAR_ALLOWED_ORIGINS` 配置。

### 本轮验证

- [x] `python -m pytest tests/test_sequence_validation.py tests/test_sequence_service_lifecycle.py tests/test_websocket_command_registry.py tests/test_p0_safety_hardening.py -q`
  - 结果：52 passed
- [x] `python -m pytest tests -q`
  - 结果：156 passed
  - 警告：`.pytest_cache` 写入被拒绝；`pytest-asyncio` 未显式配置 `asyncio_default_fixture_loop_scope`
- [ ] `npm.cmd run type-check`
  - 结果：失败
  - 直接原因：`src/App.vue` 中 `checkNetwork` 未使用，触发 `noUnusedLocals`

### 仍然属实的关键问题

1. **WebSocket 控制面仍无认证。** `/ws` 和 `/ws/logs` 可直接连接；`/ws` 能发送急停、底盘、云台、升降、sequence、sensor 控制命令。对数据采集车这类工业控制系统，这是当前最高优先级安全缺口。
2. **底层 `Orchestrator.load()` 仍接受绝对路径和当前目录相对路径。** WS/HTTP 已收口，但底层 API 仍可绕过“只加载项目根目录合法 sequence 文件”的边界；未来调用方一旦直接传入外部路径，风险会重新出现。
3. **前端命令发送失败处理不一致。** `wsClient.send()` 仍只返回 boolean；`App.vue`、`GimbalView.vue`、`SensorView.vue` 有部分处理，但 `SequenceManageView.vue`、`LiftView.vue`、`ChassisView.vue` 等关键控制仍有未检查返回值的调用。
4. **前端缺少统一后端错误消息处理。** 后端已有 command `.result` 和错误 payload，但前端没有统一 command result/error 入口，用户可能无法稳定看到 validation、busy、timeout、runtime 错误。
5. **质量门禁没有仓库化。** 仓库仍没有 `pyproject.toml` / `pytest.ini`；`pydantic`、`pytest`、`pytest-asyncio` 未在 `requirements.txt` 显式声明；大量测试仍有 `sys.path.insert()`。
6. **前端类型检查当前失败。** `npm.cmd run type-check` 被 `src/App.vue(206,16)` 的未使用函数阻断，说明前端变更尚未形成稳定门禁。
7. **底盘 Gear 日志映射仍与枚举不一致。** `Gear` 为 `P=1,R=2,N=3,D=4`，但 `chassis/controller.py` 的调试日志映射仍使用 `{0:N,1:R,2:D,3:P}`。目前主要影响日志/状态可读性，但会误导调试真实硬件。
8. **生产部署安全默认值仍需明确。** CORS 默认已收紧，但未形成“生产必须设置允许源、认证 token、反向代理限制”的启动检查或部署验收标准。

---

## 二、近期优先级

### P0：必须优先处理

1. **WebSocket 控制面认证与访问边界**
   - 为 `/ws` 增加最小 token 校验，token 从环境变量读取。
   - `/ws/logs` 至少支持同一套 token 或限制为本机/内网可信来源。
   - 未配置 token 时，开发模式可允许本机，生产/`real-strict` 必须 fail closed。
   - 所有拒绝连接都要有明确 close code 和后端日志。

2. **底层 sequence 文件边界闭环**
   - `Orchestrator.load()` 不再接受任意绝对路径。
   - 统一通过项目根目录下合法 sequence 文件名解析。
   - 明确是否强制 `seq*.json`：若继续允许普通 `.json`，文档和测试必须同步；若按旧目标强制 `seq`，WS/HTTP/orchestrator 三处都要一致。
   - 保留测试需要的临时文件能力时，应使用显式 test helper 或受控参数，不默认开放生产路径。

3. **前端关键命令发送失败统一反馈**
   - `wsClient.send()` 失败时触发统一 `send-failed` 事件，携带 command type。
   - `SequenceManageView.vue`、`LiftView.vue`、`ChassisView.vue` 补齐返回值处理。
   - 优先覆盖急停、sequence run/stop、底盘移动/停止、升降移动/停止、sensor start/stop/record。

4. **前端后端错误/result 统一处理**
   - 对 `*.result` 建立轻量 handler，而不是各页面散落处理。
   - 统一展示 validation、already running、timeout、runtime error。
   - sequence stop 超时、sequence run validation failure 必须可见。

5. **质量门禁仓库化**
   - 增加 `pytest.ini` 或 `pyproject.toml`，配置 `pythonpath = .`、`testpaths = tests`、`asyncio_default_fixture_loop_scope = function`。
   - 显式声明 `pydantic`、`pytest`、`pytest-asyncio`。
   - 清理测试文件中的重复 `sys.path.insert()`。
   - 修复 `.pytest_cache` 权限/路径问题，确保本机和 CI 都能无警告运行。
   - 修复前端 type-check 当前失败项。

### P1：P0 后紧跟

1. **底盘状态与日志一致性**
   - 修复 `chassis/controller.py` 中 Gear 字符串映射。
   - 增加覆盖 `Gear.P/R/N/D` 的状态/日志映射测试。
   - 确认 CAN 帧编码仍与硬件协议一致，不把日志修复误改成协议变更。

2. **生产部署安全检查**
   - 在 `real-strict` 下检查 `SIMPLECAR_ALLOWED_ORIGINS`、WS token、绑定地址策略。
   - 文档化 nginx/basic auth 或 token 的推荐部署方式。
   - 对 `/api/emergency_stop` 等 HTTP 控制接口评估同等认证策略。

3. **前端类型和数据模型收敛**
   - 减少 `any` / `unknown as Record<string, unknown>` 的散落使用。
   - 为 WS command/result 建立最小 TypeScript 类型。
   - 修复页面 `.toFixed()`、空值和后端字段缺失的统一格式化风险。

4. **静态构建产物边界**
   - 明确 `web_backend/app/static` 是否纳入版本管理。
   - 若纳入，建立构建前后检查；若不纳入，更新 `.gitignore` 和部署说明。
   - 避免开发 UI 改动和生产 bundle 改动混在同一任务里。

5. **日志与异常处理清理**
   - 对 `except Exception: pass` 做分级处理：保留可接受的关闭路径静默，其他路径至少 debug/warning。
   - 清理 PowerShell profile 执行策略噪声对本地命令输出的影响。

### P2：暂缓但应记录

1. 完整前端 command lifecycle（pending、ack、timeout、retry）。
2. 更完整的前端设计系统和组件抽象。
3. README、AGENTS、CLAUDE、历史报告的统一同步。
4. ROS 真实环境手动验证脚本标准化。
5. 日志 UI 性能优化和 ANSI/HTML 渲染边界测试。

---

## 三、建议执行顺序

1. `fix/ws-auth-control-plane`
   - 增加 `/ws` token 校验。
   - 覆盖无 token、错误 token、正确 token、开发本机例外、`real-strict` fail closed。

2. `fix/orchestrator-sequence-boundary`
   - 收口 `Orchestrator.load()` 路径策略。
   - 补 direct orchestrator 调用的路径穿越/绝对路径测试。

3. `fix/frontend-command-feedback`
   - 在 `wsClient` 增加 `send-failed` 事件。
   - 补齐 Sequence/Lift/Chassis 页面关键命令失败反馈。

4. `chore/test-quality-gate`
   - 增加 pytest 配置和显式测试依赖。
   - 清理 `sys.path.insert()`。
   - 修复 pytest 缓存警告和 pytest-asyncio 配置警告。

5. `fix/frontend-typecheck`
   - 修复 `App.vue` 未使用函数。
   - 将 `npm.cmd run type-check` 纳入常规验收。

6. `fix/chassis-gear-state-log`
   - 修正 Gear 映射。
   - 补最小测试，避免协议编码被误改。

---

## 四、验收标准

### P0 验收

1. 未授权客户端不能连接 `/ws` 发送控制命令。
2. `real-strict` 下未配置控制面认证时，后端启动或 WebSocket 接入必须明确失败。
3. `Orchestrator.load()` 不能通过绝对路径或路径穿越加载任意 JSON。
4. 非法 sequence JSON 在入口被拒绝，不进入硬件执行路径。
5. WebSocket 断开时，前端关键控制命令都有可见失败反馈。
6. 后端返回 validation/busy/timeout/runtime error 时，前端能稳定展示。
7. 项目根目录运行 `python -m pytest tests -q` 无失败，且不出现配置类警告。
8. `npm.cmd run type-check` 通过。

### P1 验收

1. Gear 日志/状态显示与 `Gear` 枚举一致。
2. 生产部署文档明确 CORS、WS token、HTTP 控制接口暴露边界。
3. `requirements.txt` 明确区分运行依赖和测试依赖，避免依赖 FastAPI 传递安装 `pydantic`。
4. 前端静态构建产物的版本管理策略明确，`git status` 不再长期混杂过期 bundle 删除和新 bundle 新增。

---

## 五、执行口径

1. 当前不做大规模重构。
2. 当前不做完整前端 command layer，先完成失败反馈和错误可见性。
3. 当前不做历史文档大清理，只同步会影响近期执行判断的文档。
4. 每个分支只处理一个已核实问题。
5. 每个 P0 修复必须带最小自动化测试。
6. 涉及真实硬件行为的改动必须区分“协议编码变更”和“日志/状态显示变更”。
