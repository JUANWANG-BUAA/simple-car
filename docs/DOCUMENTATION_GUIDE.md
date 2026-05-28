# SimpleCar 文档导航与时效说明

本文档用于回答两个问题：

1. 哪些文档反映的是当前可运行系统
2. 哪些文档只是历史阶段报告，不能直接当作当前结论

---

## 1. 当前有效文档

下表这些文档应优先阅读。主线仓库边界仍以 `2026-05-07` 的验证基线为准，ROS bridge / KITTI 录制链补充说明更新于 `2026-05-28`。

| 文档 | 用途 | 何时阅读 |
|------|------|----------|
| `README.md` | 项目入口、启动方式、当前状态判断 | 第一次接触仓库时 |
| `ROS_BRIDGE_DEPLOYMENT.md` | 当前 ROS bridge、VM 调试、工控机最小改动 | 需要联调 ROS topic / KITTI 录制时 |
| `AGENTS.md` | 代码结构、模块职责、约定 | 需要进入代码前 |
| `SIMPLECAR_DEVELOPMENT_SKILL.md` | 接手开发必读的方法与项目实际边界 | 希望真正学会这套系统时 |
| `docs/RUNTIME_CONFIGURATION.md` | 运行模式、认证、环境变量 | 部署或实车联调前 |
| `docs/ROS_BRIDGE_MIN_DEPLOYMENT.md` | bridge 变量、输出目录、排障命令 | 做最小 Linux ROS 落地时 |
| `docs/API_REFERENCE.md` | HTTP / WebSocket / 序列规则 | 对接前后端或调试命令时 |
| `docs/DEPLOYMENT_VERIFICATION.md` | Jetson / Ubuntu 部署与验证步骤 | 上机部署、现场演示前 |
| `docs/MIGRATION_CHECKLIST.md` | 新机器迁移与环境复制 | 换机器、换工控机时 |
| `docs/PROJECT_OPTIMIZATION_TODOLIST.md` | 当前剩余高 ROI 收口项 | 继续推进项目时 |
| `docs/DEFENSE_PREP_GUIDE.md` | 答辩讲法与演示组织 | 准备答辩/PPT 时 |

---

## 2. 历史快照文档

下列文档保留其历史价值，但默认不应当作当前运行状态、当前安全边界或当前测试结论。

| 文档 | 性质 | 使用方式 |
|------|------|----------|
| `docs/CODE_QUALITY_REPORT.md` | 论文/质量分析快照 | 用作阶段性质量数据，不作为当前验收结论 |
| `docs/ENGINEERING_ASSESSMENT_REPORT.md` | 早期工程审查报告 | 用于回看历史问题，不直接代表当前现状 |
| `docs/WORK_SUMMARY_REPORT.md` | 阶段总结 | 用于回顾工作过程 |
| `docs/MID_TERM_DEFENSE_REPORT.md` | 中期答辩材料 | 用于中期节点留档 |
| `docs/FRONTEND_ANALYSIS_2026-04-30.md` | 前端阶段分析 | 仅代表当时页面结构与问题 |
| `docs/IMPLEMENTATION_REPORT_2026-04-30.md` | 实施阶段报告 | 仅代表当时改动阶段 |
| `docs/MIGRATION_COMPARISON_REPORT.md` / `docs/MIGRATION_SUMMARY.md` | 迁移过程记录 | 用于了解演进过程 |
| `docs/FIRST_WEEK_CAR_REPORT.md` / `docs/MIDTERM_REPORT.md` | 周报/阶段汇报 | 用于留档，不用于当前部署判断 |
| `docs/Opus4.7的建议.md` | 外部评审意见快照 | 用于回看当时的优先级建议，不作为当前指标 |
| `docs/SENSOR_REFACTOR_STAGE1_SUMMARY.md` | 传感器阶段总结 | 用于了解 `2026-04-20` 传感器重构边界 |
| `docs/AI_MULTI_MODEL_WORKFLOW.md` | 通用协作流程笔记 | 与 SimpleCar 当前运行状态无直接绑定 |
| `docs/ROS_BRIDGE_TODOLIST.md` | ROS bridge 收尾清单归档 | 用于回看本轮 bridge 收口过程 |
| `docs/UBUNTU18_ROS_FULLCHAIN_TODOLIST.md` | Ubuntu 18.04 全链路蓝图归档 | 用于回看原始设计假设与最终落地偏差 |

如果历史文档和当前代码/当前核心文档冲突，以当前代码、`README.md`、`AGENTS.md`、`RUNTIME_CONFIGURATION.md`、`API_REFERENCE.md` 为准。

---

## 3. 推荐阅读顺序

### 3.1 新接手项目

1. `README.md`
2. `ROS_BRIDGE_DEPLOYMENT.md`
3. `SIMPLECAR_DEVELOPMENT_SKILL.md`
4. `docs/DOCUMENTATION_GUIDE.md`
5. `AGENTS.md`
6. `docs/RUNTIME_CONFIGURATION.md`
7. `docs/API_REFERENCE.md`

### 3.2 准备部署

1. `docs/RUNTIME_CONFIGURATION.md`
2. `ROS_BRIDGE_DEPLOYMENT.md`
3. `docs/ROS_BRIDGE_MIN_DEPLOYMENT.md`
4. `docs/DEPLOYMENT_VERIFICATION.md`
5. `docs/MIGRATION_CHECKLIST.md`

### 3.3 准备继续开发

1. `docs/PROJECT_OPTIMIZATION_TODOLIST.md`
2. `SIMPLECAR_DEVELOPMENT_SKILL.md`
3. `docs/API_REFERENCE.md`
4. `AGENTS.md`

### 3.4 准备答辩

1. `docs/DEFENSE_PREP_GUIDE.md`
2. `README.md`
3. `docs/PROJECT_OPTIMIZATION_TODOLIST.md`

---

## 4. 当前状态快照

截至 `2026-05-28`，仓库当前文档口径是：

- `2026-05-07` 的主线自动化验证基线仍成立：
  - `python -m pytest tests -q`：`265 passed`
  - `npm.cmd run type-check`：通过
  - `npm.cmd run build`：通过
- `2026-05-28` 已补充 ROS bridge / VM / 工控机部署说明，并完成虚拟机链路人工收尾文档化

当前判断是：项目已经达到“可演示、可答辩、可继续小步收口”的状态。后续工作应优先做高 ROI 收口，不需要再为了边际收益做大规模重写。
