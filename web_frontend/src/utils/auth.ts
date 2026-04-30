const TOKEN_KEY = 'simplecar_auth_token'

export interface AuthStatus {
  required: boolean
}

export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY)
}

export function setToken(token: string) {
  localStorage.setItem(TOKEN_KEY, token)
}

export function clearToken() {
  localStorage.removeItem(TOKEN_KEY)
}

export function promptForToken(message = '请输入访问 token'): string | null {
  const value = window.prompt(message, getToken() || '')
  const token = value?.trim()
  if (!token) {
    return null
  }
  setToken(token)
  return token
}

export async function fetchAuthStatus(): Promise<AuthStatus> {
  try {
    const response = await fetch('/api/auth/status', { cache: 'no-store' })
    if (!response.ok) {
      return { required: false }
    }
    const data = await response.json()
    return { required: Boolean(data.required) }
  } catch (e) {
    return { required: false }
  }
}
