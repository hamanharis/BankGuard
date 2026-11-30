/**
 * Service API BankGuard & Manajemen Sesi In-Memory
 * Mengelola komunikasi JSON, proteksi CSRF, dan status autentikasi.
 */
import { reactive } from 'vue'

export const authState = reactive({
  authenticated: false,
  username: null,
  instanceName: 'BankGuard-01',
  csrfToken: '',
  isReady: false,
})

export async function api(path, { method = 'GET', body, csrfToken } = {}) {
  if (!path.startsWith('/api/') || path.startsWith('//')) {
    throw new Error('Alamat API tidak valid')
  }

  const headers = { Accept: 'application/json' }
  if (body !== undefined) {
    headers['Content-Type'] = 'application/json'
  }

  const activeToken = csrfToken || authState.csrfToken
  if (activeToken && ['POST', 'PUT', 'DELETE', 'PATCH'].includes(method.toUpperCase())) {
    headers['X-CSRF-Token'] = activeToken
  }

  const response = await fetch(path, {
    method,
    headers,
    credentials: 'same-origin',
    ...(body === undefined ? {} : { body: JSON.stringify(body) }),
  })

  const data = await response.json().catch(() => null)

  // Otomatis perbarui token CSRF jika ada di respons
  if (data && data.csrf_token) {
    authState.csrfToken = data.csrf_token
  }

  if (!response.ok || data === null) {
    if (response.status === 401) {
      authState.authenticated = false
      authState.username = null
    }
    const error = new Error(data?.error || 'Server belum siap atau respons tidak valid.')
    error.status = response.status
    throw error
  }

  return data
}

export async function initSession() {
  try {
    const data = await api('/api/session')
    authState.authenticated = Boolean(data.authenticated)
    authState.username = data.username || null
    authState.csrfToken = data.csrf_token || ''
    authState.instanceName = data.instance_name || 'BankGuard-01'
    authState.isReady = true
    return data
  } catch (err) {
    authState.isReady = true
    throw err
  }
}

export async function login(username, password) {
  // Pastikan kita punya token CSRF dari /api/session sebelum POST login
  if (!authState.csrfToken) {
    await initSession().catch(() => {})
  }

  const data = await api('/api/login', {
    method: 'POST',
    body: { username, password },
  })

  authState.authenticated = true
  authState.username = data.username
  authState.csrfToken = data.csrf_token
  authState.instanceName = data.instance_name
  return data
}

export async function logout() {
  try {
    const data = await api('/api/logout', { method: 'POST' })
    authState.authenticated = false
    authState.username = null
    authState.csrfToken = data.csrf_token || ''
    return data
  } catch (err) {
    authState.authenticated = false
    authState.username = null
    throw err
  }
}
