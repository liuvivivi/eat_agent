<script setup lang="ts">
import { ref } from 'vue'

const props = defineProps<{ disabled?: boolean }>()
const emit = defineEmits<{ (e: 'send', text: string): void }>()

const text = ref('')

function submit() {
  const t = text.value.trim()
  if (!t || props.disabled) return
  emit('send', t)
  text.value = ''
}
</script>

<template>
  <div class="chat-input">
    <input
      v-model="text"
      type="text"
      placeholder="发消息…"
      :disabled="disabled"
      @keyup.enter="submit"
    />
    <button class="send" :disabled="disabled || !text.trim()" @click="submit">发送</button>
  </div>
</template>

<style scoped>
.chat-input {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  padding-bottom: calc(10px + env(safe-area-inset-bottom));
  background: var(--panel-bg);
  border-top: 1px solid var(--border);
  flex-shrink: 0;
}
input {
  flex: 1;
  height: 40px;
  border: none;
  border-radius: 6px;
  padding: 0 12px;
  font-size: 16px;
  background: #fff;
  outline: none;
}
.send {
  height: 40px;
  padding: 0 18px;
  border-radius: 6px;
  background: var(--wechat-green);
  color: #fff;
  font-size: 15px;
}
.send:disabled {
  background: #b4b4b4;
}
</style>
