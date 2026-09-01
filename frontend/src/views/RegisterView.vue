<script setup lang="ts">
import { ref } from 'vue'
import { supabase } from '../lib/supabase'
import { useRouter } from 'vue-router'

const router = useRouter()

const email = ref('')
const password = ref('')
const confirmPassword = ref('')

const loading = ref(false)
const errorMessage = ref('')
const successMessage = ref('')

async function register() {
  errorMessage.value = ''
  successMessage.value = ''

  if (!email.value || !password.value) {
    errorMessage.value = '請輸入 Email 和密碼'
    return
  }

  if (password.value.length < 6) {
    errorMessage.value = '密碼至少需要 6 個字元'
    return
  }

  if (password.value !== confirmPassword.value) {
    errorMessage.value = '兩次輸入的密碼不一致'
    return
  }

  loading.value = true

  const { data, error } = await supabase.auth.signUp({
    email: email.value,
    password: password.value,
  })

  loading.value = false

  if (error) {
    errorMessage.value = error.message
    return
  }

  if (data.user) {
    successMessage.value =
      '註冊成功！請先確認 Email，再回到登入頁。'
  }

}
</script>

<template>
  <main class="auth-page">

    <div class="auth-card">

      <h1>建立帳號</h1>

      <p class="subtitle">
        開始使用 Shared Ledger
      </p>

      <form @submit.prevent="register">

        <label>
          Email
          <input
            v-model="email"
            type="email"
            placeholder="example@email.com"
          />
        </label>

        <label>
          密碼
          <input
            v-model="password"
            type="password"
            placeholder="至少 6 個字元"
          />
        </label>

        <label>
          確認密碼
          <input
            v-model="confirmPassword"
            type="password"
            placeholder="再次輸入密碼"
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
          {{ loading ? '建立中...' : '建立帳號' }}
        </button>

      </form>

    <button
      v-if="successMessage"
      class="register-button"
      @click="router.push('/login')"
    >
      前往登入
    </button>

    </div>

  </main>
</template>