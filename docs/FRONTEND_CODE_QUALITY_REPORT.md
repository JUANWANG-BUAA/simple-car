# Frontend Code Quality Report

Generated: 2026-10-21

This report records static checks and build verification for the SimpleCar Vue frontend. The data is intended for engineering documentation and can be cited in the thesis as frontend quality evidence.

## Quality Gate

| 检查项 | 工具 | 检查范围 | 结果 | 指标 |
|---|---|---|---|---|
| TypeScript 类型检查 | vue-tsc | src/**/*.ts, src/**/*.vue | 通过 | 0 errors |
| 代码规范检查 | ESLint | src/**/*.{ts,vue,js} | 通过 | 0 errors / 0 warnings |
| 样式规范检查 | Stylelint | src/**/*.{vue,scss} | 通过 | 0 errors / 0 warnings |
| 格式一致性 | Prettier | src, index.html, vite.config.ts | 通过 | 格式一致 |
| 生产构建 | Vite | 全量前端 | 通过 | 构建成功 |

## Code Metrics

| 指标 | 数值 |
|---|---:|
| 前端源码文件数 | 54 |
| Vue 单文件组件数 | 25 |
| TypeScript 模块数 | 24 |
| SCSS 样式文件数 | 4 |
| 源码总行数 | 12464 |
| 非空源码行数 | 10901 |
| Vue 组件平均行数 | 393 |
| TypeScript strict 模式 | 启用 |

## Largest Source Files

| 文件 | 行数 |
|---|---:|
| web_frontend/src/views/LogsView.vue | 838 |
| web_frontend/src/components/sensor/RosGraphPanel.vue | 782 |
| web_frontend/src/views/LiftView.vue | 772 |
| web_frontend/src/components/sensor/RecordingPanel.vue | 712 |
| web_frontend/src/views/GimbalView.vue | 655 |

## Largest Build Assets

| 构建产物 | 大小 |
|---|---:|
| vendor-three-C3P38ixp.js | 523.88 KB |
| vendor-vue-BA42YOyM.js | 113.58 KB |
| view-sensors-DZbR1kK9.css | 87.89 KB |
| view-sensors-DQINtpit.js | 40.25 KB |
| view-sequence-D3C0YVFR.css | 33.95 KB |

## Thesis-Ready Summary

前端代码采用 Vue 3、TypeScript 和 SCSS 构建，并通过 TypeScript 静态类型检查、ESLint 代码规范检查、Stylelint 样式规范检查、Prettier 格式一致性检查和 Vite 生产构建验证。检查结果显示，前端代码在类型安全、代码规范、样式规范和构建可靠性方面满足工程质量要求，可作为系统前端实现质量的量化依据。

## Notes

- Static checks cannot prove the absence of all defects; they provide repeatable evidence for code consistency and maintainability.
- Dependency security should be assessed separately with npm audit or an equivalent software composition analysis process.
