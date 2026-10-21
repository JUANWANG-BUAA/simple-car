# Windows 快速启动与面试演示

目标：Windows 10/11 本机运行完整 Web 控制台与软件仿真。无需 Jetson、CAN 卡、ROS、WSL、Docker 或管理员权限。首次安装需要联网，后续可复用本地环境。

## 1. 一次准备

安装 Git、Python 3.12/3.13（兼容下限 3.10）和 Node.js 22.12+ 或 24 LTS。Python 安装时勾选加入 PATH，安装完成后重新打开终端。

在 CMD 或 PowerShell 检查：

```powershell
py -3 --version
node --version
npm.cmd --version
git --version
```

如果没有 `py`，可用 `python --version`。不要使用系统 Python 2 或 Windows 商店的空启动别名。中文路径和空格由脚本按参数传递，不需要改源码中的绝对路径。

## 2. 克隆并启动

```powershell
git clone https://gitee.com/juanwangshere/simple-car.git
cd simple-car
.\start.bat
```

也可以在文件管理器中双击 `start.bat`。

脚本会检查 Python/Node，创建 `.venv`，安装后端依赖，执行 `npm ci` 和前端构建，然后以单进程提供页面和 API。服务就绪后才打开 `http://127.0.0.1:8000`，终端按 `Ctrl+C` 结束。失败会保留错误提示，正常关闭不需要杀掉全部 Python 进程。

默认强制 `simulation`、传感器 `dummy`、ROS bridge 关闭，只监听 `127.0.0.1`。本地录制目录设为 `recordings/`。已有 `SIMPLECAR_AUTH_TOKEN` 会保留；若提示认证，使用自己配置的 token。首次学习无需复制 `.env.example`，它也不会自动被加载。

脚本根据依赖和源码内容缓存准备结果；拉取更新后正常启动会按变化安装/重建。参数：

| 命令 | 用途 |
|---|---|
| `.\start.bat` | 默认准备并启动 |
| `.\start.bat --dev` | 额外安装 pytest、Ruff、Pyright 和依赖审计工具 |
| `.\start.bat --setup-only --dev` | 只准备开发环境 |
| `.\start.bat --skip-install` | 已准备环境，跳过安装与构建，适合面试现场 |
| `.\start.bat --no-browser` | 不自动打开浏览器 |
| `.\start.bat --port 8001` | 更换本地端口 |
| `.\start.bat --reinstall` | 强制重新检查安装和构建 |

## 3. 第一次验收

打开仪表盘检查连接状态，进入底盘页面轻按前进并松开，查看速度和里程变化；进入云台/升降页面按页面提示使能后设置小幅目标；进入传感器页面启动和停止，观察模拟 ROS 图。

这些操作验证软件控制与状态链。仿真界面中的节点/录制状态并不证明真实相机或 rosbag 数据已生成，Windows 上不需要部署 ROS sidecar。

打开另一个终端执行自动冒烟：

```powershell
.\.venv\Scripts\python.exe tools\smoke_simulation.py
```

脚本使用空闲端口启动自己的仿真服务，检查首页、HTTP 认证、命令/日志 WebSocket、心跳归属与传感器，然后清理该子进程。它不会连接已启动的实车服务。

## 4. 开发和测试

无需激活虚拟环境，也无需修改 PowerShell 执行策略：

```powershell
.\start.bat --setup-only --dev
.\.venv\Scripts\python.exe tools\check.py all
```

`all` 执行 Python 静态检查、类型检查、95% 覆盖率门禁、前端门禁及服务冒烟。报告位于 `reports/`。

前端热更新需要两个终端：

```powershell
# 终端一，仓库根目录
$env:SIMPLECAR_HARDWARE_MODE = "simulation"
$env:SIMPLECAR_RECORD_BRIDGE_ENABLED = "0"
.\.venv\Scripts\python.exe main.py --host 127.0.0.1
```

```powershell
# 终端二
cd web_frontend
npm.cmd run dev
```

开发页面访问 `http://localhost:5173`，它代理 API/WS 到 `8000`；单进程构建模式访问 `8000`。修改前端后，要重新 build 才会反映到后端提供的页面。

## 5. 常见问题

| 现象 | 处理 |
|---|---|
| Python 太旧 / 找不到命令 | 安装 Python 3.12/3.13，重新开终端，检查 `py -3`；已有多个版本可直接用目标解释器执行 `tools/bootstrap.py` |
| npm.ps1 被策略拦截 | 使用 `start.bat` 或 `npm.cmd`；无需永久放宽执行策略 |
| Node 版本不支持 | 换到 22.12+ 或 24 LTS，重新开终端；旧版 16/18/20 不在本轮开发工具链承诺内 |
| 8000 被占用 | 关闭上一次终端或使用 `--port 8001`；脚本会明确报错，不会杀其他进程 |
| 首次依赖下载慢 | 稍后重试，检查代理；可自行配置 pip 镜像。前端 lock 使用公共 npm registry，`npm ci` 不会静默改版本 |
| 浏览器显示旧页面 | 正常运行脚本重建，强制刷新；`--skip-install` 专用于已准备好的版本 |
| 首页缺失 | 运行一次不带 `--skip-install` 的脚本，确认构建成功 |
| 突然要求 token | 检查当前终端是否设置 `SIMPLECAR_AUTH_TOKEN`；使用自己的 token，或仅在本地演示 shell 清除该变量 |
| 心跳停止后车辆自动停 | 这是手动运动 0.8 秒租约保护，需持续按住操作；不要靠延长租约掩盖连接问题 |
| npm 输出 braces 公告 | 参见 [ENGINEERING.md](ENGINEERING.md) 的限时开发工具例外；应用运行依赖单独审计 |
| 换了 Python 后 venv 不可用 | 关闭本项目后删除本地 `.venv`，再执行脚本；不要提交虚拟环境 |

面试前一天完整运行一次，现场用 `--skip-install`。若需要脱离网络首次安装，还须提前准备匹配 Windows/Python 架构的 wheel 包；当前交付 zip 含源码和静态前端，不是内置 Python 的离线安装器。

实车部署另见 [DEPLOYMENT_VERIFICATION.md](DEPLOYMENT_VERIFICATION.md)。`start.bat` 和 `tools/bootstrap.py` 专用于本地仿真；它们会覆盖硬件模式为 simulation。
