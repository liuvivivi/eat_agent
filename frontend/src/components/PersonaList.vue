<script setup lang="ts">
import { useRoute, useRouter } from 'vue-router'
import { useChatStore } from '../stores/chat'

const store = useChatStore()
const router = useRouter()
const route = useRoute()

function lastMessageFor(personaId: string): string {
  const conv = store.conversations.find((c) => c.persona_id === personaId)
  return conv?.last_message || ''
}

function isActive(personaId: string): boolean {
  return route.params.personaId === personaId
}

function open(personaId: string) {
  router.push(`/chat/${personaId}`)
}
</script>

<template>
  <div class="persona-list">
    <header class="list-header">AI 角色</header>
    <ul class="items">
      <li
        v-for="p in store.personas"
        :key="p.id"
        class="item"
        :class="{ active: isActive(p.id) }"
        @click="open(p.id)"
      >
        <div class="avatar">{{ p.avatar }}</div>
        <div class="meta">
          <div class="name">{{ p.name }}</div>
          <div class="preview">{{ lastMessageFor(p.id) || p.description }}</div>
        </div>
      </li>
    </ul>
  </div>
</template>

<style scoped>
.persona-list {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  background: var(--panel-bg);
}
.list-header {
  padding: 16px;
  font-size: 20px;
  font-weight: 600;
  color: var(--text-main);
  background: var(--panel-bg);
  border-bottom: 1px solid var(--border);
  flex-shrink: 0;
}
.items {
  list-style: none;
  overflow-y: auto;
  flex: 1;
}
.item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  cursor: pointer;
  border-bottom: 1px solid #f0f0f0;
}
.item:active {
  background: #e7e7e7;
}
.item.active {
  background: #d9d9d9;
}
.avatar {
  width: 44px;
  height: 44px;
  border-radius: 6px;
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  flex-shrink: 0;
}
.meta {
  flex: 1;
  min-width: 0;
}
.name {
  font-size: 16px;
  color: var(--text-main);
}
.preview {
  font-size: 13px;
  color: var(--text-sub);
  margin-top: 2px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
</style>
