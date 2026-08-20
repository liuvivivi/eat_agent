<script setup lang="ts">
import type { Message } from '../api/types'

defineProps<{ message: Message }>()
</script>

<template>
  <div class="msg" :class="message.role">
    <div class="bubble">{{ message.content }}</div>
  </div>
</template>

<style scoped>
.msg {
  display: flex;
  margin: 10px 14px;
}
.msg.user {
  justify-content: flex-end;
}
.msg.assistant {
  justify-content: flex-start;
}
.bubble {
  max-width: 75%;
  padding: 10px 14px;
  border-radius: 6px;
  line-height: 1.5;
  white-space: pre-wrap;
  word-break: break-word;
  font-size: 16px;
}
.msg.user .bubble {
  background: var(--bubble-green);
}
.msg.assistant .bubble {
  background: #fff;
}
.msg.assistant .bubble:empty {
  min-width: 12px;
  min-height: 20px;
}
</style>
