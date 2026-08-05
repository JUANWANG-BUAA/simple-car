# Damiao Rust Driver — 设计文档

## 项目定位

将 Python `damiao/` 模块移植为 Rust 库，提供最精简的达妙电机 CAN 驱动。运行于 NVIDIA Jetson (ARM64 Linux)，通过 SocketCAN 通信。

---

## 包结构

```
damiao/
├── Cargo.toml
└── src/
    ├── lib.rs      # 公开 API：DamiaoController 结构体
    ├── types.rs    # 类型定义：电机ID、控制模式、角度限制、状态反馈
    └── can.rs      # CAN 帧编解码：达妙协议 int<->float 转换
```

三文件，不多不少。

---

## 核心类型定义 (types.rs)

```rust
/// 电机轴标识
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub enum Axis { Yaw, Pitch, Roll }

/// 控制模式（仅贴本项目用到的）
#[derive(Debug, Clone, Copy)]
pub enum ControlMode { PosVel = 0x100 }

/// 单电机即时状态快照
#[derive(Debug, Clone, Copy)]
pub struct MotorStatus {
    pub position_rad: f32,   // 弧度
    pub velocity_rad_s: f32, // 弧度/秒
    pub torque_nm: f32,
}

/// 三轴状态集合
#[derive(Debug, Clone, Copy)]
pub struct GimbalStatus {
    pub yaw: MotorStatus,
    pub pitch: MotorStatus,
    pub roll: MotorStatus,
}
```

不定义 `DM_Motor_Type` 枚举（本项目中只有一个型号 DM10010L）。不定义 `DmActData` 结构体（三轴 CAN ID 固定，硬编码即可）。不定义 `Limits` 和 `Commands` 类——转为常量。

---

## 编解码模块 (can.rs)

纯函数，无状态：

```rust
/// CAN ID 常量
pub const CAN_ID_YAW: u32   = 0x001;
pub const CAN_ID_PITCH: u32 = 0x002;
pub const CAN_ID_ROLL: u32  = 0x003;
pub const MST_ID_YAW: u32   = 0x701;
pub const MST_ID_PITCH: u32 = 0x702;
pub const MST_ID_ROLL: u32  = 0x703;
pub const CMD_OFFSET: u32   = 0x100;
pub const QUERY_ID: u32     = 0x7FF;

/// 角度限制（与 Python GimbalLimits 一致）
pub const YAW_MAX_RAD: f32   = 0.5236;   // 30°
pub const YAW_MIN_RAD: f32   = -0.5236;
pub const PITCH_MAX_RAD: f32 = 0.5236;
pub const PITCH_MIN_RAD: f32 = -0.5236;
pub const ROLL_MAX_RAD: f32  = 0.5236;
pub const ROLL_MIN_RAD: f32  = -0.5236;

/// 电机限制（DM10010L: 12.5 rad / 35 rad/s / 200 Nm）
pub const POS_LIMIT: f32  = 12.5;
pub const VEL_LIMIT: f32  = 25.0;
pub const TAU_LIMIT: f32  = 200.0;

/// 构建 set_pos_vel 控制帧 (CMD_ID = motor_can_id | 0x100)
pub fn encode_pos_vel(motor_id: u32, pos_rad: f32, vel_rad: f32) -> (u32, [u8; 8]);

/// 解析电机反馈帧 (8 字节 -> MotorStatus)
pub fn decode_feedback(master_id: u32, data: &[u8; 8]) -> MotorStatus;

/// 构建查询帧
pub fn encode_query(motor_id: u32) -> (u32, [u8; 8]);

/// 构建使能帧 (0xFF x7 + 0xFC)
pub fn encode_enable(motor_id: u32) -> (u32, [u8; 8]);

/// 构建禁用帧 (0xFF x7 + 0xFD)
pub fn encode_disable(motor_id: u32) -> (u32, [u8; 8]);

/// uint <-> float 转换（与 Python _uint_to_float 一致）
pub fn uint_to_float(x: u32, x_min: f32, x_max: f32, bits: u8) -> f32;
pub fn float_to_uint(x: f32, x_min: f32, x_max: f32, bits: u8) -> u32;
```

编解码规则与 Python 完全一致：
- pos: 16bit uint，范围 ±12.5 rad
- vel: 12bit uint，范围 ±25 rad/s
- tau: 12bit uint，范围 ±200 Nm

---

## 控制器结构体 (lib.rs)

```rust
pub struct DamiaoController {
    /// SocketCAN socket fd
    socket: Option<Socket>,

    /// 是否模拟模式
    simulation: bool,

    /// 三轴最新缓存状态（由接收线程更新）
    yaw_status: RwLock<MotorStatus>,
    pitch_status: RwLock<MotorStatus>,
    roll_status: RwLock<MotorStatus>,

    /// 是否已使能
    enabled: AtomicBool,

    /// 控制线程退出信号
    shutdown: Arc<AtomicBool>,

    /// 接收线程句柄
    recv_thread: Option<JoinHandle<()>>,
}
```

公开方法（与 Python singleton 的接口对齐）：

```rust
impl DamiaoController {
    /// 构造函数。simulation=true 时不连接 CAN
    pub fn new(simulation: bool) -> Result<Self>;

    /// 设置单个轴位置（角度制输入，自动限幅）
    pub fn set_pos(&self, axis: Axis, degrees: f32, velocity: Option<f32>) -> Result<()>;

    /// 批量设置
    pub fn set_multi(&self, positions: &[(Axis, f32)], velocity: Option<f32>) -> Result<()>;

    /// 读最新缓存状态
    pub fn status(&self, axis: Axis) -> MotorStatus;
    pub fn all_status(&self) -> GimbalStatus;

    /// 使能 / 禁用
    pub fn enable(&self) -> Result<()>;
    pub fn disable(&self) -> Result<()>;
    pub fn is_enabled(&self) -> bool;

    /// 停止（保持当前位置）
    pub fn stop(&self) -> Result<()>;

    /// 回零
    pub fn home(&self);

    /// 析构时自动关闭
}
```

---

## 内部运转方式

```
                  ┌──────────────────────┐
  set_pos(yaw,15) │  DamiaoController    │
  ────────────────┤                      │
                  │  enabled check →     │
                  │  clamp(±30°) →       │
                  │  encode_pos_vel →    │  send() ──► SocketCAN
                  │  write(socket_fd)    │
                  │                      │
                  │  recv_loop (线程)     │◄── recv() ── SocketCAN
                  │  decode_feedback →   │
                  │  update RwLock       │
                  └──────────────────────┘
```

1. **发送**：主线程直接 `write()` 到 socket，非阻塞，无队列
2. **接收**：独立线程阻塞在 `read()` 上，解析后写 `RwLock`
3. **读状态**：`status()` 直接读 `RwLock`（瞬时快照，无 await）
4. **查询帧**：接收线程中每 500ms 发出一次 `encode_query`

---

## 模拟模式

`simulation: true` 时：

- `socket = None`，所有 `send()` 只 println 不发送
- 接收线程改为 **模拟循环**：每 10ms 按 `_cmd_pos / _cmd_vel` 更新内部状态（与 Python `_sim_loop` 一致）
- 状态通过同样 `RwLock` 暴露，上层代码无需区分模拟/真实

---

## Cargo.toml 依赖

```toml
[package]
name = "damiao"
version = "0.1.0"
edition = "2021"

[dependencies]
socket2 = "0.5"     # SocketCAN raw socket (AF_CAN)
libc = "0.2"        # 系统调用 & 常量
```

最低依赖，零运行时。不引入 tokio/async——同步阻塞收帧对于机电系统足够。

`can-rs` 等 SocketCAN 封装库的抽象层次对"发送裸 8 字节帧"来说太重，不如直接用 `socket2 + libc`

---

## 与 Python 版的差异（简化之处）

| Python | Rust | 简化原因 |
|--------|------|----------|
| `HardwareSingleton` 双检锁 | 无，用户自持 `DamiaoController` | Rust 无全局可变状态压力，借用检查器保证唯一访问 |
| `DmActData` / `Motor` 类 | `Axis` 枚举 + 三字段 | 轴数固定为 3，不需要字典查找 |
| `DM_Motor_Type` 14 种 | 硬编码 DM10010L 参数 | 本项目只用一种 |
| `RepeatedLogLimiter` | 无 | 最小实现不包含日志限流 |
| `can_utils.py` 多层 fallback | 单层 try-connect | 用户通过 `simulation: true` 显式选择 |
| `recover_driver/bus` | 无 | 最小实现不包含恢复逻辑（可由外层重连） |
| `context manager` | `Drop` trait | Rust 原生 RAII |
| `_ensure_safe_pitch_before_close` | 无 | 最小实现交由上层处理 |

---

## 使用示例

```rust
// main.rs
use damiao::{DamiaoController, Axis};

fn main() -> Result<()> {
    // 生产中: DamiaoController::new(false)
    // 开发/无硬件: DamiaoController::new(true)
    let gimbal = DamiaoController::new(true)?;

    gimbal.enable()?;
    gimbal.set_pos(Axis::Yaw, 15.0, None)?;     // yaw 转 15°
    gimbal.set_pos(Axis::Pitch, -10.0, Some(5.0))?; // pitch -10°, 5°/s

    let s = gimbal.status(Axis::Yaw);
    println!("Yaw: {:.2} rad", s.position_rad);

    // Drop 时自动关闭
    Ok(())
}
```

这就是 Rust 版 damiao 驱动的最简设计。三文件、无 async、同步 + 单接收线程、模拟模式内置、RAII 生命周期管理。总代码量预计 250-300 行。
