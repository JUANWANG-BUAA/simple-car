/**
 * Shared numeric / string utilities used across multiple views.
 */

export function formatNumber(value: number, digits = 0): string {
  return (Number.isFinite(value) ? value : 0).toFixed(digits)
}

export function clampPercent(value: number): number {
  return Math.max(0, Math.min(100, Number.isFinite(value) ? value : 0))
}

export function clampAngle(value: number, min = -30, max = 30): number {
  return Math.max(min, Math.min(max, Number.isFinite(value) ? value : 0))
}

export function clampHeight(value: number, min = -500, max = 1000): number {
  return Math.max(min, Math.min(max, Number.isFinite(value) ? value : 0))
}

export function escapeHtml(text: string): string {
  return text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
}

export function formatDate(timestamp: string): string {
  const d = new Date(timestamp)
  return d.toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
  })
}

export function formatSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}
