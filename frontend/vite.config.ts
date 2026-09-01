import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { VitePWA } from 'vite-plugin-pwa'

export default defineConfig({
  plugins: [
    vue(),

    VitePWA({
      registerType: 'autoUpdate',

      includeAssets: [
        'icon-192.png',
        'icon-512.png',
      ],

      manifest: {
        name: 'Shared Ledger',
        short_name: 'Ledger',
        description: '個人與多人記帳工具',
        theme_color: '#111827',
        background_color: '#f6f7f9',
        display: 'standalone',
        start_url: '/',
        scope: '/',

        icons: [
          {
            src: 'icon-192.png',
            sizes: '192x192',
            type: 'image/png',
          },
          {
            src: 'icon-512.png',
            sizes: '512x512',
            type: 'image/png',
          },
        ],
      },
    }),
  ],
})