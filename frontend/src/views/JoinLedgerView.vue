```vue
<template>
  <div class="join-page">

    <!-- Header -->
    <header class="join-header">
      <div class="header-content">
        <h1>加入帳本</h1>
        <p>輸入你的 Email 與名稱即可加入</p>
      </div>
    </header>

    <!-- Main -->
    <main class="join-content">

      <!-- Loading -->
      <div
        v-if="isLoading"
        class="loading"
      >
        正在確認邀請連結...
      </div>

      <!-- Error -->
      <div
        v-else-if="errorMessage"
        class="error-card"
      >
        <div class="error-icon">
          ⚠️
        </div>

        <h2>無法加入帳本</h2>

        <p>
          {{ errorMessage }}
        </p>

        <button
          type="button"
          class="back-button"
          @click="goHome"
        >
          返回首頁
        </button>
      </div>

      <!-- Join Form -->
      <section
        v-else-if="!isJoined"
        class="join-card"
      >

        <div class="ledger-icon">
          📖
        </div>

        <h2>
          加入帳本
        </h2>

        <p class="ledger-name">
          {{ ledgerName || '共同帳本' }}
        </p>

        <div class="description">
          不需要註冊帳號，只要輸入 Email 和名稱即可加入。
        </div>

        <!-- Email -->
        <div class="field">
          <label for="email">
            Email
          </label>

          <input
            id="email"
            v-model.trim="form.email"
            type="email"
            placeholder="例如：example@gmail.com"
            autocomplete="email"
            @keyup.enter="joinLedger"
          />
        </div>

        <!-- Name -->
        <div class="field">
          <label for="display-name">
            名稱
          </label>

          <input
            id="display-name"
            v-model.trim="form.displayName"
            type="text"
            placeholder="例如：小明"
            maxlength="50"
            @keyup.enter="joinLedger"
          />
        </div>

        <!-- Error -->
        <div
          v-if="formError"
          class="form-error"
        >
          {{ formError }}
        </div>

        <!-- Submit -->
        <button
          type="button"
          class="join-button"
          :disabled="isJoining"
          @click="joinLedger"
        >
          {{
            isJoining
              ? '加入中...'
              : '加入帳本'
          }}
        </button>

      </section>

      <!-- Success -->
      <section
        v-if="isJoined"
        class="success-card"
      >

        <div class="success-icon">
          🎉
        </div>

        <h2>
          加入成功！
        </h2>

        <p>
          你已經成功加入
        </p>

        <p class="success-ledger-name">
          {{ ledgerName || '共同帳本' }}
        </p>

        <button
          type="button"
          class="back-button"
          @click="goHome"
        >
          前往首頁
        </button>

      </section>

    </main>

  </div>
</template>


<script>
import { supabase } from '../lib/supabase'

export default {
  name: 'JoinLedgerView',

  data() {
    return {
      isLoading: true,
      isJoining: false,
      isJoined: false,

      errorMessage: '',
      formError: '',

      ledgerName: '',
      ledgerId: null,

      form: {
        email: '',
        displayName: ''
      }
    }
  },

  computed: {

    /*
     * Router:
     *
     * /join/:inviteCode
     */
    inviteToken() {
      return this.$route.params.token
    }
  },

  async mounted() {
    await this.initialize()
  },

  methods: {

    /*
     * ==================================================
     * 初始化
     * ==================================================
     */
    async initialize() {

      this.isLoading = true
      this.errorMessage = ''

      try {

        /*
         * 1. 確認 Token
         */
        const token = this.inviteToken

        if (!token) {
          throw new Error(
            '邀請連結無效，沒有找到邀請 Token。'
          )
        }

        /*
         * 2. 驗證邀請
         */
        const {
          data,
          error
        } = await supabase.rpc(
          'get_ledger_invitation',
          {
            p_token: token
          }
        )

        if (error) {
          console.error(
            'get_ledger_invitation RPC error:',
            error
          )

          throw new Error(
            error.message ||
            '無法驗證邀請連結。'
          )
        }

        console.log(
          'Invitation result:',
          data
        )

        /*
         * RPC 可能回傳：
         *
         * {
         *   success: true,
         *   ledger_id: xxx,
         *   ledger_name: xxx
         * }
         *
         * 或：
         *
         * [
         *   {
         *     success: true,
         *     ledger_id: xxx,
         *     ledger_name: xxx
         *   }
         * ]
         */

        const invitation =
          Array.isArray(data)
            ? data[0]
            : data

        if (!invitation) {
          throw new Error(
            '找不到此邀請連結。'
          )
        }

        /*
         * success = false
         */
        if (
          invitation.success === false
        ) {
          throw new Error(
            invitation.message ||
            '邀請連結無效或已過期。'
          )
        }

        /*
         * 確認 ledger_id
         */
        if (!invitation.ledger_id) {
          throw new Error(
            '邀請連結有效，但找不到對應帳本。'
          )
        }

        /*
         * 儲存帳本資訊
         */
        this.ledgerId =
          invitation.ledger_id

        this.ledgerName =
          invitation.ledger_name ||
          '共同帳本'

      } catch (error) {

        console.error(
          'Initialize join page error:',
          error
        )

        this.errorMessage =
          error.message ||
          '邀請連結無效，請重新取得邀請連結。'

      } finally {

        this.isLoading = false
      }
    },


    /*
     * ==================================================
     * 加入帳本
     * ==================================================
     */
    async joinLedger() {

      this.formError = ''

      /*
       * 1. Email
       */
      const email =
        this.form.email
          .trim()
          .toLowerCase()

      if (!email) {
        this.formError =
          '請輸入 Email。'
        return
      }

      /*
       * 正確的 Email regex
       */
      const emailPattern =
        /^[^\s@]+@[^\s@]+\.[^\s@]+$/

      if (!emailPattern.test(email)) {
        this.formError =
          '請輸入正確的 Email 格式。'
        return
      }

      /*
       * 2. Name
       */
      const displayName =
        this.form.displayName.trim()

      if (!displayName) {
        this.formError =
          '請輸入名稱。'
        return
      }

      /*
       * 3. 確認 Token
       */
      if (!this.inviteToken) {
        this.formError =
          '邀請連結無效。'
        return
      }

      this.isJoining = true

      try {

        /*
         * ==================================================
         * 呼叫加入帳本 RPC
         * ==================================================
         */
        const {
          data,
          error
        } = await supabase.rpc(
          'join_ledger_by_invitation',
          {
            p_token: this.inviteToken,
            p_email: email,
            p_display_name: displayName
          }
        )

        console.log(
          'Join ledger RPC result:',
          data
        )

        /*
         * RPC error
         */
        if (error) {

          console.error(
            'join_ledger_by_invitation RPC error:',
            error
          )

          throw new Error(
            error.message ||
            '加入帳本失敗。'
          )
        }

        /*
         * RPC 回傳可能是：
         *
         * {
         *   success: true,
         *   ledger_id: xxx,
         *   message: xxx
         * }
         *
         * 或：
         *
         * [
         *   {
         *     success: true,
         *     ledger_id: xxx
         *   }
         * ]
         */

        const result =
          Array.isArray(data)
            ? data[0]
            : data

        console.log(
          'Join ledger parsed result:',
          result
        )

        /*
         * 沒有結果
         */
        if (!result) {
          throw new Error(
            '加入帳本失敗：RPC 沒有回傳結果。'
          )
        }

        /*
         * RPC 明確回傳 success = false
         */
        if (
          result.success === false
        ) {
          throw new Error(
            result.message ||
            '無法加入帳本。'
          )
        }

        /*
         * 如果 RPC 有回傳 success，
         * 必須確認真的成功
         */
        if (
          Object.prototype.hasOwnProperty.call(
            result,
            'success'
          ) &&
          result.success !== true
        ) {
          throw new Error(
            result.message ||
            '加入帳本失敗。'
          )
        }

        /*
         * ==================================================
         * 儲存目前帳本
         * ==================================================
         *
         * 讓使用者加入後，
         * 首頁可以知道目前帳本是哪一本。
         */
        const joinedLedgerId =
          result.ledger_id ||
          this.ledgerId

        if (joinedLedgerId) {

          localStorage.setItem(
            'currentLedgerId',
            joinedLedgerId
          )
        }

        /*
         * ==================================================
         * 加入成功
         * ==================================================
         */
        this.isJoined = true

      } catch (error) {

        console.error(
          'Join ledger error:',
          error
        )

        /*
         * 針對常見錯誤轉成比較容易理解的訊息
         */

        if (
          error.code === '23505'
        ) {

          this.formError =
            '這個 Email 已經加入此帳本。'

        } else {

          this.formError =
            error.message ||
            '加入帳本失敗，請稍後再試。'
        }

      } finally {

        this.isJoining = false
      }
    },


    /*
     * ==================================================
     * 返回首頁
     * ==================================================
     */
    goHome() {

      this.$router.push({
        name: 'home'
      })
    }
  }
}
</script>


<style scoped>

.join-page {
  min-height: 100vh;
  background: #f6f7f9;
}

.join-header {
  background: white;
  border-bottom: 1px solid #e5e7eb;
}

.header-content {
  width: 100%;
  max-width: 600px;
  margin: 0 auto;
  padding: 24px 16px;
}

.join-header h1 {
  margin: 0;
  color: #111827;
  font-size: 24px;
  text-align: center;
}

.join-header p {
  margin: 6px 0 0;
  color: #6b7280;
  font-size: 14px;
  text-align: center;
}

.join-content {
  width: 100%;
  max-width: 480px;
  margin: 0 auto;
  padding: 32px 16px;
  box-sizing: border-box;
}

.join-card {
  padding: 28px 24px;
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.04);
  text-align: center;
}

.ledger-icon {
  width: 64px;
  height: 64px;
  margin: 0 auto 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f3f4f6;
  border-radius: 16px;
  font-size: 32px;
}

.join-card h2 {
  margin: 0;
  color: #111827;
  font-size: 22px;
}

.ledger-name {
  margin: 8px 0 0;
  color: #2563eb;
  font-size: 18px;
  font-weight: 600;
}

.description {
  margin: 18px 0 24px;
  color: #6b7280;
  font-size: 14px;
  line-height: 1.6;
}

.field {
  margin-bottom: 18px;
  text-align: left;
}

.field label {
  display: block;
  margin-bottom: 8px;
  color: #374151;
  font-size: 14px;
  font-weight: 500;
}

.field input {
  width: 100%;
  box-sizing: border-box;
  padding: 13px;
  border: 1px solid #d1d5db;
  border-radius: 10px;
  background: white;
  color: #111827;
  font-family: inherit;
  font-size: 16px;
  outline: none;
}

.field input:focus {
  border-color: #2563eb;
  box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.1);
}

.join-button {
  width: 100%;
  margin-top: 4px;
  padding: 14px;
  border: none;
  border-radius: 10px;
  background: #111827;
  color: white;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
}

.join-button:hover {
  opacity: 0.9;
}

.join-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.form-error {
  margin-bottom: 16px;
  padding: 12px;
  border-radius: 10px;
  background: #fff0f0;
  color: #dc2626;
  font-size: 14px;
  line-height: 1.5;
  text-align: left;
}

.error-card {
  padding: 32px 24px;
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 16px;
  text-align: center;
}

.error-icon {
  font-size: 40px;
  margin-bottom: 12px;
}

.error-card h2 {
  margin: 0;
  color: #111827;
  font-size: 20px;
}

.error-card p {
  margin: 12px 0 20px;
  color: #6b7280;
  font-size: 14px;
  line-height: 1.6;
}

.success-card {
  padding: 36px 24px;
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 16px;
  text-align: center;
}

.success-icon {
  font-size: 48px;
  margin-bottom: 12px;
}

.success-card h2 {
  margin: 0;
  color: #047857;
  font-size: 22px;
}

.success-card p {
  margin: 10px 0 0;
  color: #6b7280;
  font-size: 14px;
}

.success-ledger-name {
  color: #111827 !important;
  font-size: 18px !important;
  font-weight: 600;
}

.back-button {
  margin-top: 22px;
  padding: 12px 20px;
  border: none;
  border-radius: 10px;
  background: #111827;
  color: white;
  font-size: 14px;
  cursor: pointer;
}

.loading {
  padding: 50px 20px;
  color: #6b7280;
  text-align: center;
}

@media (max-width: 600px) {

  .join-content {
    padding-top: 20px;
    padding-bottom: 20px;
  }

  .join-card {
    padding: 24px 18px;
  }
}

</style>
```
