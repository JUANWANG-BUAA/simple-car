# SimpleCar 文档导航与时效说明

当前文档口径更新于 2026-10-21。功能以源码为准，测试数字以带环境和命令的核验记录为准；历史报告只说明当时的状态。

## 推荐阅读路线

| 目的 | 阅读顺序 |
|---|---|
| 学姐学习 / 求职面试 | [README](../README.md) → [Windows 启动](WINDOWS_QUICKSTART.md) → [学习交接](LEARNING_HANDOFF.md) → [核验记录](VERIFICATION_2026-10-21.md) |
| 接手开发 | [学习交接](LEARNING_HANDOFF.md) → [AGENTS](../AGENTS.md) → [开发方法](../SIMPLECAR_DEVELOPMENT_SKILL.md) → [API](API_REFERENCE.md) → [工程流程](ENGINEERING.md) |
| 配置 CI/CD | [工程流程](ENGINEERING.md) → `.github/workflows/` / `Jenkinsfile` → `tools/check.py` / `tools/build_release.py` |
| 部署实车 | [运行配置](RUNTIME_CONFIGURATION.md) → [部署验证](DEPLOYMENT_VERIFICATION.md) → [ROS bridge](../ROS_BRIDGE_DEPLOYMENT.md) → [最小 bridge 部署](ROS_BRIDGE_MIN_DEPLOYMENT.md) |
| 继续优化 | [优化路线顶部](PROJECT_OPTIMIZATION_TODOLIST.md) → [核验记录](VERIFICATION_2026-10-21.md) → 对应源码和测试 |
| 准备答辩 | [学习交接](LEARNING_HANDOFF.md) → [答辩指南](DEFENSE_PREP_GUIDE.md)；数字引用当次核验 |

## 当前有效文档

| 文档 | 用途 |
|---|---|
| `README.md` | 项目入口、最短启动和支持边界 |
| `docs/WINDOWS_QUICKSTART.md` | Windows 双击启动、CMD/PowerShell、面试演示与排障 |
| `docs/LEARNING_HANDOFF.md` | 设计动机、两条数据链、并发/停止、ROS、面试追问与学习验收 |
| `docs/ENGINEERING.md` / `CONTRIBUTING.md` | 本地门禁、CI/CD 接入、审计例外、打包与维护流程 |
| `docs/VERIFICATION_2026-10-21.md` | 本轮环境、实测结果、验证边界 |
| `docs/COVERAGE_BASELINE.md` | 软件主线覆盖率测量口径和当前结果 |
| `docs/FRONTEND_CODE_QUALITY_REPORT.md` | `npm run quality` 生成的前端检查报告；不含安全或浏览器验收 |
| `AGENTS.md` / `SIMPLECAR_DEVELOPMENT_SKILL.md` | 目录、开发约定与方法；子目录 AGENTS 约定仍适用 |
| `docs/RUNTIME_CONFIGURATION.md` / `docs/API_REFERENCE.md` | 模式与认证、接口和序列格式 |
| `docs/DEPLOYMENT_VERIFICATION.md` / `docs/MIGRATION_CHECKLIST.md` | 设备侧部署、迁移和现场核验；依赖兼容性需实际设备确认 |
| `ROS_BRIDGE_DEPLOYMENT.md` / `docs/ROS_BRIDGE_MIN_DEPLOYMENT.md` | Linux ROS sidecar 与 KITTI 数据链 |
| `docs/PROJECT_OPTIMIZATION_TODOLIST.md` | 顶部为当前队列，下部保留历史迭代 |
| `docs/DEFENSE_PREP_GUIDE.md` | 答辩组织与演示；岗位面试优先学习交接文档 |

`CLAUDE.md`、`QWEN.md` 只作代理入口，统一引用主文档，避免多份技术栈和测试数字漂移。

## 历史快照

以下文件保留演进和论文资料价值，默认不代表今天的系统：

- `CODE_QUALITY_REPORT.md`、`ENGINEERING_ASSESSMENT_REPORT.md`、`WORK_SUMMARY_REPORT.md`。
- `MID_TERM_DEFENSE_REPORT.md`、`FIRST_WEEK_CAR_REPORT.md`、`MIDTERM_REPORT.md`。
- `FRONTEND_ANALYSIS_2026-04-30.md`、`IMPLEMENTATION_REPORT_2026-04-30.md`。
- `MIGRATION_COMPARISON_REPORT.md`、`MIGRATION_SUMMARY.md`、`SENSOR_REFACTOR_STAGE1_SUMMARY.md`。
- `ROS_BRIDGE_TODOLIST.md`、`UBUNTU18_ROS_FULLCHAIN_TODOLIST.md`、`Opus4.7的建议.md`。
- `superpowers/` 下的日期化设计稿与计划，以及实验性 `rust_damiao_design.md`。

早期资料中的 253 / 265 / 423 / 928 tests、75% / 72% coverage、Flake8 / Pylint、Node 16/20 等属于不同阶段，不应复制到当前简历或部署说明。`AI_MULTI_MODEL_WORKFLOW.md` 是通用协作笔记，不要求本项目使用多个代理。

发生冲突时：行为看源码，复现看当前统一命令，平台验收看实际运行记录。仿真通过、CI 配置存在、push 成功分别是不同证据，不能互相替代。
