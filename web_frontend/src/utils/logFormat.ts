/**
 * Log text parsing and coloring shared by LogsView and LogStreamView.
 * LogsView colors keyword/status tokens in plain log lines; LogStreamView
 * maps ANSI SGR codes to CSS classes — both build on the single escapeHtml.
 */

export interface LogLine {
  number: number
  text: string
  timestamp: string
  level: string
  original: string
  displayNumber?: number
}

export function escapeHtml(text: string): string {
  return text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
}

export function parseLogLine(text: string, number: number): LogLine {
  const line: LogLine = { number, text, timestamp: '', level: '', original: text }
  const timeMatch = text.match(/^(\d{2}:\d{2}:\d{2})/)
  if (timeMatch) line.timestamp = timeMatch[1]
  const levelMatch = text.match(/\b(ERROR|WARN|INFO|DEBUG)\b/)
  if (levelMatch) line.level = levelMatch[1]
  line.text = text
    .replace(/^\d{2}:\d{2}:\d{2}\s*/, '')
    .replace(/\[\d{8}_\d+\.\w+\]\s*/, '')
    .replace(/\b(ERROR|WARN|INFO|DEBUG)\b\s*/, '')
    .trim()
  return line
}

const STATUS_WORD_CLASSES: Record<string, string> = {
  ARRIVED: 'log-status-arrived',
  MOVING: 'log-status-moving',
  IDLE: 'log-status-idle',
  UP: 'log-status-up',
  DOWN: 'log-status-down',
  STOP: 'log-status-stop',
  FWD: 'log-status-fwd',
  REV: 'log-status-rev',
  ON: 'log-status-on',
  OFF: 'log-status-off'
}

export function formatColoredText(text: string): string {
  if (!text) return ''
  let html = escapeHtml(text)
  html = html.replace(/\[([A-Z_]+)\]/g, '<span class="log-module">[$1]</span>')
  html = html.replace(/(-?\d+\.?\d*)/g, '<span class="log-number">$1</span>')
  for (const [word, cls] of Object.entries(STATUS_WORD_CLASSES)) {
    html = html.replace(new RegExp(`\\b${word}\\b`, 'g'), `<span class="${cls}">${word}</span>`)
  }
  return html
}

/** 日志目录名为 YYYYMMDD，显示为 YYYY-MM-DD */
export function formatLogDate(dateStr: string): string {
  if (!dateStr || dateStr === 'unknown') return '未知日期'
  const str = dateStr.replace(/-/g, '')
  if (str.length === 8) return `${str.slice(0, 4)}-${str.slice(4, 6)}-${str.slice(6, 8)}`
  return dateStr
}

export function formatSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}
