# 工控机部署验证指南

> 先阅读 [RUNTIME_CONFIGURATION.md](RUNTIME_CONFIGURATION.md)。本文只回答“如何把当前版本真正跑起来并验证可用”。

---

## 1. 当前部署边界

当前主线推荐的部署方式是：

1. 在 `web_frontend/` 执行 `npm run build`
2. 构建产物输出到 `web_backend/app/static/`
3. 生产环境只启动 FastAPI 后端
4. 浏览器统一访问后端 `8000` 端口

也就是说，`5173` 端口的 Vite dev server 只用于前端开发，不是默认生产部署方案。

---

## 2. 部署前检查

### 2.1 运行环境

- Linux / Jetson；历史设备为 Ubuntu 18.04 / ROS Melodic，本轮未在该设备上重验
- Python 3.10+，确认目标 ARM64 与系统库能安装当前 requirements
- 构建前端需要 Node 22.12+ 或 24 LTS + npm；使用已构建交付包时目标机不需要 Node
- CAN 接口权限已就绪
- 如果使用真实传感器：ROS 环境路径可用

旧版 Jetson 系统库与现代 Python wheel / Node 可能不兼容。先在目标机隔离环境验证依赖安装和最小启动；可在开发机或 CI 构建前端再传输静态文件。Python 3 主进程与 Melodic 的 Python 2 ROS sidecar 分开管理，不要替换系统 Python。此次桌面仿真核验不构成旧版 Jetson 已兼容的承诺。

### 2.2 环境变量

至少确认下面三个变量：

- `SIMPLECAR_HARDWARE_MODE`
- `SIMPLECAR_AUTH_TOKEN`
- `SIMPLECAR_ALLOWED_ORIGINS`

推荐策略：

- 本地演示：`simulation`
- Linux 联调：`auto`
- 实车或正式现场：`real-strict`

如果使用 `real-strict`，必须配置 `SIMPLECAR_AUTH_TOKEN`。该模式严格控制 CAN fallback；ROS 传感器有独立环境检测，须检查实际节点、数据发布和落盘，不能把模式名称当作传感器真实性证明。

`start.bat` / `tools/bootstrap.py` 只用于本地仿真，会强制 simulation，实车使用下述入口。

---

## 3. 一次性部署流程

### 3.1 安装依赖

```bash
cd /home/nvidia/SimpleCar
python3.10 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

cd web_frontend
npm ci
```

### 3.2 构建前端

```bash
cd /home/nvidia/SimpleCar/web_frontend
npm run build
```

验证点：

- [ ] 命令无报错
- [ ] `web_backend/app/static/index.html` 已刷新
- [ ] `web_backend/app/static/assets/` 有新的构建产物

### 3.3 启动后端

```bash
cd /home/nvidia/SimpleCar/web_backend
source ../venv/bin/activate
python run.py
```

验证点：

- [ ] 后端成功启动
- [ ] `8000` 端口监听正常
- [ ] 没有因为 `real-strict` 缺 token 而启动失败

---

## 4. 联调验证流程

### 4.1 HTTP 验证

#### 认证状态

```bash
curl http://127.0.0.1:8000/api/auth/status
```

预期：

- 返回 `{"required": false}` 或 `{"required": true}`

#### 系统状态

未启用 token：

```bash
curl http://127.0.0.1:8000/api/state
```

启用 token：

```bash
curl -H "Authorization: Bearer <token>" http://127.0.0.1:8000/api/state
```

预期：

- 返回 `gimbal` / `lift` / `chassis` / `hardware_mode`

### 4.2 浏览器验证

浏览器访问：

```text
http://工控机IP:8000
```

验证点：

- [ ] 页面能打开
- [ ] 首页状态栏可见
- [ ] 如果启用 token，前端能完成鉴权
- [ ] WebSocket 能建立连接

### 4.3 日志流验证

如果启用 token，日志流也要带 token。

验证点：

- [ ] “实时日志”页面可收到后端日志
- [ ] 未授权连接不能访问 `/ws/logs`

---

## 5. 实车控制验证

### 5.1 CAN 接口

```bash
ip link show can1
ip link show can2
ip link show can3
```

用途：

- `can1`：升降
- `can2`：底盘
- `can3`：云台

### 5.2 真实链路最小验证

| 模块 | 操作 | 预期 |
|------|------|------|
| 云台 | 首页/云台页发送姿态命令 | 实际转动，状态回流 |
| 升降 | 预设高度 / 点动 | 位置变化，状态回流 |
| 底盘 | 前进/后退/停止 | 车辆动作正确 |
| 传感器 | 启动、录制、停止 | 状态页显示 PID/PGID 与状态变化 |
| 序列 | 执行 `seq_*.json` | 前端收到 `sequence.update` |

---

## 6. 推荐的 systemd 配置

```ini
[Unit]
Description=SimpleCar Backend
After=network.target

[Service]
Type=simple
User=nvidia
WorkingDirectory=/home/nvidia/SimpleCar/web_backend
Environment=PYTHONPATH=/home/nvidia/SimpleCar
Environment=SIMPLECAR_HARDWARE_MODE=real-strict
Environment=SIMPLECAR_AUTH_TOKEN=replace-with-a-long-random-token
Environment=SIMPLECAR_ALLOWED_ORIGINS=http://127.0.0.1:8000,http://192.168.1.10:8000
ExecStart=/home/nvidia/SimpleCar/venv/bin/python run.py
Restart=always

[Install]
WantedBy=multi-user.target
```

启用：

```bash
sudo systemctl daemon-reload
sudo systemctl enable simplecar-backend
sudo systemctl start simplecar-backend
sudo systemctl status simplecar-backend
```

---

## 7. 常见误区

### 误区 1：生产环境还跑 `npm run dev`

不推荐。当前仓库已经支持把前端构建进后端静态目录，生产环境默认只跑后端即可。

### 误区 2：只给 HTTP 配 token，不给 WebSocket 配 token

不够。启用 token 后，`/ws` 和 `/ws/logs` 都要一起受保护。

### 误区 3：`real-strict` 没配 token 也能先启动再说

不行。当前版本会直接拒绝启动。

### 误区 4：只看页面能打开，就认为部署成功

不够。至少要再验证：

- `GET /api/state`
- 主 WebSocket `/ws`
- 日志流 `/ws/logs`
- 一条真实控制命令

---

## 8. 结论

当前版本的可用部署判断标准很简单：

1. 后端能在目标模式下正常启动
2. 浏览器通过 `8000` 端口能打开控制台
3. HTTP / `/ws` / `/ws/logs` 的认证边界符合预期
4. 至少一条真实控制链路和一条状态回流链路验证通过

满足这四条，就说明工控机部署已经真正成立。
