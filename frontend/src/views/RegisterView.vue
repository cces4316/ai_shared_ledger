```vue
<script setup lang="ts">
import { ref } from 'vue'
import { supabase } from '../lib/supabase'
import { useRouter } from 'vue-router'

const router = useRouter()

const email = ref('')
const password = ref('')
const confirmPassword = ref('')

const showPassword = ref(false)
const showConfirmPassword = ref(false)

const loading = ref(false)
const errorMessage = ref('')
const successMessage = ref('')

async function register() {
  errorMessage.value = ''
  successMessage.value = ''

  if (!email.value || !password.value || !confirmPassword.value) {
    errorMessage.value = '請完整填寫註冊資訊'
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

function goToLogin() {
  router.push('/login')
}
</script>

<template>
  <main class="auth-page">
    <div class="auth-card">

      <!-- 品牌 -->
      <div class="brand">
        <div class="brand-icon">💰</div>

        <div>
          <h1>AI 記帳助手</h1>
          <p>Shared Ledger</p>
        </div>
      </div>

      <!-- 標題 -->
      <div class="auth-header">
        <h2>建立你的帳號</h2>
        <p>開始管理你的個人與多人帳本</p>
      </div>

      <form @submit.prevent="register">

        <!-- Email -->
        <label>
          <span>Email</span>

          <input
            v-model="email"
            type="email"
            placeholder="example@email.com"
            autocomplete="email"
            :disabled="loading"
          />
        </label>

        <!-- 密碼 -->
        <label>
          <span>密碼</span>

          <div class="password-wrapper">
            <input
              v-model="password"
              :type="showPassword ? 'text' : 'password'"
              placeholder="至少 6 個字元"
              autocomplete="new-password"
              :disabled="loading"
            />

            <button
              type="button"
              class="password-toggle"
              @click="showPassword = !showPassword"
              :aria-label="showPassword ? '隱藏密碼' : '顯示密碼'"
            >
              {{ showPassword ? '隱藏' : '顯示' }}
            </button>
          </div>
        </label>

        <!-- 確認密碼 -->
        <label>
          <span>確認密碼</span>

          <div class="password-wrapper">
            <input
              v-model="confirmPassword"
              :type="showConfirmPassword ? 'text' : 'password'"
              placeholder="再次輸入密碼"
              autocomplete="new-password"
              :disabled="loading"
            />

            <button
              type="button"
              class="password-toggle"
              @click="showConfirmPassword = !showConfirmPassword"
              :aria-label="
                showConfirmPassword ? '隱藏確認密碼' : '顯示確認密碼'
              "
            >
              {{ showConfirmPassword ? '隱藏' : '顯示' }}
            </button>
          </div>
        </label>

        <!-- 訊息 -->
        <p v-if="errorMessage" class="error">
          {{ errorMessage }}
        </p>

        <p v-if="successMessage" class="success">
          {{ successMessage }}
        </p>

        <!-- 註冊 -->
        <button
          type="submit"
          class="primary-button"
          :disabled="loading || !!successMessage"
        >
          {{ loading ? '建立中...' : '建立帳號' }}
        </button>

      </form>

      <!-- 成功後 -->
      <button
        v-if="successMessage"
        class="secondary-button"
        @click="goToLogin"
      >
        前往登入
      </button>

      <!-- 返回登入 -->
      <button
        v-else
        class="back-login"
        @click="goToLogin"
      >
        已經有帳號？返回登入
      </button>

    </div>
  </main>
</template>

<style scoped>
.auth-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  background: #f6f7f9;
}

.auth-card {
  width: 100%;
  max-width: 430px;
  padding: 36px;
  background: #ffffff;
  border-radius: 20px;
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.08);
}

/* 品牌 */

.brand {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  margin-bottom: 28px;
}

.brand-icon {
  width: 48px;
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 26px;
  background: #f1f3f5;
  border-radius: 14px;
}

.brand h1 {
  margin: 0;
  font-size: 22px;
  color: #111827;
}

.brand p {
  margin: 3px 0 0;
  font-size: 13px;
  color: #6b7280;
}

/* 標題 */

.auth-header {
  margin-bottom: 24px;
  text-align: center;
}

.auth-header h2 {
  margin: 0 0 8px;
  font-size: 24px;
  color: #111827;
}

.auth-header p {
  margin: 0;
  font-size: 14px;
  color: #6b7280;
}

/* 表單 */

form {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

label {
  display: flex;
  flex-direction: column;
  gap: 7px;
}

label span {
  font-size: 14px;
  font-weight: 600;
  color: #374151;
}

input {
  width: 100%;
  box-sizing: border-box;
  padding: 12px 14px;
  border: 1px solid #d1d5db;
  border-radius: 10px;
  font-size: 15px;
  outline: none;
  background: #ffffff;
  transition: border-color 0.2s, box-shadow 0.2s;
}

input:focus {
  border-color: #6b7280;
  box-shadow: 0 0 0 3px rgba(107, 114, 128, 0.12);
}

input:disabled {
  background: #f3f4f6;
}

/* 密碼 */

.password-wrapper {
  position: relative;
}

.password-wrapper input {
  padding-right: 65px;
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
  padding: 4px 6px;
}

.password-toggle:hover {
  color: #111827;
}

/* 訊息 */

.error {
  margin: -2px 0 0;
  padding: 10px 12px;
  border-radius: 8px;
  background: #fef2f2;
  color: #b91c1c;
  font-size: 14px;
}

.success {
  margin: -2px 0 0;
  padding: 10px 12px;
  border-radius: 8px;
  background: #f0fdf4;
  color: #15803d;
  font-size: 14px;
}

/* 按鈕 */

.primary-button,
.secondary-button {
  width: 100%;
  padding: 13px 16px;
  border-radius: 10px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: 0.2s;
}

.primary-button {
  border: none;
  background: #111827;
  color: #ffffff;
}

.primary-button:hover:not(:disabled) {
  background: #1f2937;
}

.primary-button:disabled {
  opacity: 0.55;
  cursor: not-allowed;
}

.secondary-button {
  margin-top: 12px;
  border: 1px solid #d1d5db;
  background: #ffffff;
  color: #374151;
}

.secondary-button:hover {
  background: #f9fafb;
}

.back-login {
  width: 100%;
  margin-top: 20px;
  padding: 8px;
  border: none;
  background: transparent;
  color: #6b7280;
  font-size: 14px;
  cursor: pointer;
}

.back-login:hover {
  color: #111827;
}

/* 手機 */

@media (max-width: 600px) {
  .auth-page {
    padding: 16px;
  }

  .auth-card {
    padding: 28px 22px;
    border-radius: 16px;
  }

  .auth-header h2 {
    font-size: 22px;
  }
}
</style>
```
