# SimpleCar 数据采集车控制系统

[English](./README_en.md) | 中文

## 项目简介

SimpleCar 是一款基于 Python 的数据采集车控制系统，运行于 NVIDIA Jetson (ARM64 Linux)。通过 CAN 总线控制云台、升降和底盘三个子系统，提供 Web 端控制界面。

## 功能特性

- **底盘控制**: 前进/后退/转向/刹车，里程计追踪，电池状态监控
- **云台控制**: 3轴电机 (Yaw/Pitch/Roll)，DM10010L 伺服电机
- **升降控制**: 绝对/相对位置模式，0-1000mm 行程
- **序列执行**: JSON 时序文件自动控制，支持轨迹跟踪
- **Web 控制**: Vue.js + FastAPI 实时控制界面，支持日志彩色显示
- **仿真模式**: Windows 下自动启用（无需硬件）
- **日志系统**: 彩色控制台输出，统一文件记录，支持 HTTP/WebSocket 日志汇总

## 快速开始

### 1. 环境配置

```bash
# 创建 conda 环境
conda env create -f integrate/environment.yml
conda activate car

# 安装前端依赖
cd web_frontend
npm install
```

### 2. 启动服务

```bash
# 启动后端 (终端1)
cd web_backend
python run.py

# 启动前端 (终端2)
cd web_frontend
npm run dev

# 访问 http://localhost:8000
```

### 3. 控制界面

- **总览**: 系统状态监控，实时显示所有子系统状态
- **云台控制**: Yaw/Pitch/Roll 角度设置，顶部快捷操作栏
- **升降控制**: 位置/速度控制，归零，顶部快捷操作栏
- **底盘控制**: 速度/转向控制，里程计显示
- **序列执行**: 加载并执行 JSON 时序文件，支持序列编辑器
- **日志查看**: 彩色日志显示，支持模块筛选、倒序显示、Flush 刷新

## 系统架构

```
SimpleCar/
├── chassis/           # 底盘控制 (CAN2, 500kbps)
├── damiao/           # 云台控制 (CAN3, 250kbps)
├── lift/             # 升降控制 (CAN1, 250kbps)
├── log/              # 日志系统 (彩色输出，统一记录)
├── orchestrator/     # 序列执行器 (轨迹跟踪)
├── web_backend/      # FastAPI 后端
├── web_frontend/     # Vue.js 前端
└── tests/            # 测试文件
```

## 更新日志

### 2026-03-18
- **日志系统增强**: 后端日志统一记录，支持 HTTP/WebSocket 日志汇总到 backend 模块
- **前端日志优化**: 彩色日志显示（模块名紫色、数字青色、状态词彩色），倒序显示（最新在上）
- **页面布局优化**: 云台/升降控制页面顶部添加快捷操作栏，无需滚动即可操作
- **代码清理**: 移除废弃代码约 300 行，优化模块结构

### 2026-03-17
- **Web 界面**: 新增序列编辑器，支持可视化编辑序列文件
- **Bug 修复**: 修复量纲错误、使能失能控制问题

### 2026-03-16
- **日志系统**: 新增彩色日志输出，支持 ANSI 颜色
- **仿真模式**: Windows 下自动启用仿真模式

## API 参考

详见 [docs/API_REFERENCE.md](./docs/API_REFERENCE.md)

### HTTP API

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | `/api/state` | 获取系统状态 |
| POST | `/api/emergency_stop` | 紧急停止 |
| GET | `/api/logs` | 获取日志文件列表 |
| GET | `/api/logs/{path}` | 读取指定日志文件 |
| GET | `/api/sequences` | 获取可用序列文件列表 |

### WebSocket

```javascript
// 连接
const ws = new WebSocket('ws://localhost:8000/ws');

// 发送命令
ws.send(JSON.stringify({
  type: 'gimbal.set_multi',
  data: { positions: { yaw: 10, pitch: -5, roll: 0 }, velocity: 5 }
}));

// 接收状态 (20Hz)
ws.onmessage = (event) => {
  const state = JSON.parse(event.data);
  console.log(state.data.gimbal);
};
```

## CAN 总线配置

| 接口 | 子系统 | 波特率 |
|------|--------|--------|
| can1 | 升降系统 | 250,000 |
| can2 | 底盘控制 | 500,000 |
| can3 | 云台电机 | 250,000 |

## 文档

- [API 参考](./docs/API_REFERENCE.md) - 完整 API 文档
- [代码质量报告](./docs/CODE_QUALITY_REPORT.md) - 代码评估与改进建议
- [CLAUDE.md](./CLAUDE.md) - Claude Code 开发指南
- [AGENTS.md](./AGENTS.md) - AI Agent 知识库- [API 参考](./docs/API_REFERENCE.md) - 完整 API 文档
- [CLAUDE.md](./CLAUDE.md) - Claude Code 开发指南
- [AGENTS.md](./AGENTS.md) - AI Agent 知识库

## 技术栈

| 组件 | 技术 |
|------|------|
| 后端 | Python 3.10+, FastAPI, python-can |
| 前端 | Vue.js 3, Pinia, Vite |
| 硬件 | CAN Bus, DM10010L 伺服电机 |
| 平台 | NVIDIA Jetson, Ubuntu 18.04+ / Windows (仿真) |

## 许可证

MIT License
