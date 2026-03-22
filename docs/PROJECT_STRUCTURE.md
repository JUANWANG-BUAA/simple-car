# SimpleCar 项目结构

## 目录概览

```
SimpleCar/
├── chassis/                    # 底盘控制模块
├── damiao/                     # 云台电机控制模块
├── lift/                       # 升降控制模块
├── log/                        # 日志系统模块
├── orchestrator/               # 序列执行编排器
├── web_backend/               # FastAPI 后端
├── web_frontend/              # Vue.js 前端
├── tests/                     # 测试文件
├── docs/                      # 文档
└── integrate/                 # 遗留 PyQt6 GUI (已弃用)
```

## 详细结构

### chassis/ - 底盘控制
```
chassis/
├── __init__.py            # 模块导出，单例包装
├── controller.py          # ChassisController 类
├── config.py              # CAN ID、控制参数
└── enums.py               # Gear 枚举 (P/R/N/D)
```

**功能**:
- 车辆运动控制 (前进/后退/停止/转向)
- 电池状态监控
- 轮速反馈
- 里程计追踪

### damiao/ - 云台控制
```
damiao/
├── __init__.py            # 模块导出，单例包装
├── controller.py          # MotorController 类
├── config.py              # CAN ID、限制参数
└── enums.py               # DM_Motor_Type, Control_Mode 枚举
```

**功能**:
- 3轴云台控制 (Yaw/Pitch/Roll)
- DM10010L 伺服电机控制
- 位置/速度控制模式

### lift/ - 升降控制
```
lift/
├── __init__.py            # 模块导出，单例包装
├── controller.py          # LiftController 类
├── config.py              # CAN ID、SDO 命令
└── enums.py               # ControlMode 枚举
```

**功能**:
- 升降平台位置控制
- 绝对/相对位置模式
- 0-1000mm 行程

### log/ - 日志系统
```
log/
├── __init__.py            # 模块导出
└── core.py                # Logger, ModuleInterface 类
```

**功能**:
- 彩色控制台输出
- 统一文件记录
- 多模块日志汇总 (backend)
- CAN 帧记录

### orchestrator/ - 序列执行
```
orchestrator/
├── __init__.py            # 模块导出
└── core.py                # Orchestrator 类（开环速度预设）
```

**功能**:
- JSON 时序文件执行
- 开环速度预设（velocity = distance / time）
- 单位换算（deg/s→rad/s, mm→pulse）
- time0 初始定位（闭环）

### web_backend/ - FastAPI 后端
```
web_backend/
├── run.py                 # 启动入口
├── app/
│   ├── main.py            # FastAPI 应用
│   ├── api/
│   │   ├── http.py        # HTTP API 路由
│   │   └── websocket.py   # WebSocket 处理器
│   ├── core/
│   │   └── hardware.py    # HardwareManager 单例
│   └── services/
│       └── websocket.py   # WebSocket 连接管理
└── app/static/            # 前端构建产物
```

**功能**:
- HTTP API (状态查询、日志读取、序列管理)
- WebSocket 实时通信 (20Hz 状态广播)
- 硬件管理器单例

### web_frontend/ - Vue.js 前端
```
web_frontend/
├── index.html             # HTML 入口
├── vite.config.js         # Vite 配置
├── package.json           # NPM 依赖
└── src/
    ├── main.js            # JS 入口
    ├── App.vue            # 根组件
    ├── router/
    │   └── index.js       # Vue Router 配置
    ├── stores/
    │   ├── hardware.js    # 硬件状态存储
    │   └── settings.js    # 用户设置存储
    ├── views/
    │   ├── DashboardView.vue      # 总览
    │   ├── GimbalView.vue         # 云台控制
    │   ├── LiftView.vue           # 升降控制
    │   ├── ChassisView.vue        # 底盘控制
    │   ├── SequenceView.vue       # 序列执行
    │   ├── SequenceEditorView.vue # 序列编辑器
    │   └── LogsView.vue           # 日志查看
    ├── components/        # 可复用组件
    └── utils/
        └── websocket.js   # WebSocket 客户端
```

**功能**:
- 实时状态显示
- 控制面板
- 日志浏览器 (彩色、倒序、筛选)
- 序列编辑器

### tests/ - 测试文件
```
tests/
├── test_chassis_simple.py    # 底盘简单测试
├── test_damiao_lift.py       # 云台+升降测试
└── test_complex_motion.py    # 复杂运动测试
```

## 关键设计

### 单例模式
所有硬件模块使用单例模式管理:
- `chassis` - 底盘控制器单例
- `motors` - 云台电机控制器单例
- `lift` - 升降控制器单例

### 日志系统
- 每个模块独立日志文件
- backend 模块汇总所有日志
- 支持彩色控制台输出
- 支持 CAN 帧记录

### Web 架构
- **后端**: FastAPI + WebSocket
- **前端**: Vue.js 3 + Pinia + Vite
- **通信**: WebSocket 20Hz 状态广播

## 文件命名规范

- **模块文件**: 小写 + 下划线 (`controller.py`)
- **类名**: PascalCase (`ChassisController`)
- **函数/变量**: snake_case (`send_control`)
- **常量**: UPPER_SNAKE_CASE (`CAN_CHANNEL`)

## 代码统计

| 模块 | 文件数 | 代码行数 |
|------|--------|----------|
| chassis | 4 | ~500 |
| damiao | 4 | ~400 |
| lift | 4 | ~450 |
| log | 2 | ~450 |
| orchestrator | 2 | ~750 |
| web_backend | 6 | ~600 |
| web_frontend | 15 | ~2500 |
| **总计** | **~35** | **~5650** |
