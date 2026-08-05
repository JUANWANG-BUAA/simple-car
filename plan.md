# SimpleCar 类型注释与注释优化计划

## 目标
为整个 simple-car 项目优化：
1. **完整的类型注释**（函数参数、返回值、类属性、变量）
2. **精简的中文注释**（保留必要的业务逻辑注释，删除历史/冗余注释）
3. **删除多余内容**（如 "基于 xxx 重构" 等历史信息、过时的 TODO、重复注释）
4. **统一行尾为 LF**（当前很多文件使用 CR 行尾）

## 原则
- 模块 docstring 保留英文，简洁描述功能
- 类/方法 docstring：英文描述功能，关键业务逻辑用中文补充
- 行内注释：仅保留"为什么"（why），删除"是什么"（what）
- 删除所有 "基于 xxx 重构"、"功能完整版"、"与原代码一致" 等历史注释
- 删除所有 "修复：" 开头的开发过程注释（保留修复后的正确代码即可）
- 类型注释使用 `from __future__ import annotations` 以支持 Python 3.9+ 的 `list[str]` 等语法
- 对 `Any` 类型尽量细化，无法细化的保留 `Any`
- 保留安全相关的警告注释（如升降平台禁用后可能下滑）

## 阶段

### Stage 1 — 核心硬件模块
文件：
- `base.py`
- `can_utils.py`
- `main.py`
- `chassis/__init__.py`, `chassis/config.py`, `chassis/controller.py`, `chassis/enums.py`
- `lift/__init__.py`, `lift/config.py`, `lift/controller.py`, `lift/enums.py`
- `damiao/__init__.py`, `damiao/config.py`, `damiao/controller.py`, `damiao/enums.py`

### Stage 2 — Sensor / Orchestrator / Log 模块
文件：
- `sensor/` 下所有 `.py` 文件
- `orchestrator/` 下所有 `.py` 文件
- `log/` 下所有 `.py` 文件

### Stage 3 — Web 后端
文件：
- `web_backend/app/` 下所有 `.py` 文件
- `web_backend/run.py`

### Stage 4 — Tests（选择性）
文件：
- `tests/` 下核心测试文件（跳过过于实验性的）

### Stage 5 — 验证
- 运行 `pyright` 检查类型错误
- 运行 `python -m compileall` 检查语法错误
- 修复发现的问题

## 文件分组（用于并行子代理）

Group A: 根目录核心 + chassis
Group B: lift + damiao
Group C: sensor 模块（约 15 个文件）
Group D: orchestrator + log
Group E: web_backend（约 20 个文件）
Group F: tests（选择性，约 15 个核心测试文件）
