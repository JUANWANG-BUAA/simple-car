# Sensor Manager Module

ROS-based sensor node management with automatic simulation mode.

## Where to Look

| File | Lines | Purpose |
|------|-------|---------|
| `core.py` | ~830 | Active `SensorManagerV2` implementation and subprocess runtime |
| `ros_query.py` | ~220 | XML-RPC-first ROS graph query adapter with shell fallback |
| `providers/xmlrpc_query.py` | ~180 | Thin Python 3 ROS Master XML-RPC client |
| `factory.py` / `interfaces.py` | ~40 each | Sensor service singleton boundary |

### Key Classes

- `SensorManagerV2`: Singleton wrapper in `__init__.py`
- `SensorStatus`, `RecordStatus`: State enums
- `ProcessInfo`, `SensorNodeInfo`, `SensorManagerState`: Dataclasses with `to_dict()`

## Conventions

### Simulation Mode Detection
```python
def _detect_mode(self) -> str:
    if platform.system() in {"Windows", "Darwin"}:
        return "simulation"
    # Linux checks ROS availability
    if not os.path.exists(self.ros_path):
        return "simulation"
```

### Command Execution Locks (Anti-Spam)
```python
self._cmd_locks = {
    "start": threading.Lock(),
    "stop": threading.Lock(),
    "record": threading.Lock(),
    "stop_record": threading.Lock(),
    "replay": threading.Lock(),
    "stop_replay": threading.Lock(),
    "kill_all": threading.Lock(),
}

def _try_acquire_cmd_lock(self, name: str) -> bool:
    return self._cmd_locks[name].acquire(blocking=False)

def start(self) -> bool:
    if not self._try_acquire_cmd_lock("start"):
        return False
    try:
        return self._real_start() or self._sim_start()
    finally:
        self._release_cmd_lock("start")
```

### Auto-Update Thread (1Hz ROS Queries)
```python
def _start_auto_update(self):
    self._auto_update_running = True
    self._executor = concurrent.futures.ThreadPoolExecutor(max_workers=2)
    self._auto_update_thread = threading.Thread(target=self._auto_update_loop)
    self._auto_update_thread.daemon = True
    self._auto_update_thread.start()

def _auto_update_loop(self):
    while self._auto_update_running:
        if self._mode == "real":
            self._executor.submit(self._async_update_ros_info)
        else:
            self._sim_update_ros_info()  # Mock data
        time.sleep(1.0)
```

### ROS Query Pattern
```python
def query_ros_nodes(self):
    system_state = self._xmlrpc.system_state_map()
    if any(system_state.values()):
        node_map = self._build_node_graph(system_state)
        return [
            {
                "name": node_name,
                "publishing": node_info["publishing"],
                "subscribing": node_info["subscribing"],
                "services": node_info["services"],
            }
            for node_name, node_info in sorted(node_map.items())
        ]
    return self._query_ros_nodes_shell()
```

## Anti-Patterns

| Don't | Why | Correct |
|-------|-----|---------|
| Skip command locks | Causes duplicate executions | Always use `try/finally` with lock reset |
| Forget `_stop_auto_update()` | Thread leak on shutdown | Call in `stop()`, `_real_stop()`, `_sim_stop()` |
| Use real ROS commands in simulation | Will fail on desktop dev machines | Branch with `if self._mode == "simulation"` |
| Block main thread with ROS queries | Slows status broadcast | Use `ThreadPoolExecutor` for async queries |
| Forget `daemon=True` on threads | Prevents clean exit | Always set `daemon=True` for background threads |

## ROS Graph Data Structure

```python
# ROS Nodes (tree view)
ros_nodes: [{
    "name": "/rosout",
    "publishing": ["/rosout_agg"],
    "subscribing": ["/rosout"],
    "services": ["/rosout/set_logger_level"]
}]

# ROS Topics (tree view)  
ros_topics: [{
    "name": "/camera/image",
    "type": "sensor_msgs/Image",
    "publishers": ["/camera_node"],
    "subscribers": ["/viewer"]
}]
```
