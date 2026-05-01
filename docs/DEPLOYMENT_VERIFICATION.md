# 工控机部署验证指南

> 运行模式、认证和环境变量请先看 [RUNTIME_CONFIGURATION.md](/abs/path/F:/SimpleCar/docs/RUNTIME_CONFIGURATION.md:1)。

## 架构说明

```
┌─────────────────────────────────────────────────────────────┐
│                        用户浏览器                            │
│                   (Chrome/Firefox/Edge)                     │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTP/WebSocket
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                    工控机 (Ubuntu 18.04)                     │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              Web 前端 (Vue.js + Vite)               │   │
│  │                  Port: 5173                         │   │
│  └──────────────────────┬──────────────────────────────┘   │
│                         │ API/WebSocket                    │
│                         ▼                                    │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              Web 后端 (FastAPI)                     │   │
│  │                  Port: 8000                         │   │
│  │  ┌─────────────────────────────────────────────┐   │   │
│  │  │         HardwareManager (单例)              │   │   │
│  │  │  ┌─────────┐ ┌─────────┐ ┌─────────────┐   │   │   │
│  │  │  │ 云台控制 │ │ 升降控制 │ │   底盘控制   │   │   │   │
│  │  │  │ damiao  │ │  lift   │ │   chassis   │   │   │   │
│  │  │  └────┬────┘ └────┬────┘ └──────┬──────┘   │   │   │
│  │  └───────┼───────────┼─────────────┼──────────┘   │   │
│  └──────────┼───────────┼─────────────┼──────────────┘   │
│             │           │             │                    │
│             ▼           ▼             ▼                    │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              CAN 总线接口 (can0/can1/can2)           │   │
│  │         can1: 升降  can2: 底盘  can3: 云台          │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

**关键设计：**
- Web 后端通过 `HardwareManager` 单例访问硬件
- 硬件模块（damiao/lift/chassis）使用相同的单例模式
- 所有硬件操作都是线程安全的

---

## 验证清单

### 1. 硬件层验证（你已测试通过 ✓）

```bash
# 验证 CAN 接口
ip link show can1  # 升降
ip link show can2  # 底盘
ip link show can3  # 云台

# 验证硬件模块可导入
python3 -c "from damiao import motors; from lift import lift; from chassis import chassis; print('OK')"
```

### 2. Web 后端验证

```bash
cd web_backend
source ../venv/bin/activate
python run.py
```

检查点：
- [ ] 启动无报错
- [ ] 显示 "HardwareManager: All singletons initialized"
- [ ] 端口 8000 监听正常

### 3. Web 前端验证

```bash
cd web_frontend
npm run dev -- --host 0.0.0.0
```

检查点：
- [ ] 启动无报错
- [ ] 浏览器能访问 http://工控机IP:5173
- [ ] WebSocket 连接成功（看浏览器控制台）

### 4. 端到端功能验证

| 功能 | 测试方法 | 预期结果 |
|------|----------|----------|
| 云台控制 | 前端滑动 Yaw 滑块 | 云台实际转动 |
| 升降控制 | 点击预设高度按钮 | 升降台移动到位置 |
| 底盘控制 | 点击方向键 | 车辆移动 |
| 状态反馈 | 观察前端数值 | 与实际位置一致 |
| 日志记录 | 查看日志页面 | 有 CAN 帧记录 |

---

## 常见问题

### Q1: Web 正常但无法控制硬件

**排查步骤：**
```bash
# 1. 检查 CAN 接口是否启动
ip link show can1

# 2. 检查是否有权限
sudo usermod -aG can $USER  # 添加用户到 can 组

# 3. 检查后端日志
tail -f log_file/*/web_backend/app.log
```

### Q2: 硬件测试正常但 Web 不行

**可能原因：**
- 后端使用了不同的 Python 环境
- 后端启动时硬件初始化失败

**排查：**
```bash
# 确保在虚拟环境中测试
source venv/bin/activate
python -c "from damiao import motors; motors.set_pos('yaw', 10)"
```

### Q3: 控制延迟高

**优化：**
```python
# 检查状态广播频率 (web_backend/app/core/hardware.py:341)
# 默认 20Hz (0.05s)，可根据需要调整
await asyncio.sleep(0.05)  # 改为 0.02s 即 50Hz
```

---

## 部署建议

### 1. 使用 systemd 管理服务

创建 `/etc/systemd/system/simplecar-backend.service`：
```ini
[Unit]
Description=SimpleCar Backend
After=network.target

[Service]
Type=simple
User=youruser
WorkingDirectory=/home/youruser/SimpleCar/web_backend
Environment=PYTHONPATH=/home/youruser/SimpleCar
ExecStart=/home/youruser/SimpleCar/venv/bin/python run.py
Restart=always

[Install]
WantedBy=multi-user.target
```

### 2. 前端使用 PM2 管理

```bash
npm install -g pm2
cd web_frontend
pm2 start "npm run dev -- --host 0.0.0.0" --name simplecar-web
pm2 save
pm2 startup
```

### 3. 防火墙配置

```bash
# 开放端口
sudo ufw allow 5173/tcp  # 前端
sudo ufw allow 8000/tcp  # 后端
```

---

## 结论

**是的，如果满足以下条件，可以保证正常工作：**

1. ✅ 硬件模块在工控机上测试通过
2. ✅ CAN 接口配置正确
3. ✅ Web 后端能正常启动（看到硬件初始化成功日志）
4. ✅ Web 前端能连接后端（WebSocket 连接成功）

**Web 和硬件的耦合点只有一处：** `HardwareManager` 单例。只要后端启动时硬件初始化成功，Web 控制就能正常工作。
