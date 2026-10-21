# SimpleCar 工程交付与 CI/CD

本文件说明仓库实际提供的工具、检查和启用方式。流水线文件已纳入版本管理；远端是否执行成功，要看对应平台运行记录。Gitee push 不会自动执行 GitHub Actions。

## 1. 支持边界与本地统一命令

- 后端最低 Python 3.10，开发建议 3.12/3.13；真实设备端是 Linux/Jetson，桌面使用仿真。
- 前端开发工具链使用 Node 22.12+ 或 24 LTS；`.nvmrc` 指定 22，`package.json` 约束版本。
- Python 依赖在 `requirements*.txt`，前端解析结果由 `package-lock.json` 固定，用 `npm ci` 安装。
- `.venv`、本地 `.env`、日志、录制、测试报告和打包产物均不提交。

先执行 `python tools/bootstrap.py --setup-only --dev`，Windows 可用 `start.bat --setup-only --dev`。然后使用虚拟环境中的解释器：

```bash
.venv/bin/python tools/check.py all
# Windows:
# .\.venv\Scripts\python.exe tools\check.py all
```

可以按 `python`、`frontend`、`smoke` 单独运行。统一脚本失败即返回非零状态，本地、GitHub、Jenkins 调用同一入口。

| 范围 | 门禁 | 产物/限制 |
|---|---|---|
| Python | Ruff E9/F → Pyright basic → 全量 pytest + 95% coverage | `reports/pytest.xml`、`reports/coverage.xml`；覆盖软件主线，非实车证明 |
| 前端 | vue-tsc → ESLint → Stylelint → Vite → quality | quality 还检查 Prettier；`docs/FRONTEND_CODE_QUALITY_REPORT.md` 可再生成 |
| 冒烟 | 真实子进程与网络通信 | 首页、HTTP 鉴权、状态、控制/日志 WS、心跳归属、传感器 simulation |
| 依赖 | pip-audit 与 npm 审计 | 当前 Python 无已知命中，npm 运行依赖单独检查，开发依赖允许有限例外 |

Pyright 显式使用当前解释器，排除 `.venv`、临时目录与生成文件，避免把第三方库当项目源码扫描。覆盖率脚本先删旧 `.coverage`，不要同时在同一工作区跑两个覆盖率会话。

## 2. GitHub Actions

| 文件 | 触发 | 检查内容 |
|---|---|---|
| `.github/workflows/ci.yml` | main push / PR / 手工 | Python 3.10、3.13 × Ubuntu、Windows；统一 Python 门禁；上传 JUnit/coverage |
| `.github/workflows/frontend.yml` | main push / PR / 手工 | Ubuntu Node 22、Windows Node 24；类型、规范、构建、格式、审计；上传前端质量报告 |
| `.github/workflows/delivery.yml` | main push / PR / v* tag / 手工 | Ubuntu/Windows 用实际 bootstrap 准备环境，完整门禁与服务冒烟通过后；Linux 审计、打包并保存交付 zip |

配置只读 `contents` 权限，设置 job 超时、同分支取消旧执行和 14 天产物保留。提交 tag 不会直接部署真实车辆。

本仓库主远端为 Gitee。如果需要 Actions，先在自己的 GitHub 创建镜像、推送代码、启用 Actions，再依据实际运行记录设置分支保护。不要在 README 填不存在的绿色徽章，也不要把 workflow 文件存在当作已在 Windows 验收。

## 3. Gitee + Jenkins：可执行的接入路径

仓库提供标准 `Jenkinsfile`，通过 SCM 轮询读取 Gitee 变化。无需虚构 Gitee Go 专有 YAML，也无需将 token 写入代码。

一次性准备：

1. Jenkins 安装 Pipeline、Git、JUnit、Timestamper 支持；准备名为 `simplecar-ci` 的独立 Linux 构建节点。
2. 节点安装 Git、Python 3.10+、venv/pip、Node 22.12+ 或 24 LTS，允许读取 PyPI/npm。节点不连接真实 CAN/ROS，不复用实车环境。
3. 新建 “Pipeline from SCM”，Git URL 为 `https://gitee.com/juanwangshere/simple-car.git`，分支 `*/main`，脚本路径 `Jenkinsfile`。私有仓库只读凭据保存在 Jenkins credentials。
4. 首次手工 Build Now。之后 `pollSCM('H/5 * * * *')` 约每 5 分钟检查变化；也可自行用 Gitee webhook 集成，但不要求 webhook 才能工作。
5. 查看 Python、前端、依赖、冒烟、打包各 stage；下载归档包与 XML 报告。失败会阻断后续阶段。

流水线默认仿真，清空构建节点 token，禁止并发复用同一任务工作区，保存最近 15 次构建和 5 次产物，30 分钟总超时。JUnit 即使失败也尽量发布。

当前环境没有用户 Jenkins 管理地址/节点权限，不能代替管理员完成上述一次性接入。`git push` 完成只表示代码到达 Gitee；只有 Jenkins 构建记录才能证明服务器侧 CI 已启用。Windows 运行验证由 GitHub Windows runner 提供配置，Jenkinsfile 默认只使用 Linux 节点。

Jenkins 设计依据：[官方 Jenkinsfile 指南](https://www.jenkins.io/doc/book/pipeline/jenkinsfile/)。GitHub 矩阵与产物依据：[矩阵任务](https://docs.github.com/en/actions/using-jobs/using-a-matrix-for-your-jobs)、[工作流产物](https://docs.github.com/en/actions/using-workflows/storing-workflow-data-as-artifacts)。

## 4. 依赖更新与安全例外

`requirements.txt` 升级 FastAPI/Uvicorn/WebSockets，直接约束已修补的 Starlette；移除项目未使用的 `python-multipart`。开发依赖明确声明 API 测试使用的 `httpx` 与当前 Starlette TestClient 使用的 `httpx2`。更换版本必须在隔离环境验证，不能依赖全局包凑齐。

前端升级到 Vite 7、plugin-vue 6、TypeScript 5.9、typescript-eslint 8、ESLint 9、Vue lint 插件 10、Stylelint 17，重新生成 npm lock；构建前清理静态目录，避免旧 hash 文件持续堆积。工具升级和页面改写分开，保留当前界面设计。前端质量报告直接以 Node 运行各工具的 JS 入口，不经 Windows `.cmd` shell 拼接，避免空格路径或 glob 引号差异；不清除用户代理。

审计命令：

```bash
python -m pip_audit
python tools/audit_frontend.py
```

npm 官方审计接口与用户自定义镜像可能不同，因此审计脚本明确使用官方 registry；审计网络失败也会失败，不当作零漏洞。

截至 2026-10-21，`braces<=3.0.3` 命中 [GHSA-vfj7-8cjw-p6xm](https://github.com/advisories/GHSA-vfj7-8cjw-p6xm)，公告无修补版本。其影响经 fast-glob/globby 传递到 Stylelint 开发工具；npm 会列出多个受影响包，但根公告相同。

当前处置：

- 应用依赖先单独 `npm audit --omit=dev --audit-level=high`，不使用例外。
- 全依赖只允许 `.security/npm-exceptions.json` 中精确的公告 URL，理由和截止日期都在仓库中。
- 截止 2026-11-21，过期后门禁重新失败，必须复审或升级；新增高危/严重公告始终失败。
- CLI 使用仓库内固定 glob，不把外部不可信模式作为 Stylelint 输入。这限制触发面，不等于漏洞不存在。

Dependabot 每周检查 pip、npm 与 GitHub Actions，仅在 GitHub 平台启用后生效。Gitee/Jenkins 维护者应每周运行审计、检查上游版本并提出更新提交。

## 5. 持续交付包与回滚

在通过检查的、**已提交**版本执行：

```bash
python tools/build_release.py
```

产物为 `artifacts/simplecar-simulation-<commit>.zip` 和 `.zip.sha256`。打包器从 `git archive HEAD` 读取受版本控制源码，额外加入构建好的 `web_backend/app/static`、提交号与资源 SHA256 清单，避免顺手收进 `.env`、虚拟环境或本地录制。前端有已跟踪未提交改动或未跟踪输入时拒绝打包；打包前执行统一门禁以重建当前版本，避免旧静态产物。

使用流程：解压到新目录 → 安装 Python → 创建 venv 并安装 `requirements.txt` → `python tools/bootstrap.py --skip-install`。包内含前端，不含 Python 解释器、平台 wheel 或 Node；仅运行现有前端不需安装 Node。要重建才需要 Node。

这是可分发软件包的持续交付（CD）。实车环境配置、物理安全检查和服务切换由现场流程负责；当前没有将提交自动发布到车辆的部署任务。

升级前记录在用提交/产物哈希并保留上一份目录。回滚时停止当前服务，切换到上一份已验证目录和匹配依赖环境，再跑相应验证；不要在运行中的实车目录执行 `git reset --hard` 或直接覆盖驱动文件。

## 6. 提交与评审习惯

建议分为修复、文档、交付工程三类提交，每个提交可说明问题与验证。敏感信息和大体积本地素材不加入 commit。PR 描述写最终行为、失败情况、检查命令与当前限制，不只列修改文件。

合并门槛：受影响路径回归 + 全量门禁；对运动/停止改动还应补断连、超时、发送失败与序列竞争场景。95% 是下限，不能为了过门禁直接排除未测主线或降低阈值。

## 7. 持续优化队列

维护路线见 [PROJECT_OPTIMIZATION_TODOLIST.md](PROJECT_OPTIMIZATION_TODOLIST.md) 顶部。推荐后续按迭代验证：

1. Windows runner 首次执行、Jenkins 真正接入，保留平台运行证据。
2. request ID、pending 与每条命令结果匹配；手动/序列明确执行权互斥。
3. 在真实 Jetson 与设备上记录启动恢复、CAN 失败、停止延迟和轨迹误差，先测再优化。
4. 完善依赖锁定、可重建环境和发行版本，处理限时审计例外。

goal 表达的是这次协作的交付目标，不会自动创建无人值守定时任务或后台优化服务。后续每轮应有范围、证据和退出条件。
