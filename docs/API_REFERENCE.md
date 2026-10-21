# SimpleCar API 参考

本文档描述 `2026-10-21` 核验的 HTTP / WebSocket 接口边界。
如果与旧报告冲突，以 `web_backend/app/api/` 下的代码为准。

---

## 1. 基本约定

### 1.1 默认地址

- HTTP: `http://localhost:8000`
- WebSocket: `ws://localhost:8000/ws`
- 实时日志增量流: `ws://localhost:8000/ws/logs`
- 实时日志历史分页: `http://localhost:8000/api/log-stream`

### 1.2 认证规则

- 未设置 `SIMPLECAR_AUTH_TOKEN` 时：HTTP / WebSocket 不要求 token
- 设置 `SIMPLECAR_AUTH_TOKEN` 后：
  - `/api/*` 需要 `Authorization: Bearer <token>`
  - `/ws` 需要在握手查询参数 `?token=...`、`Authorization` 头、或首条 `auth` 命令中提供 token
  - `/ws/logs` 需要在握手时提供有效 token
- `real-strict` 模式下，未配置 token 会直接启动失败

### 1.3 WebSocket 消息格式

统一消息格式：

```json
{
  "type": "command.or.event",
  "data": {}
}
```

### 1.4 发送结果与停止语义

硬件命令的 `*.result.data.success=false` 表示驱动拒绝或发送失败；`true` 表示该命令处理/发送成功，不代表机械设备已到达目标。位置、速度等实际状态通过独立状态通道观察。

手动底盘运动仅由最后成功发送运动指令的连接续租，其他连接发送 `chassis.heartbeat` 得到 `refreshed=false`。默认心跳 250 ms，租约 0.8 s，过期后控制器尝试停车并在发送失败时重试；过期心跳不能恢复租约。成功停车清空归属，失败保留保护关系；序列下发成功的非手动指令接管后解除原手动租约。

急停同时尝试停止硬件和序列任务。序列发送失败/工作任务异常终止执行并通知 `sequence.update` 的 error，空闲 stop 不影响下一次明确 run。软件保护仍依赖进程和总线可用。

---

## 2. HTTP API

### 2.1 核心接口

| Method | Path | 说明 |
|--------|------|------|
| `GET` | `/api/auth/status` | 返回当前是否启用 token 鉴权 |
| `GET` | `/api/state` | 返回完整系统状态快照 |
| `POST` | `/api/emergency_stop` | 触发硬件急停 |
| `GET` | `/api/network` | 返回主 IP / Tailscale IP / 网卡列表 |

### 2.2 日志接口

| Method | Path | 说明 |
|--------|------|------|
| `GET` | `/api/logs` | 获取可读日志文件列表 |
| `GET` | `/api/log-stream` | 获取内存中的实时日志历史页，支持 `?lines=200&offset=0` |
| `GET` | `/api/logs/{path}` | 读取指定日志文件，支持 `?lines=100&offset_from_tail=0` |

### 2.3 序列文件接口

| Method | Path | 说明 |
|--------|------|------|
| `GET` | `/api/sequences` | 列出项目根目录下可用序列文件 |
| `GET` | `/api/sequence?file=seq_xxx.json` | 读取单个序列文件并校验 |
| `POST` | `/api/sequences/save` | 保存序列文件并做规范化/校验 |

保存序列时请求体如下：

```json
{
  "file": "seq_demo.json",
  "data": {
    "name": "演示序列",
    "timeline": [
      {
        "time": 0,
        "car": {
          "speed": 0,
          "direction": "stop",
          "steering": 0
        },
        "gimbal": {
          "yaw": 0,
          "pitch": 0,
          "roll": 0
        },
        "lift": {
          "height": 0
        }
      }
    ]
  }
}
```

文件名规则：

- 必须是纯文件名，不能带目录
- 必须是 `.json`
- `save` 接口会自动补 `.json`
- `save` 接口会在缺失时自动补 `seq_` 前缀

### 2.4 传感器接口

| Method | Path | 说明 |
|--------|------|------|
| `GET` | `/api/sensors/status` | 获取传感器当前状态 |
| `POST` | `/api/sensors/start` | 启动传感器 |
| `POST` | `/api/sensors/stop` | 停止传感器 |
| `POST` | `/api/sensors/record` | 开始录制 |
| `POST` | `/api/sensors/stop_record` | 停止录制 |
| `POST` | `/api/sensors/replay` | 开始回放 |
| `POST` | `/api/sensors/stop_replay` | 停止回放 |
| `POST` | `/api/sensors/kill_all` | 强制停止所有传感器进程 |

`/api/sensors/replay` 支持查询参数：

- `bag_file`: 指定 bag 文件
- `loop`: 是否循环回放

### 2.5 录制文件浏览接口

| Method | Path | 说明 |
|--------|------|------|
| `GET` | `/api/recordings/folders` | 返回录制文件夹列表 |
| `GET` | `/api/recordings/folder/{folder_name}` | 返回指定文件夹内容 |

---

## 3. WebSocket API

### 3.1 `/ws` 连接流程

#### 未启用鉴权

1. 客户端连接 `/ws`
2. 服务端自动注册状态订阅
3. 客户端立即收到一条 `status`

#### 启用鉴权

可选认证方式：

1. 连接时使用 `ws://host:8000/ws?token=...`
2. 连接时带 `Authorization: Bearer <token>`
3. 连接后先发送：

```json
{
  "type": "auth",
  "data": {
    "token": "your-token"
  }
}
```

未认证成功前，除 `auth` 外的命令都会返回：

```json
{
  "type": "auth.result",
  "data": {
    "success": false,
    "error": "Authentication required"
  }
}
```

### 3.2 客户端命令

#### 云台

| `type` | `data` |
|--------|--------|
| `gimbal.set_pos` | `{ "axis": "yaw", "degrees": 10, "velocity": 5 }` |
| `gimbal.set_multi` | `{ "positions": { "yaw": 10, "pitch": -5 }, "velocity": 5 }` |
| `gimbal.home` | `{}` |
| `gimbal.stop` | `{}` |
| `gimbal.enable` | `{}` |
| `gimbal.disable` | `{}` |

#### 升降

| `type` | `data` |
|--------|--------|
| `lift.move_to` | `{ "position_mm": 500, "speed": 500 }` |
| `lift.home` | `{}` |
| `lift.stop` | `{}` |
| `lift.enable` | `{}` |
| `lift.disable` | `{}` |

#### 底盘

| `type` | `data` |
|--------|--------|
| `chassis.move` | `{ "direction": "forward", "speed": 0.5, "steering": 0 }` |
| `chassis.stop` | `{}` |
| `chassis.heartbeat` | `{}` — dead-man 续期，见下方说明 |
| `chassis.reset_odometry` | `{}` |

> **Dead-man 安全语义（手动底盘运动）**：经 `chassis.move` 下达的非停止运动
> 会在控制器层武装一个 0.8 s 的运动租约（`chassis/config.py` `Watchdog`）。
> 操作端在按住方向键期间每 250 ms 发送 `chassis.heartbeat` 续期；心跳超时、
> 操作连接断开（ConnectionManager 立即下发 `chassis.stop`）都会使车辆自动
> 停止。序列执行（10 ms 连发，`manual=False`）不受租约约束。心跳命令为
> 静默命令，不进入命令日志。空闲时心跳返回 `refreshed: false`，不是错误。

#### 序列

| `type` | `data` |
|--------|--------|
| `sequence.run` | `{ "file": "seq_landing.json" }` |
| `sequence.stop` | `{}` |
| `sequence.status` | `{}` |

#### 系统

| `type` | `data` |
|--------|--------|
| `enable_all` | `{}` |
| `disable_all` | `{}` |
| `get_enabled_status` | `{}` |
| `get_state` | `{}` |
| `emergency_stop` | `{}` |

#### 传感器

| `type` | `data` |
|--------|--------|
| `sensor.start` | `{}` |
| `sensor.stop` | `{}` |
| `sensor.record` | `{}` |
| `sensor.stop_record` | `{}` |
| `sensor.replay` | `{ "bag_file": "xxx.bag", "loop": false }` |
| `sensor.stop_replay` | `{}` |
| `sensor.kill_all` | `{}` |
| `sensor.status` | `{}` |
| `sensor.subscribe` | `{}` |

### 3.3 服务端事件

| `type` | 说明 |
|--------|------|
| `status` | 当前系统状态广播；连接后先发一次，之后约 20Hz 更新 |
| `state` | 对 `get_state` 的一次性响应 |
| `sequence.update` | 序列运行状态更新 |
| `sequence.run.result` | 序列启动结果 |
| `sequence.stop.result` | 序列停止结果 |
| `sequence.status.result` | 是否正在执行序列 |
| `enabled_status` | 全局使能状态 |
| `sensor.status` | 单次传感器状态快照 |
| `sensor.status.update` | 订阅后的传感器状态广播 |
| `auth.required` | 连接需要鉴权 |
| `auth.result` | 鉴权结果 |
| `error` | 未知命令、参数非法、运行异常 |
| `emergency_stop` | 急停广播事件 |

### 3.4 常见响应示例

#### 状态广播

```json
{
  "type": "status",
  "data": {
    "gimbal": {
      "yaw": 0,
      "pitch": 0,
      "roll": 0,
      "enabled": true
    },
    "lift": {
      "position_mm": 0,
      "target_mm": 0,
      "enabled": true
    },
    "chassis": {
      "speed": 0,
      "steering": 0,
      "gear": "P",
      "battery_voltage": 48.0,
      "battery_soc": 80.0,
      "odom_x": 0,
      "odom_y": 0,
      "odom_theta": 0
    },
    "timestamp": 1234567890.0,
    "sequence_running": false,
    "selected_sequence_file": null
  }
}
```

#### 序列回调

```json
{
  "type": "sequence.update",
  "data": {
    "status": "running",
    "running": true,
    "file": "seq_landing.json"
  }
}
```

```json
{
  "type": "sequence.update",
  "data": {
    "status": "completed",
    "running": false,
    "file": "seq_landing.json"
  }
}
```

#### 通用成功结果

```json
{
  "type": "lift.home.result",
  "data": {
    "success": true
  }
}
```

#### 运行错误

```json
{
  "type": "error",
  "data": {
    "message": "Invalid payload: speed must be a number"
  }
}
```

---

## 4. `/ws/logs` 实时日志流

### 4.1 认证

- 未启用 token：可直接连接
- 启用 token：需要在握手阶段提供 token，否则会以 `1008 Unauthorized` 关闭

### 4.2 数据格式

日志流发送的是带 ANSI 颜色的文本，不是 JSON。

### 4.2.1 历史与增量语义

- 默认连接 `/ws/logs` 时，服务端只推送新的增量日志，不自动回放整段历史
- 如需历史日志首屏或分页，应优先调用 `/api/log-stream`
- 如果确实需要在握手阶段回放少量历史，可附加 `history_limit` 与 `history_offset` 查询参数

### 4.3 客户端控制

- 发送 `ping`：服务端返回 `pong`
- 发送 `close`：服务端主动结束连接

---

## 5. 序列文件校验规则

### 5.1 允许范围

- `car.speed`: `0.0 ~ 2.0`
- `car.steering`: `-32.0 ~ 32.0`
- `gimbal.yaw/pitch/roll`: `-30.0 ~ 30.0`
- `lift.height`: `-500.0 ~ 1000.0`

### 5.2 结构要求

- `timeline` 必须是非空数组
- `timeline[0].time` 必须为 `0`
- `timeline.time` 必须单调不减
- `car.direction` 只能是 `forward` / `backward` / `stop`

### 5.3 兼容行为

- 新格式推荐使用 `lift.height`
- 旧格式里若把高度写在 `gimbal.height`，后端仍会兼容读取
