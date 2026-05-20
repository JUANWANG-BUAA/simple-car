# SimpleCar 维护与拓展 TodoList

> 更新日期：2026-05-20
> 当前策略：不做一次性大重写，先把高频变更点拆成稳定接口，再逐步收口后端边界。

## 已完成

- [x] 传感器页面刷新后立即拉取 `/api/sensors/status`，并在 WebSocket 重连后重新订阅状态。
- [x] 传感器慢命令使用更长超时，避免 start / stop / kill_all 被误判为失败。
- [x] 云台和升降新增 `recover(driver)` / `recover(bus)` 操作入口。
- [x] 前端质量门禁补齐 ESLint、Stylelint、Prettier、type-check、build 的统一报告。
- [x] 底盘仿真日志档位映射收口，避免 `Gear=?` 误导调试。
- [x] 总览页排版收紧纵向空白、放宽横向信息密度。
- [x] 传感器命令生命周期抽成 `useCommandLifecycle`。
- [x] 传感器状态恢复和 WebSocket 重订阅抽成 `useSensorStatusSync`。

## P0：维护稳定性

- [ ] 在真实 Jetson / 车端跑完整冒烟清单，确认仿真测试结论可以落到实际硬件。
- [ ] 记录一次真实设备 `recover(driver)` 与 `recover(bus)` 的日志样本，确认哪些故障能恢复、哪些必须人工干预。
- [ ] 把传感器页模板继续拆成展示组件：
  - `SensorResourceStrip.vue`
  - `SensorLifecyclePanel.vue`
  - `SensorRecordingPanel.vue`
  - `SensorRosGraphPanel.vue`
- [ ] 把云台、升降的 recover 命令接入通用 `useCommandLifecycle`，让 pending / timeout / error 反馈一致。

## P1：拓展能力

- [ ] 为新增传感器类型建立配置化描述，避免继续在页面和后端中手写节点名称。
- [ ] 为录制参数预留结构化配置入口，例如 bag 目录、录制格式、是否循环回放。
- [ ] 将 ROS graph 的 nodes/topics/processes 展示组件化，后续可以复用到诊断页。
- [ ] 为 `SensorView.vue` 拆分后的组件补静态契约测试，防止移动端和暗色主题回退。

## P2：后端边界整理

- [ ] 检查 `web_backend/app/core/hardware.py` 的职责膨胀，只保留统一硬件入口，不继续堆页面语义。
- [ ] 检查 `sensor_control.py` 与 `sensor_broadcast.py` 的职责，控制命令和状态广播保持分离。
- [ ] 将 recover 的语义和日志字段稳定下来，后续可以给前端显示“恢复级别、耗时、失败原因”。
- [ ] 明确真实硬件模式下的失败返回格式，前端只依赖结构化错误，不依赖日志文本。

## 暂不做

- 不重写底层 CAN 控制模块。当前更需要真实设备验证和恢复边界确认。
- 不把仿真和真实硬件拆成两套产品路径。它们必须共享同一套 API 和主流程。
- 不为视觉效果重做整套前端设计。当前重点是操作可靠性、状态可信度、维护边界。
