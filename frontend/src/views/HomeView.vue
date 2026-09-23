```vue
<script setup lang="ts">
import { ref } from 'vue'
import { supabase } from '../lib/supabase'
import { getOrCreatePersonalLedger } from '../lib/ledger'
import { useRouter } from 'vue-router'

const router = useRouter()

const email = ref('')
const password = ref('')

const loading = ref(false)
const showPassword = ref(false)
const errorMessage = ref('')
const successMessage = ref('')

async function login() {
  errorMessage.value = ''
  successMessage.value = ''

  if (!email.value.trim() || !password.value) {
    errorMessage.value = '請輸入 Email 和密碼'
    return
  }

  loading.value = true

  const { error } = await supabase.auth.signInWithPassword({
    email: email.value.trim(),
    password: password.value,
  })

  if (error) {
    console.error(error)

    if (error.message.includes('Invalid login credentials')) {
      errorMessage.value = 'Email 或密碼錯誤，請重新確認'
    } else if (error.message.includes('Email not confirmed')) {
      errorMessage.value = '此 Email 尚未完成驗證，請先確認驗證信'
    } else {
      errorMessage.value = '登入失敗，請稍後再試'
    }

    loading.value = false
    return
  }

  try {
    await getOrCreatePersonalLedger()

    successMessage.value = '登入成功，正在進入記帳助手...'

    setTimeout(() => {
      router.push('/')
    }, 500)
  } catch (error: any) {
    console.error(error)
    errorMessage.value = error.message || '建立個人帳本失敗'
    loading.value = false
  }
}
</script>

<template>
  <main class="auth-page">

    <div class="auth-card">

      <!-- Logo / Brand -->
      <div class="brand">

        <div class="brand-icon">
          💰
        </div>

        <h1>AI 記帳助手</h1>

        <p class="subtitle">
          簡單、方便的個人與多人記帳
        </p>

      </div>

      <!-- Login -->
      <div class="auth-content">

        <h2>歡迎回來</h2>

        <p class="auth-description">
          登入你的帳號，繼續管理你的記帳資料
        </p>

        <form @submit.prevent="login">

          <!-- Email -->
          <div class="form-group">

            <label for="email">
              Email
            </label>

            <input
              id="email"
              v-model="email"
              type="email"
              placeholder="example@email.com"
              autocomplete="email"
              :disabled="loading"
            />

          </div>

          <!-- Password -->
          <div class="form-group">

            <label for="password">
              密碼
            </label>

            <div class="password-wrapper">

              <input
                id="password"
                v-model="password"
                :type="showPassword ? 'text' : 'password'"
                placeholder="請輸入密碼"
                autocomplete="current-password"
                :disabled="loading"
              />

              <button
                type="button"
                class="password-toggle"
                :aria-label="showPassword ? '隱藏密碼' : '顯示密碼'"
                @click="showPassword = !showPassword"
              >
                {{ showPassword ? '隱藏' : '顯示' }}
              </button>

            </div>

          </div>

          <!-- Error -->
          <div
            v-if="errorMessage"
            class="message error"
          >
            {{ errorMessage }}
          </div>

          <!-- Success -->
          <div
            v-if="successMessage"
            class="message success"
          >
            {{ successMessage }}
          </div>

          <!-- Login button -->
          <button
            type="submit"
            class="primary-button"
            :disabled="loading"
          >
            {{ loading ? '登入中...' : '登入' }}
          </button>

        </form>

        <!-- Register -->
        <div class="switch-auth">

          <span>還沒有帳號？</span>

          <button
            type="button"
            class="link-button"
            @click="router.push('/register')"
          >
            建立新帳號
          </button>

        </div>

      </div>

    </div>

  </main>
</template>

<style scoped>
.auth-page {
  min-height: 100vh;
  min-height: 100dvh;

  display: flex;
  align-items: center;
  justify-content: center;

  padding: 24px;

  background: #f6f7f9;
}

.auth-card {
  width: 100%;
  max-width: 440px;

  background: #ffffff;

  border-radius: 20px;

  padding: 40px;

  box-shadow:
    0 10px 30px rgba(0, 0, 0, 0.06),
    0 2px 8px rgba(0, 0, 0, 0.04);
}

/* Brand */

.brand {
  text-align: center;
  margin-bottom: 32px;
}

.brand-icon {
  width: 56px;
  height: 56px;

  margin: 0 auto 14px;

  display: flex;
  align-items: center;
  justify-content: center;

  font-size: 28px;

  border-radius: 16px;

  background: #f3f4f6;
}

.brand h1 {
  margin: 0;

  font-size: 24px;
  font-weight: 700;

  color: #111827;
}

.subtitle {
  margin: 8px 0 0;

  font-size: 14px;

  color: #6b7280;
}

/* Content */

.auth-content h2 {
  margin: 0;

  font-size: 22px;

  color: #111827;
}

.auth-description {
  margin: 8px 0 24px;

  font-size: 14px;

  color: #6b7280;
}

/* Form */

.form-group {
  margin-bottom: 18px;
}

.form-group label {
  display: block;

  margin-bottom: 7px;

  font-size: 14px;
  font-weight: 600;

  color: #374151;
}

.form-group input {
  width: 100%;

  box-sizing: border-box;

  padding: 12px 14px;

  border: 1px solid #d1d5db;
  border-radius: 10px;

  background: #ffffff;

  font-size: 16px;

  color: #111827;

  outline: none;

  transition:
    border-color 0.2s,
    box-shadow 0.2s;
}

.form-group input:focus {
  border-color: #111827;

  box-shadow:
    0 0 0 3px rgba(17, 24, 39, 0.08);
}

.form-group input:disabled {
  background: #f9fafb;

  cursor: not-allowed;
}

.form-group input::placeholder {
  color: #9ca3af;
}

/* Password */

.password-wrapper {
  position: relative;
}

.password-wrapper input {
  padding-right: 70px;
}

.password-toggle {
  position: absolute;

  right: 10px;
  top: 50%;

  transform: translateY(-50%);

  border: none;

  background: transparent;

  color: #6b7280;

  font-size: 13px;

  cursor: pointer;
}

.password-toggle:hover {
  color: #111827;
}

/* Message */

.message {
  margin-bottom: 16px;

  padding: 11px 13px;

  border-radius: 10px;

  font-size: 14px;

  line-height: 1.5;
}

.error {
  color: #b91c1c;

  background: #fef2f2;

  border: 1px solid #fecaca;
}

.success {
  color: #166534;

  background: #f0fdf4;

  border: 1px solid #bbf7d0;
}

/* Primary button */

.primary-button {
  width: 100%;

  padding: 13px 16px;

  border: none;

  border-radius: 10px;

  background: #111827;

  color: #ffffff;

  font-size: 16px;
  font-weight: 600;

  cursor: pointer;

  transition:
    background 0.2s,
    transform 0.1s;
}

.primary-button:hover:not(:disabled) {
  background: #1f2937;
}

.primary-button:active:not(:disabled) {
  transform: scale(0.99);
}

.primary-button:disabled {
  opacity: 0.6;

  cursor: not-allowed;
}

/* Switch */

.switch-auth {
  display: flex;

  justify-content: center;
  align-items: center;

  gap: 5px;

  margin-top: 24px;

  font-size: 14px;

  color: #6b7280;
}

.link-button {
  padding: 0;

  border: none;

  background: transparent;

  color: #111827;

  font-size: 14px;
  font-weight: 600;

  cursor: pointer;
}

.link-button:hover {
  text-decoration: underline;
}

/* Mobile */

@media (max-width: 600px) {
  .auth-page {
    padding: 16px;
  }

  .auth-card {
    padding: 28px 22px;

    border-radius: 16px;
  }

  .brand {
    margin-bottom: 28px;
  }

  .brand h1 {
    font-size: 22px;
  }

  .auth-content h2 {
    font-size: 20px;
  }
}
</style>
```
