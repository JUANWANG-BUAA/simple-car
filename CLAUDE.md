# SimpleCar — Claude Code 代理入口

本文件与主约定共享同一份事实来源，避免技术栈、测试数字和部署命令重复漂移。

1. 先读 [AGENTS.md](AGENTS.md) 与 [文档导航](docs/DOCUMENTATION_GUIDE.md)，进入子目录前读取该目录约定。
2. 核心设计与源码路线见 [学习交接](docs/LEARNING_HANDOFF.md)；开发方法见 [SIMPLECAR_DEVELOPMENT_SKILL.md](SIMPLECAR_DEVELOPMENT_SKILL.md)。
3. 本地演示用 `python tools/bootstrap.py`；Windows 用 `start.bat`。准备开发依赖加 `--setup-only --dev`。
4. 统一验证用虚拟环境解释器执行 `tools/check.py all`；审计、CI、打包见 [ENGINEERING.md](docs/ENGINEERING.md)。
5. 当前实测以 [2026-10-21 核验记录](docs/VERIFICATION_2026-10-21.md) 为准，不能将历史报告当作当前运行证据。

代码英文命名与 docstring，文档中文。保持控制/状态分离，后端拥有运行和安全策略；同步驱动放在线程池边界内。仿真通过不等于真实 CAN/ROS 或 Windows 已验收。不要提交凭据、临时截图、虚拟环境和录制。
