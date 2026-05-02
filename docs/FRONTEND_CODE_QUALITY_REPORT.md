# Frontend Code Quality Report

Generated: 2026-05-02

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
| 前端源码文件数 | 34 |
| Vue 单文件组件数 | 15 |
| TypeScript 模块数 | 13 |
| SCSS 样式文件数 | 5 |
| 源码总行数 | 11751 |
| 非空源码行数 | 10277 |
| Vue 组件平均行数 | 622 |
| TypeScript strict 模式 | 启用 |

## Largest Source Files

| 文件 | 行数 |
|---|---:|
| web_frontend/src/views/SensorView.vue | 2453 |
| web_frontend/src/views/SequenceManageView.vue | 1225 |
| web_frontend/src/views/LogsView.vue | 922 |
| web_frontend/src/views/LiftView.vue | 784 |
| web_frontend/src/App.vue | 721 |

## Largest Build Assets

| 构建产物 | 大小 |
|---|---:|
| vendor-three-09d15860.js | 490.37 KB |
| vendor-vue-707356ea.js | 110.51 KB |
| view-sensors-1f3880de.js | 27.20 KB |
| view-sensors-3e0fbe8b.js | 27.20 KB |
| view-logs-f75eaef7.css | 26.45 KB |

## Thesis-Ready Summary

前端代码采用 Vue 3、TypeScript 和 SCSS 构建，并通过 TypeScript 静态类型检查、ESLint 代码规范检查、Stylelint 样式规范检查、Prettier 格式一致性检查和 Vite 生产构建验证。检查结果显示，前端代码在类型安全、代码规范、样式规范和构建可靠性方面满足工程质量要求，可作为系统前端实现质量的量化依据。

## Notes

- Static checks cannot prove the absence of all defects; they provide repeatable evidence for code consistency and maintainability.
- Dependency security should be assessed separately with npm audit or an equivalent software composition analysis process.
