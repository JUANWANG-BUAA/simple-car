# SimpleCar 迁移检查清单

本文档面向“把当前仓库迁到一台新机器，并尽快恢复可运行状态”这一件事。  
如果你要做正式部署，配合 [DEPLOYMENT_VERIFICATION.md](/abs/path/F:/SimpleCar/docs/DEPLOYMENT_VERIFICATION.md:1) 一起看。

---

## 1. 迁移目标

迁移成功的定义不是“文件拷过去了”，而是下面四条都成立：

1. Python 依赖可安装
2. 前端可以构建
3. 后端可以启动
4. `GET /api/state` 与 `/ws` 可以正常工作

---

## 2. 前提条件

- [ ] 目标机器已安装 Python 3.10+
- [ ] 目标机器已安装 Node.js + npm
- [ ] `git` / `scp` / `rsync` 至少有一种可用
- [ ] 如果要上真实硬件，已确认 CAN 与 ROS 环境可配置

---

## 3. 快速迁移步骤

### 3.1 复制仓库

```bash
scp -r SimpleCar user@target:/home/user/
```

或：

```bash
rsync -avz --exclude node_modules --exclude __pycache__ --exclude venv \
  SimpleCar/ user@target:/home/user/SimpleCar/
```

### 3.2 安装后端依赖

```bash
cd /home/user/SimpleCar
python3.10 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

注意：

- 当前仓库使用根目录 `requirements.txt`
- 不存在可直接使用的 `web_backend/requirements.txt`

### 3.3 安装前端依赖

```bash
cd /home/user/SimpleCar/web_frontend
npm install
```

### 3.4 构建前端

```bash
cd /home/user/SimpleCar/web_frontend
npm run build
```

验证点：

- [ ] `web_backend/app/static/index.html` 已生成/刷新
- [ ] `web_backend/app/static/assets/` 存在构建产物

### 3.5 配置运行环境

至少准备这些变量：

```bash
export SIMPLECAR_HARDWARE_MODE=simulation
# export SIMPLECAR_AUTH_TOKEN='replace-with-a-long-random-token'
export SIMPLECAR_ALLOWED_ORIGINS='http://127.0.0.1:8000'
```

说明：

- `simulation`：最容易在新机器先跑通
- `auto`：Linux 上优先真实硬件，必要时可回退
- `real-strict`：必须配置 token，且要求真实硬件链路可用
- `SIMPLECAR_AUTH_TOKEN` 只有在你确实要启用鉴权，或准备进入 `real-strict` 时才需要设置

### 3.6 启动后端

```bash
cd /home/user/SimpleCar/web_backend
source ../venv/bin/activate
python run.py
```

### 3.7 最小联调

```bash
curl http://127.0.0.1:8000/api/auth/status
curl http://127.0.0.1:8000/api/state
```

如果启用了 token，请改成：

```bash
curl -H "Authorization: Bearer <token>" http://127.0.0.1:8000/api/state
```

浏览器访问：

```text
http://127.0.0.1:8000
```

---

## 4. 如果要迁到真实工控机

### 4.1 CAN 接口

需要手动保证：

- `can1`：升降
- `can2`：底盘
- `can3`：云台

示例：

```bash
sudo ip link set can1 type can bitrate 250000
sudo ip link set can1 up
sudo ip link set can2 type can bitrate 500000
sudo ip link set can2 up
sudo ip link set can3 type can bitrate 250000
sudo ip link set can3 up
```

### 4.2 ROS 与传感器

如果使用真实传感器，还要确认：

- `SIMPLECAR_SENSOR_PROFILE`
- `SIMPLECAR_SENSOR_WORKSPACE`
- `SIMPLECAR_SENSOR_BAG_PATH`
- `SIMPLECAR_SENSOR_ROS_PATH`

这些变量的含义见 `docs/RUNTIME_CONFIGURATION.md`。

---

## 5. 常见迁移错误

### 错误 1：还按旧习惯安装 `web_backend/requirements.txt`

当前主线依赖入口是根目录 `requirements.txt`。

### 错误 2：还假定存在 `integrate/setup_can.sh`

当前仓库不应再依赖老工程 `integrate/` 的脚本作为迁移前提。CAN 接口需要按目标机器环境手动配置或由外部运维脚本提供。

### 错误 3：生产环境继续跑 `npm run dev`

不推荐。默认应先 `npm run build`，再只启动后端。

### 错误 4：浏览器能打开首页，就认为迁移完成

还不够，至少还要验证：

- `/api/state`
- `/ws`
- `/ws/logs`
- 一条真实控制命令或一条传感器命令

---

## 6. 迁移完成检查表

- [ ] `pip install -r requirements.txt` 成功
- [ ] `npm install` 成功
- [ ] `npm run build` 成功
- [ ] `python run.py` 成功
- [ ] `GET /api/auth/status` 正常
- [ ] `GET /api/state` 正常
- [ ] 浏览器可访问 `http://host:8000`
- [ ] WebSocket 可连接
- [ ] 如果启用 token，HTTP / `/ws` / `/ws/logs` 都已验证

---

## 7. 建议的迁移顺序

推荐总是按下面顺序推进：

1. 先在 `simulation` 模式跑通
2. 再切到 `auto`
3. 最后在准备好的真实环境里切到 `real-strict`

这样最容易区分“代码问题”和“环境问题”。
