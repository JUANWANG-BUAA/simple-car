import { clearToken, getToken, promptForToken } from './auth'

function withAuthHeader(init: RequestInit = {}): RequestInit {
  const headers = new Headers(init.headers)
  const token = getToken()

  if (token && !headers.has('Authorization')) {
    headers.set('Authorization', `Bearer ${token}`)
  }

  return {
    ...init,
    headers
  }
}

export async function apiFetch(input: RequestInfo | URL, init: RequestInit = {}): Promise<Response> {
  let response = await fetch(input, withAuthHeader(init))

  if (response.status !== 401) {
    return response
  }

  clearToken()
  const token = promptForToken('Token 已失效，请重新输入')
  if (!token) {
    return response
  }

  response = await fetch(input, withAuthHeader(init))
  return response
}
