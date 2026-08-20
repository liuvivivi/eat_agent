import type { Conversation, Message, Persona } from './types'

const BASE = '/api'

let accessToken = localStorage.getItem('eat_agent_token') || ''

export function setAccessToken(token: string) {
  accessToken = token
  localStorage.setItem('eat_agent_token', token)
}

function headers(): Record<string, string> {
  const h: Record<string, string> = { 'Content-Type': 'application/json' }
  if (accessToken) h['Authorization'] = `Bearer ${accessToken}`
  return h
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(BASE + path, {
    ...init,
    headers: { ...headers(), ...(init?.headers || {}) },
  })
  if (!res.ok) throw new Error(await safeError(res))
  if (res.status === 204) return undefined as T
  return res.json()
}

async function safeError(res: Response): Promise<string> {
  try {
    const data = await res.json()
    return data.detail || res.statusText
  } catch {
    return res.statusText
  }
}

export const api = {
  listPersonas: () => request<Persona[]>('/personas'),
  listConversations: () => request<Conversation[]>('/conversations'),
  getOrCreateConversation: (personaId: string) =>
    request<Conversation>('/conversations', {
      method: 'POST',
      body: JSON.stringify({ persona_id: personaId }),
    }),
  listMessages: (conversationId: number) =>
    request<Message[]>(`/conversations/${conversationId}/messages`),
  deleteConversation: (conversationId: number) =>
    request<void>(`/conversations/${conversationId}`, { method: 'DELETE' }),
}

export interface StreamHandlers {
  onDelta: (text: string) => void
  onDone: (fullText: string) => void
  onError: (err: string) => void
}

/**
 * 发送消息并读取 SSE 流。后端格式：
 *   data: {"delta": "..."}
 *   data: {"done": true}
 *   data: {"error": "..."}
 */
export async function sendMessageStream(
  conversationId: number,
  content: string,
  handlers: StreamHandlers,
): Promise<void> {
  let res: Response
  try {
    res = await fetch(`${BASE}/conversations/${conversationId}/messages`, {
      method: 'POST',
      headers: { ...headers(), Accept: 'text/event-stream' },
      body: JSON.stringify({ content }),
    })
  } catch (e) {
    handlers.onError('网络错误')
    return
  }

  if (!res.ok || !res.body) {
    handlers.onError(await safeError(res))
    return
  }

  const reader = res.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''
  let full = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    buffer += decoder.decode(value, { stream: true })

    const events = buffer.split('\n\n')
    buffer = events.pop() || ''

    for (const event of events) {
      const line = event.trim()
      if (!line.startsWith('data:')) continue
      const data = line.slice(5).trim()
      if (!data) continue
      try {
        const obj = JSON.parse(data)
        if (obj.delta) {
          full += obj.delta
          handlers.onDelta(obj.delta)
        } else if (obj.done) {
          handlers.onDone(full)
        } else if (obj.error) {
          handlers.onError(obj.error)
        }
      } catch {
        /* 忽略无法解析的行 */
      }
    }
  }

  if (full) handlers.onDone(full)
}
