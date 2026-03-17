const BASE_URL = '/api/v1'

function getToken() {
  return localStorage.getItem('access_token')
}

function setTokens(accessToken, refreshToken) {
  localStorage.setItem('access_token', accessToken)
  if (refreshToken) {
    localStorage.setItem('refresh_token', refreshToken)
  }
}

function clearTokens() {
  localStorage.removeItem('access_token')
  localStorage.removeItem('refresh_token')
}

async function refreshAccessToken() {
  const refreshToken = localStorage.getItem('refresh_token')
  if (!refreshToken) return null
  try {
    const res = await fetch(`${BASE_URL}/auth/token?refresh_token=${encodeURIComponent(refreshToken)}`, {
      method: 'POST',
    })
    if (!res.ok) return null
    const data = await res.json()
    const newToken = data.result?.access_token
    if (newToken) {
      localStorage.setItem('access_token', newToken)
      return newToken
    }
  } catch {
    return null
  }
  return null
}

async function fetchWithAuth(url, options = {}) {
  let token = getToken()
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...options.headers,
  }

  let res = await fetch(url, { ...options, headers })

  if (res.status === 401) {
    token = await refreshAccessToken()
    if (token) {
      headers.Authorization = `Bearer ${token}`
      res = await fetch(url, { ...options, headers })
    } else {
      clearTokens()
      window.location.hash = ''
      window.location.reload()
      return null
    }
  }

  return res
}

export async function getCurrentUser() {
  const res = await fetchWithAuth(`${BASE_URL}/users/me`)
  if (!res || !res.ok) return null
  const data = await res.json()
  return data.result
}

export async function updateUser(payload) {
  const res = await fetchWithAuth(`${BASE_URL}/users/me`, {
    method: 'PATCH',
    body: JSON.stringify(payload),
  })
  if (!res || !res.ok) return null
  return true
}

// Сжимает изображение через Canvas: ресайз до maxWidth и JPEG quality
function compressImage(file, maxWidth = 1024, quality = 0.82) {
  return new Promise((resolve) => {
    const img = new Image()
    const url = URL.createObjectURL(file)
    img.onload = () => {
      URL.revokeObjectURL(url)
      let { width, height } = img
      if (width > maxWidth) {
        height = Math.round((height * maxWidth) / width)
        width = maxWidth
      }
      const canvas = document.createElement('canvas')
      canvas.width = width
      canvas.height = height
      canvas.getContext('2d').drawImage(img, 0, 0, width, height)
      canvas.toBlob(
        (blob) => resolve(blob ?? file),
        'image/jpeg',
        quality,
      )
    }
    img.onerror = () => { URL.revokeObjectURL(url); resolve(file) }
    img.src = url
  })
}

const ALLOWED_MIME = new Set(['image/jpeg', 'image/jpg', 'image/png', 'image/webp'])

export async function uploadLogo(file) {
  if (!ALLOWED_MIME.has(file.type)) {
    throw new Error('Допустимые форматы: JPEG, PNG, WebP')
  }
  const compressed = await compressImage(file)
  const formData = new FormData()
  formData.append('file', compressed, 'photo.jpg')

  let token = getToken()
  const makeReq = (t) => fetch(`${BASE_URL}/users/me/logo`, {
    method: 'PATCH',
    headers: t ? { Authorization: `Bearer ${t}` } : {},
    body: formData,
  })

  let res = await makeReq(token)

  if (res.status === 401) {
    token = await refreshAccessToken()
    if (token) {
      res = await makeReq(token)
    } else {
      clearTokens()
      window.location.reload()
      return null
    }
  }

  if (!res || !res.ok) return false
  return true  // result is always null from backend — caller should fetch /users/me for presigned URL
}

export async function getCards(limit = 10) {
  const res = await fetchWithAuth(`${BASE_URL}/cards?limit=${limit}`)
  if (!res || !res.ok) return []
  const data = await res.json()
  return data.result ?? []
}

export async function getRandomCard() {
  const res = await fetchWithAuth(`${BASE_URL}/cards/random`)
  if (!res || !res.ok) return null
  const data = await res.json()
  return data.result ?? null
}

export async function makeSwipe(cardId, direction) {
  const res = await fetchWithAuth(`${BASE_URL}/swipes`, {
    method: 'POST',
    body: JSON.stringify({ card_id: cardId, direction }),
  })
  if (!res || !res.ok) return { matched: false }
  const data = await res.json()
  return data.result ?? { matched: false }
}

export async function getAllViewed(limit = 100, offset = 0) {
  const res = await fetchWithAuth(`${BASE_URL}/swipes?limit=${limit}&offset=${offset}`)
  if (!res || !res.ok) return { items: [], total: 0 }
  const data = await res.json()
  return data.result ?? { items: [], total: 0 }
}

export async function getOutgoingLikes(limit = 100, offset = 0) {
  const res = await fetchWithAuth(`${BASE_URL}/swipes/outgoing?limit=${limit}&offset=${offset}`)
  if (!res || !res.ok) return { items: [], total: 0 }
  const data = await res.json()
  return data.result ?? { items: [], total: 0 }
}

export async function getIncomingLikes(limit = 100, offset = 0) {
  const res = await fetchWithAuth(`${BASE_URL}/swipes/incoming?limit=${limit}&offset=${offset}`)
  if (!res || !res.ok) return { items: [], total: 0 }
  const data = await res.json()
  return data.result ?? { items: [], total: 0 }
}

export async function getMatches(limit = 100, offset = 0) {
  const res = await fetchWithAuth(`${BASE_URL}/matches?limit=${limit}&offset=${offset}`)
  if (!res || !res.ok) return { items: [], total: 0 }
  const data = await res.json()
  return data.result ?? { items: [], total: 0 }
}

export async function getUserById(userId) {
  const res = await fetchWithAuth(`${BASE_URL}/users/${userId}`)
  if (!res || !res.ok) return null
  const data = await res.json()
  return data.result
}

export async function getChats() {
  const res = await fetchWithAuth(`${BASE_URL}/chats`)
  if (!res || !res.ok) return []
  const data = await res.json()
  return data.result || []
}

export async function createChat(memberId) {
  const res = await fetchWithAuth(`${BASE_URL}/chats`, {
    method: 'POST',
    body: JSON.stringify({ member_id: memberId }),
  })
  if (!res || !res.ok) return null
  const data = await res.json()
  return data.result
}

export async function getMessages(chatId) {
  const res = await fetchWithAuth(`${BASE_URL}/chats/${chatId}/messages`)
  if (!res || !res.ok) return []
  const data = await res.json()
  return data.result || []
}

export async function sendMessage(chatId, content) {
  const res = await fetchWithAuth(`${BASE_URL}/chats/${chatId}/messages`, {
    method: 'POST',
    body: JSON.stringify({ content }),
  })
  if (!res || !res.ok) return null
  const data = await res.json()
  return data.result
}

export async function fileComplaint(filedAgainst, reason, message = null) {
  const body = { filed_against: filedAgainst, reason }
  if (message) body.message = message
  const res = await fetchWithAuth(`${BASE_URL}/complaints`, {
    method: 'POST',
    body: JSON.stringify(body),
  })
  if (!res || !res.ok) return null
  const data = await res.json()
  return data.result
}

// SSE подписка на события чата (реальное время)
// Использует fetch вместо EventSource, т.к. нужен Authorization header
export function subscribeToChat(chatId, onMessage) {
  const token = getToken()
  let active = true

  fetch(`${BASE_URL}/chats/${chatId}/events`, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  }).then(res => {
    if (!res.ok || !res.body) return
    const reader = res.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''

    function read() {
      if (!active) return
      reader.read().then(({ done, value }) => {
        if (done || !active) return
        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() ?? ''
        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try { onMessage(JSON.parse(line.slice(6))) } catch {}
          }
        }
        read()
      }).catch(() => {})
    }
    read()
  }).catch(() => {})

  return { close: () => { active = false } }
}

export async function uploadTransactionsCsv(file) {
  const formData = new FormData()
  formData.append('file', file)

  let token = getToken()
  const makeReq = (t) => fetch(`${BASE_URL}/transactions/batch/csv`, {
    method: 'POST',
    headers: t ? { Authorization: `Bearer ${t}` } : {},
    body: formData,
  })

  let res = await makeReq(token)

  if (res.status === 401) {
    token = await refreshAccessToken()
    if (token) {
      res = await makeReq(token)
    } else {
      clearTokens()
      window.location.reload()
      return { ok: false, error: 'Не авторизован' }
    }
  }

  if (!res || !res.ok) {
    try {
      const data = await res.json()
      return { ok: false, error: data.error?.title || 'Ошибка загрузки' }
    } catch {
      return { ok: false, error: 'Ошибка загрузки' }
    }
  }
  return { ok: true }
}

export async function createBatchTransactions(transactions) {
  const res = await fetchWithAuth(`${BASE_URL}/transactions/batch`, {
    method: 'POST',
    body: JSON.stringify({ transactions }),
  })
  if (!res) return { ok: false, error: 'Ошибка сети' }
  if (!res.ok) {
    try {
      const data = await res.json()
      return { ok: false, error: data.error?.title || 'Ошибка сохранения' }
    } catch {
      return { ok: false, error: 'Ошибка сохранения' }
    }
  }
  return { ok: true }
}

export async function getTransactions(limit = 25, offset = 0) {
  const res = await fetchWithAuth(`${BASE_URL}/transactions?limit=${limit}&offset=${offset}`)
  if (!res || !res.ok) return []
  const data = await res.json()
  return data.result ?? []
}

export function loginWithYandex() {
  window.location.href = '/api/v1/auth/yandex/login'
}

export function loginWithGoogle() {
  window.location.href = '/api/v1/auth/google/login'
}

export function loginWithGithub() {
  window.location.href = '/api/v1/auth/github/login'
}

export function isAuthenticated() {
  return Boolean(getToken())
}

export async function proposeDatePlan(chatId) {
  const res = await fetchWithAuth(`${BASE_URL}/chats/${chatId}/date-plan/propose`, { method: 'POST' })
  if (!res || !res.ok) return null
  const data = await res.json()
  return data.result
}

export async function getDatePlan(chatId) {
  const res = await fetchWithAuth(`${BASE_URL}/chats/${chatId}/date-plan`)
  if (!res || !res.ok) return null
  const data = await res.json()
  return data.result
}

export { setTokens, clearTokens, getToken }
