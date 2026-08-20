export interface Persona {
  id: string
  name: string
  avatar: string
  description: string
}

export interface Conversation {
  id: number
  persona_id: string
  title: string
  created_at: string
  updated_at: string
  last_message: string | null
}

export interface Message {
  id: number
  conversation_id: number
  role: 'user' | 'assistant'
  content: string
  created_at: string
}
