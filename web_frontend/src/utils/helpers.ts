/**
 * Shared numeric / string utilities used across multiple views.
 */

export function formatNumber(value: number, digits = 0): string {
  return (Number.isFinite(value) ? value : 0).toFixed(digits)
}

export function clampPercent(value: number): number {
  return Math.max(0, Math.min(100, Number.isFinite(value) ? value : 0))
}

/**
 * Parse a v-model number input that may be an empty string.
 * number 输入清空后 v-model 为 ''，Number('')===0 会误按 0 执行
 */
export function parseNumericInput(value: number | string): number | null {
  if (String(value).trim() === '') return null
  const num = Number(value)
  return Number.isFinite(num) ? num : null
}

export function clampAngle(value: number, min = -30, max = 30): number {
  return Math.max(min, Math.min(max, Number.isFinite(value) ? value : 0))
}

export function clampHeight(value: number, min = -500, max = 1000): number {
  return Math.max(min, Math.min(max, Number.isFinite(value) ? value : 0))
}
