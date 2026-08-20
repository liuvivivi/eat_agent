import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { VitePWA } from 'vite-plugin-pwa'

export default defineConfig({
  plugins: [
    vue(),
    VitePWA({
      registerType: 'autoUpdate',
      includeAssets: ['icons/icon.svg'],
      manifest: {
        name: 'Eat Agent',
        short_name: 'EatAgent',
        description: 'AI 角色对话机器人',
        theme_color: '#07c160',
        background_color: '#ededed',
        display: 'standalone',
        start_url: '/',
        lang: 'zh-CN',
        // 注：正式上线建议补 192/512 的 PNG 图标（iOS 也需要 apple-touch-icon）
        icons: [
          { src: 'icons/icon.svg', sizes: 'any', type: 'image/svg+xml', purpose: 'any' },
        ],
      },
    }),
  ],
  server: {
    host: true,
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
})
