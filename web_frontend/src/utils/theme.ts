/** Theme persistence and toggle — adapted from serif-editorial-console/shared/theme.js */
const STORAGE_KEY = 'simplecar-theme'

export function getCurrentTheme(): 'light' | 'dark' {
  return document.documentElement.dataset.theme === 'dark' ? 'dark' : 'light'
}

export function applyTheme(theme: 'light' | 'dark', persist = true) {
  document.documentElement.dataset.theme = theme
  document.documentElement.dataset.themeStyle = 'cool'
  document.documentElement.dataset.density = 'standard'
  document.documentElement.style.colorScheme = theme
  if (persist) {
    try {
      localStorage.setItem(STORAGE_KEY, theme)
    } catch (_) {
      /* ignore */
    }
  }
}

export function toggleTheme() {
  applyTheme(getCurrentTheme() === 'dark' ? 'light' : 'dark')
}
