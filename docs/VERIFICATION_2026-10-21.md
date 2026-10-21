# 2026-10-21 审查与交付核验

本文记录这次工作实际验证了什么。远端 push、远端 CI、Windows 和实车验收分别记录，不能用同一个“全绿”代替。

## 环境和命令

本地机器为 macOS ARM64，主验证使用独立 `.venv` / Python 3.13.13，前端 Node 24.19.0。另创建 Python 3.10.20 隔离环境验证最低支持版本。所有服务和测试显式 `SIMPLECAR_HARDWARE_MODE=simulation`，不连接真实 CAN / ROS。

```bash
python tools/bootstrap.py --setup-only --dev
.venv/bin/python tools/check.py python
.venv/bin/python tools/check.py frontend
.venv/bin/python tools/check.py smoke
.venv/bin/python -m pip_audit
.venv/bin/python tools/audit_frontend.py
.venv/bin/python -m pip check
git diff --check
```

前端另用 `npm ci` 从 lock 重装后执行质量检查；新工具单独执行 Pyright。GitHub 工作流使用 actionlint 检查语法和表达式。

## 已观察结果

| 项目 | 结果 | 证明范围 |
|---|---|---|
| Python 3.13 软件门禁 | 998 passed，99.54% coverage，131.71s；Ruff、Pyright 通过 | 包含最终停止契约补充的全量回归 |
| Python 3.10 最低版本 | 998 passed，135.18s | 包含最终停止补充的独立环境全量回归 |
| 前端 | type-check / lint / stylelint / format / build / quality 通过 | 静态、格式和产物生成；没有宣称完整浏览器交互验收 |
| 服务冒烟 | Python 3.13 与 3.10 均通过 | 真实子进程首页、HTTP 鉴权/状态、控制和日志 WebSocket、心跳归属、传感器仿真 |
| 启动准备 | setup-only --dev、skip-install、自定义端口实际启动/退出通过 | strict 环境被本地入口覆盖为 simulation、首页可用、退出释放端口；Windows 仍须 runner 验证 |
| Python 依赖 | pip-audit 无已知命中；pip check 无冲突 | 当前安装解析结果；requirements 仍含版本范围 |
| npm 运行依赖 | 0 vulnerabilities | 官方 registry 的本次审计 |
| npm 全依赖 | 10 个 high 条目，均来自同一公告 | 无补丁 braces 公告，限开发工具、精确 URL、2026-11-21 到期例外 |
| Actions 配置 | actionlint 无错误 | YAML / 事件 / 表达式静态检查，不证明 runner 执行 |
| 新工具类型检查 | Pyright 0 errors | bootstrap/check/smoke/build_release/audit_frontend |
| 交付包 | `284fb75dc438` 版本 344 文件、23 静态资源；校验与解压启动通过 | ZIP CRC、提交号、文件 SHA256、首页资源引用与本地环境排除；解压副本使用已安装的同一解释器运行完整服务冒烟 |

覆盖率测量为九个 Python 软件来源的语句覆盖率，详见 [COVERAGE_BASELINE.md](COVERAGE_BASELINE.md)。旧文档中的 928 项是历史基线。本轮首先复现全局环境测试，再发现全新环境缺少 TestClient 依赖导致 API 测试失败，因此将 httpx/httpx2 明确写入开发依赖，并在隔离环境复测。

前端构建保留 three.js 独立大 chunk，约 524 KiB，有 Vite 体积提示；本轮不宣称已解决该性能项。依赖例外、理由和后续处置见 [ENGINEERING.md](ENGINEERING.md) 与 `.security/npm-exceptions.json`，不把例外称为零漏洞。

## 本轮主要修复证据

- 手动底盘控制：心跳归属、过期不可复活、发送失败不接管、失联停车、序列接管清除旧租约、看门狗与运动发送原子互斥。
- 返回契约：controller → singleton → facade → WS 的发送失败真实传播，停止失败不转移归属。
- 急停与编排：急停同时终止序列生产者；启动前 stop 保留，空闲 stop 不污染下次；单调时钟；子任务失败阻断 completed。
- 最终复查补充：初始定位失败停止其余轴；序列收尾停车发送失败或异常上报 error，避免显示完成。
- 显式 simulation 不再因 Linux 存在 ROS 工作区而进入真实传感器运行；保留 auto 的环境探测能力。
- 既有未提交日志、有限数字校验、清理隔离改动一并审查；临时截图、演示稿、虚拟环境不提交。

可沿 `tests/test_p0_safety_hardening.py`、`test_chassis.py`、`test_orchestrator_stop.py`、`test_sequence_service_lifecycle.py` 与服务冒烟查看具体断言。

## 提交与平台接入

本轮按控制修复（`e4bb579`）、序列收尾（`23e81d3`）、学习文档（`6eb29bf`）、Windows / CI/CD 工程（`284fb75`）分阶段提交，再补此核验记录。推送目标为配置的 Gitee `origin/main`，使用正常快进 push，不改写远端历史。push 后应核对 `git ls-remote origin refs/heads/main` 与本地 HEAD 一致；这是源码交付证据，不是 CI 构建记录。

## 当前验收边界

1. 本机不是 Windows 或 Linux runner；尚无本轮 Windows 实际运行记录。已提供 Windows/Linux Python 与前端矩阵，以及真实 bootstrap/服务验证，不以配置存在代替验收。
2. 当前主远端 Gitee 不会执行 GitHub Actions。Jenkinsfile 已提供完整路径，但没有 Jenkins 管理地址、节点或凭据，因此未创建服务器任务。一次接入见工程文档。
3. 本轮没有连接真实 Jetson、CAN 或 ROS 录制链；旧 Ubuntu 18.04 / ARM64 依赖安装、物理停止和真实数据落盘须现场确认。
4. `real-strict` 主要严格约束 CAN 与认证；传感器仍有独立环境检测，不能仅凭该模式断言 ROS 为真实。
5. 线程 timeout 不能强杀硬件调用；前端尚非所有命令都有 request ID / 完整结果提示；手动与序列仍需更完整执行权仲裁。
6. 交付包为源码与静态前端加版本/哈希，不含解释器或平台 wheel，不是断网首次安装器。

后续工作按 [优化队列](PROJECT_OPTIMIZATION_TODOLIST.md) 的具体验收条件推进，避免用持续优化承诺掩盖未验证边界。
