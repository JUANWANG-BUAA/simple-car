# Security Policy

## Reporting a Vulnerability

SimpleCar is a graduate research project that controls hardware (vehicle chassis,
gimbal, lift) over CAN bus and exposes a web console. Security issues matter even
in research code — please report them privately so they can be fixed before
disclosure.

**Do not open a public issue for security problems.** Instead, contact the
maintainer directly (e.g. private email / 私信), including:

- 受影响版本 / 复现步骤（reproduction steps）
- 影响范围（能否远程触发、能否危及车辆安全）
- 建议修复方案（可选）

You should expect an acknowledgement within 7 days and a fix plan as soon as the
issue is understood.

## Scope

The following are treated as security-relevant:

- Auth bypass: `SIMPLECAR_AUTH_TOKEN` 校验绕过（HTTP `/api/*`、WebSocket `/ws`、`/ws/logs`）
- Path traversal：`/api/logs`、`/api/sequence` 等对文件系统的路径访问
- CORS / origin 校验绕过
- 子进程注入：sensor 管理、ROS 启动命令中未转义的输入
- 日志信息泄露：token、凭据、敏感路径被写入日志（`web_backend/app/core/auth.py` 已有脱敏逻辑）
- WebSocket 消息导致的服务不可用 / 资源耗尽

## Safe Deployment Practices

- 生产环境（Jetson / Ubuntu + ROS）必须配置 `SIMPLECAR_HARDWARE_MODE=real-strict`
  并设置 `SIMPLECAR_AUTH_TOKEN`，否则启动直接失败（fail-fast）
- 服务绑定 `0.0.0.0` 是有意为之 —— 部署时用防火墙 / 反向代理限制访问来源
- 不要向日志或前端提交 token；`log_file/` 建议 `chmod 750`
- CAN 设备访问建议用 `can` 组而非 root 常驻

## Supported Versions

项目处于持续开发中（尚无正式版本号），修复会直接合入 `main` 分支并在
`docs/PROJECT_OPTIMIZATION_TODOLIST.md` 记录。若需要补丁分支，请在报告中说明。
