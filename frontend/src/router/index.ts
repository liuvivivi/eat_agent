import { createRouter, createWebHistory } from 'vue-router'
import ChatListView from '../views/ChatListView.vue'
import ChatView from '../views/ChatView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'chat-list', component: ChatListView },
    { path: '/chat/:personaId', name: 'chat', component: ChatView },
  ],
})

export default router
