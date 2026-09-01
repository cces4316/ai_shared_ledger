<script setup lang="ts">
import { ref } from 'vue'
import { supabase } from '../lib/supabase'
import { getOrCreatePersonalLedger } from '../lib/ledger'
import { useRouter } from 'vue-router'


const router = useRouter()

const email = ref('')
const password = ref('')

const loading = ref(false)
const errorMessage = ref('')
const successMessage = ref('')

async function login() {
  errorMessage.value = ''
  successMessage.value = ''

  if (!email.value || !password.value) {
    errorMessage.value = '請輸入 Email 和密碼'
    return
  }

  loading.value = true

  const { error } = await supabase.auth.signInWithPassword({
    email: email.value,
    password: password.value,
  })

  loading.value = false

if (error) {
  errorMessage.value = error.message
  loading.value = false
  return
}

try {
  await getOrCreatePersonalLedger()

  router.push('/')
} catch (error: any) {
  console.error(error)
  errorMessage.value = error.message || '建立個人帳本失敗'
}

loading.value = false
}
</script>

<template>
  <main class="auth-page">

    <div class="auth-card">

      <h1>Shared Ledger</h1>

      <p class="subtitle">
        簡單、方便的個人與多人記帳
      </p>

      <form @submit.prevent="login">

        <label>
          Email
          <input
            v-model="email"
            type="email"
            placeholder="example@email.com"
            autocomplete="email"
          />
        </label>

        <label>
          密碼
          <input
            v-model="password"
            type="password"
            placeholder="請輸入密碼"
            autocomplete="current-password"
          />
        </label>

        <p
          v-if="errorMessage"
          class="error"
        >
          {{ errorMessage }}
        </p>

        <p
          v-if="successMessage"
          class="success"
        >
          {{ successMessage }}
        </p>

        <button
          type="submit"
          :disabled="loading"
        >
          {{ loading ? '登入中...' : '登入' }}
        </button>

      </form>

      <button
        class="register-button"
        @click="router.push('/register')"
      >
        建立新帳號
      </button>

    </div>

  </main>
</template>