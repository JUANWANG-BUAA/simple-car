# 贡献指南

SimpleCar 是数据采集车上位机控制项目。先阅读 [文档导航](docs/DOCUMENTATION_GUIDE.md)、[设计学习交接](docs/LEARNING_HANDOFF.md) 和 [AGENTS.md](AGENTS.md)，再定位相关代码与测试。

## 环境准备

Python 最低 3.10，开发建议 3.12/3.13；Node 22.12+ 或 24 LTS。首次准备：

```bash
python tools/bootstrap.py --setup-only --dev
```

Windows 可用 `start.bat --setup-only --dev`。之后直接指定虚拟环境解释器，不要求激活 shell，也不要求修改 PowerShell 策略。

运行演示用 `python tools/bootstrap.py` 或 Windows 双击 `start.bat`。这两个入口明确强制 simulation。前端热更新页面是 `5173`，后端服务与构建页面是 `8000`，详见 [Windows 手册](docs/WINDOWS_QUICKSTART.md)。

## 提交前门禁

```bash
.venv/bin/python tools/check.py all
.venv/bin/python -m pip_audit
.venv/bin/python tools/audit_frontend.py
```

Windows 把 `.venv/bin/python` 替换为 `.\.venv\Scripts\python.exe`。

统一脚本依次执行 Ruff E9/F、Pyright basic、全量 pytest + 95% coverage、前端类型/规范/格式/构建和真实服务冒烟。可用 `python`、`frontend`、`smoke` 参数缩小调试范围；运动或生命周期改动完成后仍需跑完整回归。报告在 `reports/`；不要同时在同一工作区运行两个覆盖率会话。

前端依赖使用 `npm ci`；Python 测试依赖须安装 `requirements-dev.txt`，不要用全局环境补齐缺失包。审计例外必须精确到公告、有理由和到期日期，见 [ENGINEERING.md](docs/ENGINEERING.md)。

## 实现与测试约定

- Python 参数、返回值和属性带类型；新增模块使用 `from __future__ import annotations`。英文 docstring，必要的业务行内注释用中文并解释原因。
- 设备配置放模块 `config.py`，枚举放 `enums.py`。新增设备接口应同时定义真实和仿真行为，以及 stop/close 契约。
- Vue 使用 `<script setup lang="ts">`、Pinia Composition API、统一 WebSocket 单例与设计 token；硬件安全策略和认证归后端。
- 清理资源用 `try/finally`；用事件和有界轮询协调并发测试。CAN/ROS 使用 mock 或仿真，不依赖实车。
- 测试应验证契约与失败场景。对运动改动尤其验证发送失败、断连、超时、并发接管、停止与任务退出，不能只断言函数被调用。
- 保留升降失能可能下滑等安全注释；不要把 disable 当作通用 stop。
- LF / UTF-8，Python 4 空格、前端 2 空格；Windows `.bat` 通过 `.gitattributes` 使用 CRLF。

## 提交、评审与交付

建议从 `main` 创建功能分支，以问题/验证为单位小步提交；维护者已明确授权直接提交的工作可按授权执行。提交信息使用 `fix:`、`feat:`、`docs:`、`ci:`、`chore:` 等前缀。

PR 或交接说明写最终行为、失败路径、验证命令和限制。修改接口或启动流程时，同步更新当前文档；不要把日期化历史报告改成今天的结论。测试产物、虚拟环境、token、日志、录制与个人演示素材不加入版本控制。

仓库提供 GitHub Actions 与 Gitee + Jenkins 两条接入路径，但实际分支保护、必需检查由维护者在对应平台配置。接入、产物留存、打包与回滚见 [工程流程](docs/ENGINEERING.md)。真实车辆部署另走 [设备验证](docs/DEPLOYMENT_VERIFICATION.md)，本地仿真绿灯不替代现场验收。

安全问题按 [SECURITY.md](SECURITY.md) 报告；讨论与协作遵循 [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)。
