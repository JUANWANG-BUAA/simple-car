# 贡献指南（Contributing Guide）

欢迎参与 SimpleCar 开发。本仓库是一个毕业设计项目（数据采集车控制系统），采用「AI 代理协作 + 人工评审」的工作方式，以下约定保证多代理并行改动不冲突、质量可验证。

## 1. 环境搭建

### Python（后端）

```bash
python3.10 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
```

运行时依赖见 `requirements.txt`；开发/测试依赖（pytest、pytest-asyncio、pytest-cov、ruff）见 `requirements-dev.txt`。

### 前端

```bash
cd web_frontend
npm install                        # Node >= 16.20
```

## 2. 运行

```bash
# 终端 1 —— 后端（任选其一）
python main.py
# 或：cd web_backend && python run.py

# 终端 2 —— 前端 dev server（热更新，代理到 :8000）
cd web_frontend && npm run dev

# 浏览器：http://localhost:8000
```

开发机（Windows/macOS）自动进入**模拟模式**，无需真实 CAN/ROS 硬件即可全功能联调。

## 3. 测试与检查

后端测试（pytest.ini 已配置 `pythonpath=.`、`testpaths=tests`）：

```bash
python -m pytest tests -q                    # 全量测试
pytest tests/test_damiao.py                  # 单模块
```

覆盖率基线口径（模块名写法，勿写成 `base.py`）：

```bash
python -m pytest tests -q \
    --cov=chassis --cov=damiao --cov=lift --cov=sensor \
    --cov=web_backend --cov=orchestrator --cov=log \
    --cov=base --cov=can_utils \
    --cov-report=term-missing
```

静态检查：

```bash
ruff check .            # 仅 E9/F 规则（配置见 ruff.toml）
pyright                 # basic 模式；存量报错清零前不作为门禁
```

前端质量门（与 CI 完全一致）：

```bash
cd web_frontend
npm run type-check      # vue-tsc
npm run lint            # eslint
npm run stylelint       # scss/vue 样式
npm run build           # vite build
npm run quality         # 质量报告（scripts/frontend_quality_report.mjs --verify）
```

## 4. 代码风格

### Python

- 全量类型注解；每个模块顶部 `from __future__ import annotations`
- Docstring 用英文、简洁；业务逻辑行内注释用中文，解释 **why** 而非 what
- 命名：类 `PascalCase`、函数 `snake_case`、常量 `UPPER_SNAKE_CASE`、私有成员 `_leading_underscore`
- 配置放各模块 `config.py`（纯类），枚举放 `enums.py`
- 行尾 LF；缩进 4 空格（见 `.editorconfig`）

### 前端

- 全部 Vue 组件使用 `<script setup lang="ts">`
- Pinia 采用 Composition API 风格；WebSocket 只通过 `utils/websocket.ts` 单例
- 路径别名 `@/` → `src/`；样式 token 一律走设计系统（见 `web_frontend/DESIGN_SPEC.md`）
- 缩进 2 空格；提交前过 prettier / eslint

### 测试约定

- 硬件清理用 `try/finally` 或上下文管理器；可处理 `KeyboardInterrupt`
- 测试跑在模拟模式，**不依赖真实 CAN/ROS/网络**
- 外部依赖用 `unittest.mock`/`monkeypatch`；禁止在测试中硬等 `time.sleep`（用事件/轮询）
- 禁止删除/改名既有测试；优先扩展现有测试文件

## 5. 分支与提交规范

- 主分支：`main`，所有改动经 PR 合入
- Commit message 使用 conventional-style 英文：`feat:` / `fix:` / `refactor:` / `test:` / `docs:` / `chore:` 等
- 每个 PR 需通过：
  1. `python -m pytest tests -q` 全绿
  2. `ruff check .` 无违规
  3. 前端四道门（type-check / lint / stylelint / build）+ `npm run quality`
- PR 标题简述改动意图；描述区贴关键验证输出（测试通过数、覆盖率数字）

## 6. PR 流程

1. 从 `main` 拉取最新，新建分支（如 `feat/xxx`、`fix/xxx`）
2. 小步提交，保持每个 commit 可独立验证
3. 推送到自己的 fork / 分支，创建 PR（模板见 `.github/PULL_REQUEST_TEMPLATE.md`）
4. CI（Python + Frontend 两个 workflow）全部通过后，由评审人合入
5. 合入后同步更新相关文档（`AGENTS.md`、`docs/` 中被改动模块的说明）

## 7. 责任边界

仓库以多代理协作方式推进，各模块职责范围明确（如 `ros_bridge_py2/`、`ros_dummy/`、`damiao-rust/` 为独立范围）。改动静默越界的目录前，先与维护者确认，避免与其他并行工作冲突。

## 8. 报告漏洞

安全问题请勿公开讨论，按 `SECURITY.md` 中的流程私下上报。
