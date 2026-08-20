<script setup lang="ts">
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import PersonaList from '../components/PersonaList.vue'
import { useChatStore } from '../stores/chat'

const store = useChatStore()
const router = useRouter()

onMounted(async () => {
  await store.loadPersonas()
  await store.loadConversations()
  // 桌面端：进入列表后自动打开第一个角色，形成「左列表 + 右聊天」双栏
  if (window.innerWidth >= 768 && store.personas.length) {
    router.replace(`/chat/${store.personas[0].id}`)
  }
})
</script>

<template>
  <div class="list-view">
    <PersonaList />
  </div>
</template>

<style scoped>
.list-view {
  height: 100%;
}
@media (min-width: 768px) {
  .list-view {
    max-width: 320px;
    margin: 0 auto;
    border-left: 1px solid var(--border);
    border-right: 1px solid var(--border);
  }
}
</style>
