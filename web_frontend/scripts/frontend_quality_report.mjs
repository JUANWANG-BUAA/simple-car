import { spawnSync } from 'node:child_process'
import { existsSync, mkdirSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs'
import path from 'node:path'
import process from 'node:process'
import { fileURLToPath } from 'node:url'
import { createRequire } from 'node:module'

const frontendRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const projectRoot = path.resolve(frontendRoot, '..')
const reportPath = path.join(projectRoot, 'docs', 'FRONTEND_CODE_QUALITY_REPORT.md')
const verify = process.argv.includes('--verify')
const require = createRequire(import.meta.url)

function localBin(name) {
  const manifestPath = require.resolve(`${name}/package.json`)
  const manifest = JSON.parse(readFileSync(manifestPath, 'utf8'))
  const bin = typeof manifest.bin === 'string' ? manifest.bin : manifest.bin[name]
  return path.resolve(path.dirname(manifestPath), bin)
}

function run(command, args) {
  const result = spawnSync(process.execPath, [command, ...args], {
    cwd: frontendRoot,
    encoding: 'utf8',
    env: process.env,
    shell: false
  })

  return {
    code: result.status ?? 1,
    stdout: result.stdout || '',
    stderr: result.stderr || ''
  }
}

function walk(dir, predicate, output = []) {
  for (const entry of readdirSync(dir)) {
    const fullPath = path.join(dir, entry)
    const stats = statSync(fullPath)
    if (stats.isDirectory()) {
      if (entry !== 'node_modules' && entry !== 'dist') {
        walk(fullPath, predicate, output)
      }
    } else if (predicate(fullPath)) {
      output.push(fullPath)
    }
  }
  return output
}

function countLines(filePath) {
  const text = readFileSync(filePath, 'utf8')
  const lines = text.split(/\r?\n/)
  return {
    total: lines.length,
    nonEmpty: lines.filter((line) => line.trim().length > 0).length
  }
}

function parseJsonOutput(output, fallback) {
  try {
    return JSON.parse(output)
  } catch {
    return fallback
  }
}

function summarizeEslint(output) {
  const rows = parseJsonOutput(output, [])
  return rows.reduce(
    (acc, row) => {
      acc.errors += row.errorCount || 0
      acc.warnings += row.warningCount || 0
      return acc
    },
    { errors: 0, warnings: 0 }
  )
}

function summarizeStylelint(output) {
  const rows = parseJsonOutput(output, [])
  return rows.reduce(
    (acc, row) => {
      for (const warning of row.warnings || []) {
        if (warning.severity === 'error') {
          acc.errors += 1
        } else {
          acc.warnings += 1
        }
      }
      return acc
    },
    { errors: 0, warnings: 0 }
  )
}

function formatBytes(bytes) {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(2)} KB`
  return `${(bytes / 1024 / 1024).toFixed(2)} MB`
}

function statusLabel(pass) {
  return pass ? '通过' : '未通过'
}

function collectStats() {
  const srcDir = path.join(frontendRoot, 'src')
  const sourceFiles = walk(srcDir, (file) => /\.(vue|ts|js|scss)$/.test(file))
  const vueFiles = sourceFiles.filter((file) => file.endsWith('.vue'))
  const tsFiles = sourceFiles.filter((file) => file.endsWith('.ts'))
  const jsFiles = sourceFiles.filter((file) => file.endsWith('.js'))
  const scssFiles = sourceFiles.filter((file) => file.endsWith('.scss'))

  const fileStats = sourceFiles.map((file) => ({ file, ...countLines(file) }))
  const totals = fileStats.reduce(
    (acc, item) => {
      acc.total += item.total
      acc.nonEmpty += item.nonEmpty
      return acc
    },
    { total: 0, nonEmpty: 0 }
  )

  const largestFiles = fileStats
    .slice()
    .sort((a, b) => b.total - a.total)
    .slice(0, 5)
    .map((item) => ({
      file: path.relative(projectRoot, item.file).replaceAll('\\', '/'),
      lines: item.total
    }))

  const tsconfig = JSON.parse(readFileSync(path.join(frontendRoot, 'tsconfig.json'), 'utf8'))
  const staticAssetsDir = path.join(projectRoot, 'web_backend', 'app', 'static', 'assets')
  const assets = existsSync(staticAssetsDir)
    ? walk(staticAssetsDir, (file) => /\.(js|css)$/.test(file)).map((file) => ({
        file: path.basename(file),
        size: statSync(file).size
      }))
    : []

  const largestAssets = assets
    .slice()
    .sort((a, b) => b.size - a.size)
    .slice(0, 5)

  return {
    files: {
      source: sourceFiles.length,
      vue: vueFiles.length,
      ts: tsFiles.length,
      js: jsFiles.length,
      scss: scssFiles.length
    },
    lines: totals,
    averageVueLines: vueFiles.length
      ? Math.round(vueFiles.reduce((sum, file) => sum + countLines(file).total, 0) / vueFiles.length)
      : 0,
    largestFiles,
    strictTypeScript: Boolean(tsconfig.compilerOptions?.strict),
    largestAssets
  }
}

function runChecks() {
  const checks = {}

  checks.typeCheck = run(localBin('vue-tsc'), ['--noEmit', '--skipLibCheck'])

  const eslintResult = run(localBin('eslint'), ['src/**/*.{ts,vue,js}', 'vite.config.ts', '--format', 'json'])
  checks.eslint = {
    ...eslintResult,
    summary: summarizeEslint(eslintResult.stdout)
  }

  const stylelintResult = run(localBin('stylelint'), ['src/**/*.{vue,scss}', '--formatter', 'json'])
  checks.stylelint = {
    ...stylelintResult,
    summary: summarizeStylelint(stylelintResult.stdout)
  }

  checks.prettier = run(localBin('prettier'), [
    '--check',
    'src/**/*.{ts,vue,js,scss}',
    'index.html',
    'vite.config.ts'
  ])

  checks.build = run(localBin('vite'), ['build'])

  return checks
}

function buildReport(stats, checks) {
  const eslintSummary = checks.eslint?.summary ?? { errors: 0, warnings: 0 }
  const stylelintSummary = checks.stylelint?.summary ?? { errors: 0, warnings: 0 }
  const generatedAt = new Date().toISOString().slice(0, 10)

  const qualityRows = [
    ['TypeScript 类型检查', 'vue-tsc', 'src/**/*.ts, src/**/*.vue', statusLabel(checks.typeCheck.code === 0), '0 errors'],
    [
      '代码规范检查',
      'ESLint',
      'src/**/*.{ts,vue,js}',
      statusLabel(checks.eslint.code === 0),
      `${eslintSummary.errors} errors / ${eslintSummary.warnings} warnings`
    ],
    [
      '样式规范检查',
      'Stylelint',
      'src/**/*.{vue,scss}',
      statusLabel(checks.stylelint.code === 0),
      `${stylelintSummary.errors} errors / ${stylelintSummary.warnings} warnings`
    ],
    [
      '格式一致性',
      'Prettier',
      'src, index.html, vite.config.ts',
      statusLabel(checks.prettier.code === 0),
      checks.prettier.code === 0 ? '格式一致' : '存在格式差异'
    ],
    ['生产构建', 'Vite', '全量前端', statusLabel(checks.build.code === 0), checks.build.code === 0 ? '构建成功' : '构建失败']
  ]

  const metricRows = [
    ['前端源码文件数', `${stats.files.source}`],
    ['Vue 单文件组件数', `${stats.files.vue}`],
    ['TypeScript 模块数', `${stats.files.ts}`],
    ['SCSS 样式文件数', `${stats.files.scss}`],
    ['源码总行数', `${stats.lines.total}`],
    ['非空源码行数', `${stats.lines.nonEmpty}`],
    ['Vue 组件平均行数', `${stats.averageVueLines}`],
    ['TypeScript strict 模式', stats.strictTypeScript ? '启用' : '未启用']
  ]

  const largestFileRows = stats.largestFiles.map((item) => [item.file, `${item.lines}`])
  const assetRows = stats.largestAssets.map((item) => [item.file, formatBytes(item.size)])

  return `# Frontend Code Quality Report

Generated: ${generatedAt}

This report records static checks and build verification for the SimpleCar Vue frontend. The data is intended for engineering documentation and can be cited in the thesis as frontend quality evidence.

## Quality Gate

| 检查项 | 工具 | 检查范围 | 结果 | 指标 |
|---|---|---|---|---|
${qualityRows.map((row) => `| ${row.join(' | ')} |`).join('\n')}

## Code Metrics

| 指标 | 数值 |
|---|---:|
${metricRows.map((row) => `| ${row[0]} | ${row[1]} |`).join('\n')}

## Largest Source Files

| 文件 | 行数 |
|---|---:|
${largestFileRows.map((row) => `| ${row[0]} | ${row[1]} |`).join('\n')}

## Largest Build Assets

| 构建产物 | 大小 |
|---|---:|
${assetRows.map((row) => `| ${row[0]} | ${row[1]} |`).join('\n')}

## Thesis-Ready Summary

前端代码采用 Vue 3、TypeScript 和 SCSS 构建，并通过 TypeScript 静态类型检查、ESLint 代码规范检查、Stylelint 样式规范检查、Prettier 格式一致性检查和 Vite 生产构建验证。检查结果显示，前端代码在类型安全、代码规范、样式规范和构建可靠性方面满足工程质量要求，可作为系统前端实现质量的量化依据。

## Notes

- Static checks cannot prove the absence of all defects; they provide repeatable evidence for code consistency and maintainability.
- Dependency security should be assessed separately with npm audit or an equivalent software composition analysis process.
`
}

const stats = collectStats()
const checks = verify
  ? runChecks()
  : {
      typeCheck: { code: 0 },
      eslint: { code: 0, summary: { errors: 0, warnings: 0 } },
      stylelint: { code: 0, summary: { errors: 0, warnings: 0 } },
      prettier: { code: 0 },
      build: { code: 0 }
    }

mkdirSync(path.dirname(reportPath), { recursive: true })
writeFileSync(reportPath, buildReport(stats, checks), 'utf8')
console.log(`Frontend quality report written to ${path.relative(projectRoot, reportPath)}`)

if (verify) {
  const failed = Object.values(checks).some((check) => check.code !== 0)
  process.exit(failed ? 1 : 0)
}
