# SimpleCar 测试策略文档

**版本:** 1.0
**日期:** 2026-03-23
**状态:** 建议文档（未实施）

---

## 1. 现状分析

### 1.1 当前测试情况

| 文件 | 类型 | 问题 |
|------|------|------|
| `tests/test_chassis_simple.py` | 手动演示 | 无断言，依赖硬件/仿真，非自动化 |
| `tests/test_damiao_lift.py` | 手动演示 | 无断言，需要人工观察结果 |
| `tests/test_complex_motion.py` | 手动演示 | 场景演示，无自动化验证 |
| `tests/test_openloop_orchestrator.py` | 半自动化 | 有断言但非 pytest 格式，无法 CI 集成 |
| `web_frontend/` | 无测试 | 前端完全没有测试文件 |

### 1.2 测试挑战

1. **硬件依赖**: CAN 总线通信需要真实硬件或仿真环境
2. **单例模式**: 全局状态导致测试隔离困难
3. **异步代码**: WebSocket、线程池需要特殊测试策略
4. **跨平台**: Windows 仿真 vs Linux 真实模式
5. **ROS 依赖**: 传感器管理模块依赖 ROS 环境

---

## 2. 测试分层架构

```
┌─────────────────────────────────────────────────────────┐
│                    E2E Tests (端到端)                    │
│         Playwright/Selenium - Web UI 完整流程           │
├─────────────────────────────────────────────────────────┤
│               Integration Tests (集成测试)               │
│    WebSocket 通信、硬件联动、序列执行、前后端集成        │
├─────────────────────────────────────────────────────────┤
│                 Unit Tests (单元测试)                    │
│   纯函数、工具类、数据模型、状态计算、单位换算          │
└─────────────────────────────────────────────────────────┘
```

---

## 3. Python 后端测试建议

### 3.1 测试框架选择

```bash
# 推荐依赖
pip install pytest pytest-asyncio pytest-mock pytest-cov
```

- **pytest**: 主测试框架
- **pytest-asyncio**: 异步测试支持
- **pytest-mock**: Mock 支持
- **pytest-cov**: 覆盖率报告

### 3.2 目录结构建议

```
tests/
├── conftest.py              # 共享 fixtures
├── unit/                    # 单元测试（不依赖硬件）
│   ├── test_lift_utils.py   # 单位换算函数
│   ├── test_orchestrator_calc.py  # 速度计算逻辑
│   ├── test_models.py       # 数据模型
│   └── test_log_colors.py   # 日志颜色化
├── integration/             # 集成测试（仿真模式）
│   ├── test_chassis_sim.py
│   ├── test_damiao_sim.py
│   ├── test_lift_sim.py
│   ├── test_hardware_manager.py
│   └── test_websocket.py
└── e2e/                     # 端到端测试
    └── test_sequence_execution.py
```

### 3.3 核心测试用例建议

#### 3.3.1 单元测试（高优先级）

**A. 单位换算函数** - `tests/unit/test_lift_utils.py`

```python
# 这些是纯函数，最容易测试
class TestUnitConversion:
    def test_mm_to_pulse_integer(self):
        from lift import mm_to_pulse
        assert mm_to_pulse(1) == 10000      # 1mm = 10000 pulses
        assert mm_to_pulse(100) == 1000000  # 100mm = 1M pulses
        assert mm_to_pulse(0) == 0

    def test_pulse_to_mm(self):
        from lift import pulse_to_mm
        assert pulse_to_mm(10000) == 1.0
        assert pulse_to_mm(50000) == 5.0

    def test_round_trip_conversion(self):
        from lift import mm_to_pulse, pulse_to_mm
        original = 123.456
        pulses = mm_to_pulse(original)
        result = pulse_to_mm(pulses)
        assert abs(result - original) < 0.001  # 浮点精度

    def test_negative_values(self):
        from lift import mm_to_pulse
        assert mm_to_pulse(-10) == -100000  # 支持负位置
```

**B. 云台速度计算** - `tests/unit/test_gimbal_speed.py`

```python
class TestGimbalSpeedCalculation:
    def test_basic_speed_calculation(self):
        """30° / 2s = 15 deg/s"""
        # 提取 _calc_gimbal_speeds 逻辑为独立函数进行测试
        result = calc_gimbal_speed(
            start={'yaw': 0, 'pitch': 0, 'roll': 0},
            end={'yaw': 30, 'pitch': 0, 'roll': 0},
            duration=2.0
        )
        assert result['yaw'] == 15.0

    def test_max_speed_limit(self):
        """速度应被限制在 30 deg/s"""
        result = calc_gimbal_speed(
            start={'yaw': 0, 'pitch': 0, 'roll': 0},
            end={'yaw': 100, 'pitch': 0, 'roll': 0},
            duration=1.0
        )
        assert result['yaw'] <= 30.0

    def test_zero_duration_uses_max_speed(self):
        """duration=0 时应使用最大速度"""
        result = calc_gimbal_speed(
            start={'yaw': 0, 'pitch': 0, 'roll': 0},
            end={'yaw': 10, 'pitch': 0, 'roll': 0},
            duration=0
        )
        assert result['yaw'] == 30.0  # MAX_GIMBAL_VELOCITY_DEG

    def test_zero_distance_zero_speed(self):
        """距离为0时速度应为0"""
        result = calc_gimbal_speed(
            start={'yaw': 10, 'pitch': 0, 'roll': 0},
            end={'yaw': 10, 'pitch': 0, 'roll': 0},
            duration=2.0
        )
        assert result['yaw'] == 0
```

**C. 升降速度计算** - `tests/unit/test_lift_speed.py`

```python
class TestLiftSpeedCalculation:
    def test_basic_speed_calculation(self):
        """100mm / 2s = 50mm/s -> speed_param"""
        result = calc_lift_speed_param(
            start_pulse=0,
            end_pulse=1_000_000,  # 100mm
            duration=2.0
        )
        # 公式: distance / (duration * 100)
        # 1_000_000 / 200 = 5000，但限制在 1200
        assert result == 1200

    def test_min_speed_limit(self):
        """速度参数最小为 1"""
        result = calc_lift_speed_param(
            start_pulse=0,
            end_pulse=100,  # 非常小的距离
            duration=10.0
        )
        assert result >= 1

    def test_zero_distance_returns_min(self):
        """距离为0时返回最小速度参数"""
        result = calc_lift_speed_param(
            start_pulse=500_000,
            end_pulse=500_000,
            duration=2.0
        )
        assert result >= 1
```

**D. 数据模型验证** - `tests/unit/test_models.py`

```python
class TestStateModels:
    def test_gimbal_state_to_dict(self):
        from web_backend.app.core.hardware import GimbalState
        state = GimbalState(yaw=10.5, pitch=-5.0, roll=0.0, enabled=True)
        d = state.to_dict()
        assert d['yaw'] == 10.5
        assert d['pitch'] == -5.0
        assert d['enabled'] is True

    def test_chassis_state_defaults(self):
        from web_backend.app.core.hardware import ChassisState
        state = ChassisState()
        assert state.speed == 0.0
        assert state.gear == 'P'
        assert state.battery_soc == 0.0

    def test_system_state_composition(self):
        from web_backend.app.core.hardware import SystemState, GimbalState, LiftState, ChassisState
        system = SystemState(
            gimbal=GimbalState(),
            lift=LiftState(),
            chassis=ChassisState(),
            timestamp=12345.0
        )
        d = system.to_dict()
        assert 'gimbal' in d
        assert 'lift' in d
        assert 'chassis' in d
        assert 'timestamp' in d
```

**E. 序列加载** - `tests/unit/test_sequence_loading.py`

```python
import json
import tempfile
import os

class TestSequenceLoading:
    def test_load_valid_sequence(self):
        from orchestrator import Orchestrator

        sequence = {
            "timeline": [
                {"time": 0, "car": {"speed": 0, "direction": "forward", "steering": 0},
                 "gimbal": {"yaw": 0, "pitch": 0, "roll": 0, "height": 0}},
                {"time": 2, "car": {"speed": 0.5, "direction": "forward", "steering": 5},
                 "gimbal": {"yaw": 15, "pitch": -10, "roll": 0, "height": 100}}
            ]
        }

        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(sequence, f)
            f.flush()

            try:
                orch = Orchestrator()
                orch.load(f.name)
                assert len(orch.timeline) == 2
                assert orch.timeline[0].time == 0
                assert orch.timeline[1].yaw == 15
            finally:
                os.unlink(f.name)

    def test_load_missing_file_raises(self):
        from orchestrator import Orchestrator
        orch = Orchestrator()
        # 应该抛出 FileNotFoundError 或自定义异常
        with pytest.raises((FileNotFoundError, Exception)):
            orch.load("nonexistent.json")

    def test_load_invalid_json_raises(self):
        from orchestrator import Orchestrator

        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write("{ invalid json }")
            f.flush()

            try:
                orch = Orchestrator()
                with pytest.raises(json.JSONDecodeError):
                    orch.load(f.name)
            finally:
                os.unlink(f.name)
```

#### 3.3.2 集成测试（中优先级）

**A. 硬件管理器（仿真模式）** - `tests/integration/test_hardware_manager.py`

```python
import pytest
import platform

@pytest.fixture
def hardware_manager():
    """创建仿真模式的硬件管理器"""
    # 强制仿真模式
    from web_backend.app.core.hardware import HardwareManager
    # 需要重构 HardwareManager 支持显式传入 simulation=True
    manager = HardwareManager()
    yield manager
    manager.shutdown()

class TestHardwareManagerSim:
    def test_initial_state(self, hardware_manager):
        """初始状态应该全为默认值"""
        state = hardware_manager.get_state()
        assert state.gimbal.yaw == 0.0
        assert state.lift.position_mm == 0.0
        assert state.chassis.speed == 0.0

    def test_gimbal_set_position(self, hardware_manager):
        """仿真模式下设置云台位置"""
        hardware_manager.gimbal_set_multi({'yaw': 15, 'pitch': -5, 'roll': 0})
        state = hardware_manager.get_state()
        # 仿真模式下位置应该更新
        assert abs(state.gimbal.yaw - 15.0) < 0.1

    def test_lift_move_to(self, hardware_manager):
        """仿真模式下移动升降"""
        hardware_manager.lift_move_to(500)  # 500mm
        state = hardware_manager.get_state()
        # 检查目标位置
        assert state.lift.target_mm == 500.0
```

**B. WebSocket 通信** - `tests/integration/test_websocket.py`

```python
import pytest
import asyncio
import websockets
import json

@pytest.fixture
async def ws_client():
    """WebSocket 客户端 fixture"""
    uri = "ws://localhost:8000/ws"
    async with websockets.connect(uri) as ws:
        yield ws

@pytest.mark.asyncio
class TestWebSocket:
    async def test_state_broadcast(self, ws_client):
        """测试状态广播"""
        # 等待状态更新
        msg = await asyncio.wait_for(ws_client.recv(), timeout=5.0)
        data = json.loads(msg)
        assert data['type'] == 'state.update'
        assert 'gimbal' in data['data']
        assert 'lift' in data['data']
        assert 'chassis' in data['data']

    async def test_gimbal_command(self, ws_client):
        """测试云台命令"""
        cmd = {
            'type': 'gimbal.set_multi',
            'data': {'positions': {'yaw': 10, 'pitch': 0, 'roll': 0}, 'velocity': 5}
        }
        await ws_client.send(json.dumps(cmd))
        # 等待状态更新反映变化
        await asyncio.sleep(0.5)

    async def test_emergency_stop(self, ws_client):
        """测试紧急停止"""
        cmd = {'type': 'emergency_stop'}
        await ws_client.send(json.dumps(cmd))
        # 验证收到紧急停止确认
        msg = await asyncio.wait_for(ws_client.recv(), timeout=2.0)
        data = json.loads(msg)
        assert data['type'] == 'emergency_stop'
```

**C. 传感器管理器（模拟模式）** - `tests/integration/test_sensor_manager.py`

```python
import pytest

@pytest.fixture
def sensor_manager_sim():
    """创建模拟模式的传感器管理器"""
    from sensor_manager_module import SensorManagerV2, reset_sensor_manager
    reset_sensor_manager()

    manager = SensorManagerV2(
        workspace="/fake/workspace",
        bag_path="/fake/bag",
        ros_path="/fake/ros"
    )
    # 强制模拟模式
    manager._simulation = True
    yield manager

    manager.stop()
    reset_sensor_manager()

class TestSensorManagerSim:
    def test_mode_detection(self, sensor_manager_sim):
        """Windows 下应自动检测为模拟模式"""
        assert sensor_manager_sim.mode == 'simulation'

    def test_start_stop(self, sensor_manager_sim):
        """测试启动和停止"""
        result = sensor_manager_sim.start()
        # 模拟模式下应该成功
        assert result is True

        sensor_manager_sim.stop()
        status = sensor_manager_sim.status()
        assert status.roscore.status == 'stopped'

    def test_simulated_ros_graph(self, sensor_manager_sim):
        """模拟模式应生成模拟的 ROS 图"""
        sensor_manager_sim.start()
        graph = sensor_manager_sim.get_ros_graph()

        assert len(graph['nodes']) > 0
        assert len(graph['topics']) > 0
```

### 3.4 Fixtures 建议 (`tests/conftest.py`)

```python
import pytest
import tempfile
import os
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))


@pytest.fixture
def mock_can_bus(mocker):
    """Mock CAN 总线，避免真实硬件依赖"""
    mock_bus = mocker.MagicMock()
    mock_bus.send = mocker.MagicMock()
    mock_bus.recv = mocker.MagicMock(return_value=None)
    return mock_bus


@pytest.fixture
def simulation_mode(monkeypatch):
    """强制仿真模式"""
    monkeypatch.setenv('SIMULATION', '1')
    # 在 Windows 上已经是仿真模式


@pytest.fixture
def temp_sequence_file():
    """创建临时序列文件"""
    sequence = {
        "timeline": [
            {"time": 0, "car": {"speed": 0, "direction": "forward", "steering": 0},
             "gimbal": {"yaw": 0, "pitch": 0, "roll": 0, "height": 0}},
            {"time": 5, "car": {"speed": 0, "direction": "forward", "steering": 0},
             "gimbal": {"yaw": 0, "pitch": 0, "roll": 0, "height": 0}}
        ]
    }

    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        import json
        json.dump(sequence, f)
        f.flush()
        yield f.name

    os.unlink(f.name)


@pytest.fixture(autouse=True)
def reset_singletons():
    """每个测试后重置单例状态"""
    yield
    # 重置所有单例
    try:
        from chassis import chassis
        chassis.close()
    except:
        pass
    try:
        from damiao import motors
        motors.close()
    except:
        pass
    try:
        from lift import lift
        lift.close()
    except:
        pass
    try:
        from sensor_manager_module import reset_sensor_manager
        reset_sensor_manager()
    except:
        pass
```

### 3.5 单例测试隔离策略

项目的单例模式是测试的主要挑战。建议：

1. **重构建议**: 为每个 Controller 添加 `reset()` 方法用于测试清理
2. **测试顺序**: 使用 `pytest-random-order` 随机化测试顺序，发现依赖问题
3. **隔离 fixture**: 每个测试使用独立的单例实例

```python
# 在 chassis/controller.py 中添加（可选）
class ChassisController:
    @classmethod
    def reset_for_testing(cls):
        """仅用于测试，重置单例状态"""
        cls._instance = None
```

---

## 4. 前端测试建议

### 4.1 测试框架选择

```bash
cd web_frontend
npm install -D vitest @vue/test-utils happy-dom @vitest/coverage-v8
```

- **Vitest**: Vite 原生测试框架，速度极快
- **@vue/test-utils**: Vue 组件测试工具
- **happy-dom**: 轻量级 DOM 环境

### 4.2 配置文件 (`web_frontend/vitest.config.ts`)

```typescript
import { defineConfig } from 'vitest/config'
import vue from '@vitejs/plugin-vue'
import { fileURLToPath } from 'node:url'

export default defineConfig({
  plugins: [vue()],
  test: {
    environment: 'happy-dom',
    coverage: {
      provider: 'v8',
      reporter: ['text', 'html'],
      exclude: ['node_modules/', 'src/**/*.d.ts']
    }
  },
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    }
  }
})
```

### 4.3 目录结构建议

```
web_frontend/src/
├── __tests__/
│   ├── setup.ts              # 测试环境设置
│   ├── stores/
│   │   ├── hardware.test.ts  # 硬件状态 store 测试
│   │   └── sensors.test.ts   # 传感器 store 测试
│   ├── utils/
│   │   └── websocket.test.ts # WebSocket 工具测试
│   └── components/
│       └── GimbalControl.test.ts
```

### 4.4 核心测试用例

**A. Pinia Store 测试** - `src/__tests__/stores/hardware.test.ts`

```typescript
import { describe, it, expect, beforeEach } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import { useHardwareStore } from '@/stores/hardware'

describe('Hardware Store', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
  })

  it('should have correct initial state', () => {
    const store = useHardwareStore()
    expect(store.gimbal.yaw).toBe(0)
    expect(store.gimbal.pitch).toBe(0)
    expect(store.gimbal.roll).toBe(0)
    expect(store.lift.position_mm).toBe(0)
    expect(store.chassis.speed).toBe(0)
  })

  it('should update gimbal state', () => {
    const store = useHardwareStore()
    store.updateGimbal({ yaw: 15, pitch: -5, roll: 0, enabled: true })
    expect(store.gimbal.yaw).toBe(15)
    expect(store.gimbal.pitch).toBe(-5)
    expect(store.gimbal.enabled).toBe(true)
  })

  it('should reset odometry', () => {
    const store = useHardwareStore()
    store.updateChassis({
      speed: 0.5,
      steering: 0,
      gear: 'D',
      odom_x: 10,
      odom_y: 5,
      odom_theta: 0.5
    })
    expect(store.chassis.odom_x).toBe(10)
  })
})
```

**B. WebSocket 工具测试** - `src/__tests__/utils/websocket.test.ts`

```typescript
import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest'
import { WebSocketClient } from '@/utils/websocket'

describe('WebSocketClient', () => {
  let client: WebSocketClient
  let mockWs: WebSocket

  beforeEach(() => {
    mockWs = {
      send: vi.fn(),
      close: vi.fn(),
      readyState: WebSocket.OPEN
    } as any

    client = new WebSocketClient('ws://localhost:8000/ws')
    // 注入 mock
    ;(client as any).ws = mockWs
  })

  afterEach(() => {
    client.disconnect()
  })

  it('should send gimbal command', () => {
    client.sendGimbalCommand({ yaw: 10, pitch: 0, roll: 0 }, 5)
    expect(mockWs.send).toHaveBeenCalledWith(
      JSON.stringify({
        type: 'gimbal.set_multi',
        data: { positions: { yaw: 10, pitch: 0, roll: 0 }, velocity: 5 }
      })
    )
  })

  it('should send emergency stop', () => {
    client.emergencyStop()
    expect(mockWs.send).toHaveBeenCalledWith(
      JSON.stringify({ type: 'emergency_stop' })
    )
  })

  it('should handle reconnection', async () => {
    const onConnect = vi.fn()
    client.onConnect(onConnect)

    // 模拟断开
    ;(mockWs as any).readyState = WebSocket.CLOSED

    // 触发重连逻辑（需要实现）
    // await client.reconnect()
    // expect(onConnect).toHaveBeenCalled()
  })
})
```

**C. 组件测试** - `src/__tests__/components/GimbalControl.test.ts`

```typescript
import { describe, it, expect, vi } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import GimbalView from '@/views/GimbalView.vue'

describe('GimbalView', () => {
  it('should render gimbal controls', () => {
    setActivePinia(createPinia())

    const wrapper = mount(GimbalView, {
      global: {
        mocks: {
          $router: { push: vi.fn() }
        }
      }
    })

    // 检查是否有 Yaw/Pitch/Roll 控制元素
    expect(wrapper.text()).toContain('Yaw')
    expect(wrapper.text()).toContain('Pitch')
    expect(wrapper.text()).toContain('Roll')
  })

  it('should call gimbal command on button click', async () => {
    setActivePinia(createPinia())

    const wrapper = mount(GimbalView, {
      global: {
        mocks: {
          $router: { push: vi.fn() }
        }
      }
    })

    // 找到归零按钮并点击
    const homeButton = wrapper.find('[data-testid="home-button"]')
    if (homeButton.exists()) {
      await homeButton.trigger('click')
      // 验证 store 或 WebSocket 调用
    }
  })
})
```

---

## 5. 测试运行配置

### 5.1 pytest 配置 (`pytest.ini`)

```ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
asyncio_mode = auto
addopts = -v --tb=short
markers =
    unit: Unit tests (no hardware dependency)
    integration: Integration tests (may use simulation)
    e2e: End-to-end tests
    slow: Slow running tests
filterwarnings =
    ignore::DeprecationWarning
```

### 5.2 运行命令

```bash
# 运行所有测试
pytest

# 只运行单元测试
pytest -m unit

# 只运行集成测试（仿真模式）
pytest -m integration

# 跳过慢测试
pytest -m "not slow"

# 生成覆盖率报告
pytest --cov=. --cov-report=html

# 并行运行
pytest -n auto
```

### 5.3 前端测试命令 (`web_frontend/package.json`)

```json
{
  "scripts": {
    "test": "vitest",
    "test:run": "vitest run",
    "test:coverage": "vitest run --coverage",
    "test:ui": "vitest --ui"
  }
}
```

---

## 6. CI/CD 集成建议

### 6.1 GitHub Actions 配置 (`.github/workflows/test.yml`)

```yaml
name: Tests

on:
  push:
    branches: [ main, master ]
  pull_request:
    branches: [ main, master ]

jobs:
  python-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.10'

      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-asyncio pytest-mock pytest-cov

      - name: Run unit tests
        run: pytest -m unit --cov=. --cov-report=xml

      - name: Upload coverage
        uses: codecov/codecov-action@v4
        with:
          files: coverage.xml

  frontend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Set up Node.js
        uses: actions/setup-node@v4
        with:
          node-version: '18'
          cache: 'npm'
          cache-dependency-path: web_frontend/package-lock.json

      - name: Install dependencies
        working-directory: web_frontend
        run: npm ci

      - name: Run tests
        working-directory: web_frontend
        run: npm run test:coverage
```

---

## 7. 测试覆盖率目标

| 模块 | 目标覆盖率 | 优先级 |
|------|-----------|--------|
| `lift/__init__.py` (单位换算) | 100% | 高 |
| `orchestrator/core.py` (计算逻辑) | 90% | 高 |
| `web_backend/app/core/hardware.py` | 80% | 中 |
| `chassis/controller.py` | 70% | 中 |
| `damiao/controller.py` | 70% | 中 |
| `sensor_manager_module/` | 60% | 低 |
| `web_frontend/src/stores/` | 80% | 中 |
| `web_frontend/src/utils/` | 90% | 高 |

---

## 8. 实施优先级

### Phase 1: 基础设施 (1-2 天)
1. 添加 pytest 配置和依赖
2. 创建 `conftest.py` fixtures
3. 添加前端 vitest 配置

### Phase 2: 单元测试 (3-5 天)
1. 单位换算函数测试
2. 速度计算逻辑测试
3. 数据模型测试
4. 前端 Store 测试

### Phase 3: 集成测试 (3-5 天)
1. 硬件管理器仿真测试
2. WebSocket 通信测试
3. 序列执行测试

### Phase 4: CI/CD (1 天)
1. GitHub Actions 配置
2. 覆盖率报告

---

## 9. 注意事项

### 9.1 测试隔离

由于项目大量使用全局单例，测试时需要特别注意：

```python
# 错误做法：单例状态泄漏
def test_case1():
    chassis.forward(speed=0.5)  # 修改了全局状态

def test_case2():
    # chassis 仍然是 test_case1 修改后的状态！
    pass

# 正确做法：使用 fixture 重置
@pytest.fixture(autouse=True)
def reset_all():
    yield
    chassis.close()  # 重置单例
```

### 9.2 仿真模式测试

在 CI 环境（无真实硬件）中运行测试时，确保仿真模式正确激活：

```python
# 方式1：环境变量
import os
os.environ['SIMULATION'] = '1'

# 方式2：平台检测（Windows 自动仿真）
import platform
assert platform.system() == 'Windows'  # CI 应在 Windows 或 mock
```

### 9.3 异步测试

WebSocket 和硬件管理器使用异步代码，需要正确配置：

```python
# pytest.ini
[pytest]
asyncio_mode = auto

# 测试代码
@pytest.mark.asyncio
async def test_websocket():
    await some_async_operation()
```

---

## 10. 总结

本文档提供了 SimpleCar 项目的完整测试策略。主要建议：

1. **优先单元测试**: 纯函数和计算逻辑最容易测试，ROI 最高
2. **利用仿真模式**: Windows 环境自动仿真，可用于测试大部分功能
3. **解决单例问题**: 通过 fixtures 和 reset 方法确保测试隔离
4. **前后端分离**: Python 用 pytest，前端用 Vitest
5. **CI 集成**: 自动化测试流程，保证代码质量

**下一步行动**:
1. 添加 `pytest.ini` 和 `conftest.py`
2. 实现 `tests/unit/` 目录下的第一批单元测试
3. 配置前端 `vitest.config.ts`
4. 逐步提高覆盖率

---

*文档作者: Claude Code*
*最后更新: 2026-03-23*
