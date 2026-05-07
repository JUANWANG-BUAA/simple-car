# SimpleCar 项目优化执行总路线图

> 更新日期：2026-05-07
> 本轮依据：仓库现状、关键代码复核、全量 pytest、前端 type-check、前端 build
> 当前结论：项目已经达到“可演示、可答辩、可继续小步收口”的状态，不需要再做大规模重构。

---

## 一、本轮确认结果

### 已确认落地

- [x] HTTP 控制面已经接入鉴权边界，入口在 `web_backend/app/main.py` 与 `web_backend/app/core/auth.py`
- [x] `/ws` 与 `/ws/logs` 已支持 token 保护，并有对应测试覆盖
- [x] `sequence_validation.py` 已成为序列文件名与 timeline 内容的统一校验入口
- [x] `Orchestrator.load()` 已限制路径必须留在项目根目录内
- [x] `sensor/factory.py` 已使用双重检查锁统一传感器单例创建
- [x] `pytest.ini` 已存在，且已经配置 `pythonpath = .`、`testpaths = tests`、`asyncio_default_fixture_loop_scope = function`
- [x] 前端 `type-check` 当前通过
- [x] 前端生产构建当前通过
- [x] `SequenceService` 扩展测试已与当前状态回调契约对齐
- [x] `wsClient.send()` 失败时已统一发出 `send-failed` 事件
- [x] `SequenceManageView.vue`、`ChassisView.vue`、`LiftView.vue` 已补齐关键命令发送失败反馈

### 本轮验证结果

- [x] `python -m pytest tests -q`
  - 结果：`265 passed`
- [x] `npm.cmd run type-check`
  - 结果：通过
- [x] `npm.cmd run build`
  - 结果：通过
  - 备注：仍有 Sass legacy JS API deprecation 警告，以及 `vendor-three` 体积告警，但不阻塞当前交付

---

## 二、当前仍值得继续收口的问题

### P1：高 ROI，建议继续做

1. **前端后端错误结果统一可视化**
   - 当前已经补了“命令没发出去”的反馈
   - 但后端 `*.result`、通用 `error`、超时、busy、validation 结果还没有形成完整统一的命令生命周期体验
   - 建议下一步把 `pending / success / backend error / timeout` 做成统一前端模式

2. **底盘 Gear 调试日志映射不一致**
   - `chassis/controller.py` 里的调试字符串映射仍与 `chassis/enums.py` 的 `Gear` 枚举不一致
   - 这不会直接破坏运行，但会误导真实硬件调试和状态判断

3. **依赖声明仍不够明确**
   - `requirements.txt` 仍未显式写出 `pydantic`
   - 测试相关依赖也没有正式收口到独立开发依赖策略
   - 对本地复现和后续 CI 仍有轻微摩擦

4. **README 与部分旧文档仍有漂移**
   - README 仍保留旧的环境准备描述
   - 旧文档里仍存在“WS 未鉴权”“type-check 失败”“pytest.ini 不存在”等已经过时的结论

### P2：可以延后，不影响当前主线

1. **前端命令层继续抽象**
   - 可以把页面散落的 `sendCommand()` 再收成更统一的 composable 或 service
   - 但当前收益已经明显下降，不是马上必须做的事

2. **构建产物与大包进一步瘦身**
   - `vendor-three` 仍然较大
   - 当前已经做过首屏拆包与 preload 收口，继续深挖属于边际优化

3. **Sass 工具链升级**
   - 现在只是 deprecation warning
   - 不影响运行，但后面升级依赖时最好顺手处理

---

## 三、建议执行顺序

1. `fix/frontend-command-result-lifecycle`
   - 统一前端对 `*.result` / `error` / timeout / busy 的展示与状态清理

2. `fix/chassis-gear-log-mapping`
   - 修正底盘调试日志与 `Gear` 枚举不一致问题
   - 增加最小测试，避免把日志修复误做成协议修改

3. `chore/dependency-and-readme-refresh`
   - 显式补齐依赖声明
   - 刷新 README 与仍明显过时的说明文档

---

## 四、当前执行口径

1. 不再做大规模架构重写
2. 不再为“更炫”而重做前端
3. 继续坚持“小分支、小主题、快速验证、快速合并”
4. 优先做会直接降低演示风险、调试成本、交接成本的改动
5. 每个后续修复都应带最小验证，不接受“只改不验”

---

## 五、当前状态判断

- 这套系统已经不是“原型堆叠”
- 它已经具备明确的运行边界、控制链路、仿真回退、实时状态广播、序列编排和传感器管理能力
- 继续工作的重点应从“重写系统”切到“补最后一段高 ROI 收口”
