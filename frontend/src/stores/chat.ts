import { defineStore } from 'pinia'
import { api, sendMessageStream } from '../api/client'
import type { Conversation, Message, Persona } from '../api/types'

interface ChatState {
  personas: Persona[]
  conversations: Conversation[]
  messages: Message[]
  activeConversationId: number | null
  streaming: boolean
}

// 乐观插入消息的临时负数 id，服务端落库后会刷新
let idCounter = -1
const nextId = () => idCounter--

export const useChatStore = defineStore('chat', {
  state: (): ChatState => ({
    personas: [],
    conversations: [],
    messages: [],
    activeConversationId: null,
    streaming: false,
  }),

  actions: {
    async loadPersonas() {
      if (this.personas.length) return
      this.personas = await api.listPersonas()
    },

    async loadConversations() {
      this.conversations = await api.listConversations()
    },

    async openConversation(personaId: string) {
      const conv = await api.getOrCreateConversation(personaId)
      this.activeConversationId = conv.id
      this.messages = await api.listMessages(conv.id)
      await this.loadConversations()
    },

    async sendMessage(content: string) {
      if (this.activeConversationId == null || this.streaming) return
      const cid = this.activeConversationId

      this.messages.push({
        id: nextId(),
        conversation_id: cid,
        role: 'user',
        content,
        created_at: new Date().toISOString(),
      })

      this.messages.push({
        id: nextId(),
        conversation_id: cid,
        role: 'assistant',
        content: '',
        created_at: new Date().toISOString(),
      })
      // 通过响应式数组下标访问（而非本地原始对象），否则 Vue 感知不到流式增量
      const assistantIdx = this.messages.length - 1

      this.streaming = true
      try {
        await sendMessageStream(cid, content, {
          onDelta: (t) => {
            this.messages[assistantIdx].content += t
          },
          onDone: async () => {
            await this.loadConversations()
          },
          onError: (e) => {
            this.messages[assistantIdx].content = `[错误] ${e}`
          },
        })
      } finally {
        this.streaming = false
      }
    },

    async deleteActiveConversation() {
      if (this.activeConversationId == null) return
      await api.deleteConversation(this.activeConversationId)
      this.messages = []
      this.activeConversationId = null
      await this.loadConversations()
    },
  },
})
