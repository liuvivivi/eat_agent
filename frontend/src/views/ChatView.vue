<script setup lang="ts">
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import ChatInput from '../components/ChatInput.vue'
import MessageBubble from '../components/MessageBubble.vue'
import PersonaList from '../components/PersonaList.vue'
import { useChatStore } from '../stores/chat'

const store = useChatStore()
const route = useRoute()
const router = useRouter()
const listRef = ref<HTMLElement | null>(null)

const persona = computed(() => store.personas.find((p) => p.id === route.params.personaId))

onMounted(async () => {
  await store.loadPersonas()
  await openCurrent()
})

watch(
  () => route.params.personaId,
  () => {
    if (route.params.personaId) openCurrent()
  },
)

async function openCurrent() {
  await store.openConversation(route.params.personaId as string)
  scrollToBottom()
}

function scrollToBottom() {
  nextTick(() => {
    if (listRef.value) listRef.value.scrollTop = listRef.value.scrollHeight
  })
}

// 消息内容变化（含流式增量）时自动滚到底部
watch(
  () => store.messages.map((m) => m.content),
  () => scrollToBottom(),
)

async function onDelete() {
  await store.deleteActiveConversation()
  router.push('/')
}
</script>

<template>
  <div class="chat-view">
    <aside class="sidebar">
      <PersonaList />
    </aside>

    <main class="chat-main">
      <header class="chat-header">
        <button class="back" @click="router.push('/')">‹</button>
        <div class="avatar small">{{ persona?.avatar }}</div>
        <span class="name">{{ persona?.name }}</span>
        <button class="delete" @click="onDelete">🗑</button>
      </header>

      <div ref="listRef" class="message-list">
        <MessageBubble v-for="m in store.messages" :key="m.id" :message="m" />
        <div v-if="store.messages.length === 0" class="empty">
          和 {{ persona?.name }} 开始聊天吧 👋
        </div>
      </div>

      <ChatInput :disabled="store.streaming" @send="(t) => store.sendMessage(t)" />
    </main>
  </div>
</template>

<style scoped>
.chat-view {
  display: flex;
  height: 100%;
}
.sidebar {
  width: 300px;
  flex-shrink: 0;
  border-right: 1px solid var(--border);
  display: flex;
  background: var(--panel-bg);
}
.chat-main {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  background: var(--bg);
}
.chat-header {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 16px;
  background: var(--panel-bg);
  border-bottom: 1px solid var(--border);
  flex-shrink: 0;
}
.back {
  display: none;
  font-size: 28px;
  line-height: 1;
  color: var(--text-main);
  padding: 0 4px;
}
.avatar.small {
  width: 32px;
  height: 32px;
  border-radius: 6px;
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
}
.name {
  font-size: 17px;
  font-weight: 600;
  flex: 1;
}
.delete {
  font-size: 18px;
  padding: 4px;
}
.message-list {
  flex: 1;
  overflow-y: auto;
  padding: 8px 0;
  -webkit-overflow-scrolling: touch;
}
.empty {
  text-align: center;
  color: var(--text-sub);
  margin-top: 40px;
  font-size: 15px;
}

/* 移动端：隐藏左侧列表，显示返回按钮 */
@media (max-width: 767px) {
  .sidebar {
    display: none;
  }
  .back {
    display: inline-flex;
  }
}
</style>
