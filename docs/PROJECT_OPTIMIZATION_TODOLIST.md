# SimpleCar 项目优化执行总路线图

> 更新日期：2026-04-24  
> 依据：本轮只根据已复核代码确认的问题排序；非必要优化暂不进入近期主线。

---

## 今日进展（2026-04-24）

- [x] 已创建分支：`fix-sequence-input-boundary`
- [x] P0-1 第一阶段已落地：统一 WS/HTTP 的 sequence 文件名边界校验（共享校验函数）
- [x] 已补最小回归测试：`tests/test_websocket_command_registry.py`、`tests/test_sequence_validation.py`
- [x] P0-1 第二阶段已落地：timeline schema/范围校验前置到 HTTP + Orchestrator + SequenceService 入口
- [x] P0-2 已落地：新增 `SIMPLECAR_HARDWARE_MODE=simulation|auto|real-strict`，策略下发到 chassis/damiao/lift 单例初始化路径，并在 `/api/state` + `get_state` 返回 `hardware_mode`
- [x] P0-3 已落地：`SequenceService.stop()` 在发出 stop 后等待后台 task 终态，支持超时错误；补充 run/stop/run 与 stop 超时测试

---

## 一、复核结论

本次 review 覆盖了 `chassis/`、`damiao/`、`lift/`、`orchestrator/`、`web_backend/`、`web_frontend/`、`tests/` 和依赖配置。结论是：旧路线图的大方向基本正确，但近期应进一步收窄，只处理已经在代码中确认、且会影响真实硬件安全或序列执行正确性的事项。

已确认属实的问题：

1. **WebSocket sequence 文件边界和契约校验不足。**  
   `web_backend/app/api/websocket.py` 的 `_validate_sequence_run()` 只校验 `file` 是非空字符串；随后直接传给 `HardwareManager.start_sequence()`。`orchestrator/core.py` 的 `Orchestrator.load()` 接受绝对路径，并会搜索多个目录。HTTP 侧 `get_sequence/save_sequence` 会取 `Path(file).name`，但 WS 侧没有同等边界。

2. **生产硬件模式策略没有统一入口。**  
   `chassis / damiao / lift` 控制器已有 `auto_sim_fallback` 参数，且测试覆盖了 `False` 时抛错。但全局单例创建仍未传入该策略：`chassis.__init__`、`damiao.__init__`、`lift.__init__` 都直接创建控制器。`HardwareManager._do_initialize()` 只是触发 `_get_instance()`，没有 `simulation / auto / real-strict` 的应用级策略。

3. **SequenceService stop/run 生命周期没有闭环。**  
   `SequenceService.start_background()` 已经追踪 `_task`，但 `stop()` 只调用 `orchestrator.stop()` 并把 `_running=False`，没有等待后台 `run()` task 真实完成。`run()` 又通过 executor 执行 `orchestrator.run()`，存在 UI 认为停止但后台尾部仍在收尾的状态窗口。

4. **前端命令发送失败仍可能静默。**  
   `web_frontend/src/utils/websocket.ts` 的 `send()` 返回 boolean；大量页面直接调用 `wsClient.send()` 且不处理返回值。该问题属实，但不应抢占后端 P0 修复顺序。

5. **质量门禁没有仓库化。**  
   仓库没有 `pyproject.toml / pytest.ini`；多处测试文件手动 `sys.path.insert()`；`requirements.txt` 使用了 `pydantic` 但未显式声明，`pytest` 仍是注释依赖。

暂不作为近期主线的问题：

1. 完整前端 command layer。
2. 前端 `.toFixed()` 和空值格式化统一。
3. README 和历史文档大清理。
4. 日志 UI、ANSI/HTML 渲染、仓库生成物清理。
5. `sensor/` 真实 ROS 环境手动验证脚本标准化。

---

## 二、近期优先级

### P0：先做

1. **收口 WS sequence 文件边界与 schema 校验**
   - 只允许项目根目录下合法 `seq*.json`。
   - WS `sequence.run`、HTTP `get_sequence/save_sequence`、`Orchestrator.load()` 共用同一套文件名和 timeline 校验。
   - 校验 timeline 非空、time 单调、car/gimbal/lift 字段类型和范围。
   - 非法输入必须在入口处返回 validation error，不进入 orchestrator。

2. **建立应用级硬件模式策略**
   - 新增 `SIMPLECAR_HARDWARE_MODE=simulation|auto|real-strict` 或等价配置。
   - Windows 默认 `simulation`。
   - 开发环境可用 `auto`。
   - 真实车部署必须能启用 `real-strict`，禁止 CAN 初始化失败后静默仿真。
   - 启动日志和 `/api/state` 暴露当前硬件模式及 degraded 状态。

3. **收口 SequenceService stop/run 生命周期**
   - `stop()` 调用 `orchestrator.stop()` 后等待 `_task` 到达终态。
   - 设置合理超时，超时返回明确状态。
   - `_on_task_done()` 不只记录异常，还要保证最终状态可广播。
   - shutdown 先停止 sequence，再关闭硬件。

### P1：跟随 P0 补齐

1. **最小质量门禁**
   - 添加 `pyproject.toml` 或 `pytest.ini`。
   - 统一 `pythonpath = .` 和 `testpaths = tests`。
   - 显式声明 `pydantic`、`pytest`、`pytest-asyncio`。
   - 移除测试文件中的重复 `sys.path.insert()`。

2. **sequence 相关错误格式统一**
   - WS/HTTP 对 validation、busy、runtime、timeout 使用稳定结构。
   - 前端能可靠展示后端返回的 sequence 错误。

3. **前端发送失败最小处理**
   - 暂不做完整 command layer。
   - 先让 `wsClient.send()` 失败时触发统一事件或 toast。
   - 优先覆盖 emergency、sequence、sensor 这些关键命令。

### P2：暂缓

1. 完整前端 command layer 和 pending lifecycle。
2. 页面状态格式化、`.toFixed()` 空值保护。
3. README、AGENTS、CLAUDE、历史报告同步。
4. 日志 UI 性能和编码清理。
5. 仓库生成物和静态构建产物边界整理。

---

## 三、建议执行顺序

1. `fix/sequence-input-boundary`
   - 先补 WS sequence 路径边界。
   - 抽出最小 `SequenceValidator` 或等价函数。
   - 增加 WS/HTTP/orchestrator 入口测试。

2. `fix/hardware-mode-policy`
   - 加应用级硬件模式策略。
   - 把策略传入三个全局硬件单例创建路径。
   - 在 state 和日志中暴露实际模式。

3. `fix/sequence-lifecycle`
   - 修改 `SequenceService.stop()` 等待后台 task 完成。
   - 加 run/stop/run、stop 超时、shutdown 停序列测试。

4. `chore/test-entrypoint`
   - 固化 pytest 入口和依赖声明。
   - 清理测试路径 hack。

5. `fix/frontend-send-failure`
   - 只做发送失败最小反馈，不展开完整前端 command layer。

---

## 四、验收标准

### P0 验收

1. WebSocket 不能通过绝对路径或路径穿越加载 sequence。
2. 非法 sequence JSON 在入口被拒绝，不进入 `Orchestrator.run()`。
3. `real-strict` 下 CAN 初始化失败会阻止启动或返回明确失败状态。
4. `auto` 下 CAN 初始化失败必须显示 degraded/simulation，而不是伪装成 real。
5. sequence stop 后后台 task 可回收，连续 run/stop/run 不出现状态乱序。

### P1 验收

1. 项目根目录可直接运行 `pytest -q`，不需要手动设置 `PYTHONPATH`。
2. `requirements.txt` 明确声明运行期依赖和测试依赖。
3. 前端关键控制命令发送失败有可见反馈。

---

## 五、执行口径

1. 当前不做大规模重构。
2. 当前不做完整前端 command layer。
3. 当前不做文档大清理。
4. 每个分支只处理一个已核实问题。
5. 每个 P0 修复必须带最小自动化测试。
