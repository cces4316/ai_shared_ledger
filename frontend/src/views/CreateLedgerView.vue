```vue
<template>
  <div class="ledger-page">

    <!-- Header -->
    <header class="ledger-header">

      <button
        type="button"
        class="back-button"
        @click="goBack"
      >
        ←
      </button>

      <h1>建立帳本</h1>

      <div></div>

    </header>


    <!-- Content -->
    <main class="ledger-content">

      <div class="ledger-card">

        <h2>建立新的帳本</h2>

        <p class="description">
          可以建立個人帳本或多人共同使用的帳本。
        </p>


        <!-- Error -->
        <div
          v-if="errorMessage"
          class="form-error"
        >
          {{ errorMessage }}
        </div>


        <!-- 帳本名稱 -->
        <div class="field">

          <label for="name">
            帳本名稱
          </label>

          <input
            id="name"
            v-model.trim="form.name"
            type="text"
            placeholder="例如：2026 大阪旅遊"
            maxlength="100"
            @keyup.enter="createLedger"
          />

        </div>


        <!-- 帳本類型 -->
        <div class="field">

          <label for="type">
            帳本類型
          </label>

          <select
            id="type"
            v-model="form.type"
          >

            <option value="personal">
              個人帳本
            </option>

            <option value="shared">
              共同帳本
            </option>

            <option value="family">
              家庭帳本
            </option>

            <option value="travel">
              旅遊帳本
            </option>

          </select>

        </div>


        <!-- 幣別 -->
        <div class="field">

          <label for="currency">
            幣別
          </label>

          <select
            id="currency"
            v-model="form.currency"
          >

            <option value="TWD">
              TWD - 新台幣
            </option>

            <option value="JPY">
              JPY - 日圓
            </option>

            <option value="USD">
              USD - 美金
            </option>

            <option value="EUR">
              EUR - 歐元
            </option>

          </select>

        </div>


        <!-- 建立 -->
        <button
          type="button"
          class="create-button"
          :disabled="isSaving"
          @click="createLedger"
        >
          {{
            isSaving
              ? '建立中...'
              : '建立帳本'
          }}
        </button>

      </div>

    </main>

  </div>
</template>


<script>

import { supabase } from '../lib/supabase'


export default {

  name: 'CreateLedgerView',


  data() {

    return {

      isSaving: false,

      errorMessage: '',

      form: {

        name: '',

        type: 'travel',

        currency: 'TWD'

      }

    }

  },


  methods: {

    /* ==================================================
       建立帳本
    ================================================== */

    async createLedger() {

      this.errorMessage = ''


      /*
       * 防止重複送出
       */
      if (this.isSaving) {
        return
      }


      /*
       * 驗證帳本名稱
       */
      if (!this.form.name) {

        this.errorMessage =
          '請輸入帳本名稱。'

        return

      }


      /*
       * 取得目前使用者
       */
      const {
        data: userData,
        error: userError
      } =
        await supabase.auth.getUser()


      if (userError) {

        console.error(
          'Get user error:',
          userError
        )

        this.errorMessage =
          '無法取得使用者資訊。'

        return

      }


      const user =
        userData.user


      if (!user) {

        this.$router.push({
          name: 'login'
        })

        return

      }


      /*
       * 確認 Email
       */
      if (!user.email) {

        this.errorMessage =
          '目前登入帳號沒有 Email，無法建立帳本。'

        return

      }


      this.isSaving = true


      let createdLedger = null


      try {

        /*
         * ==========================================
         * 1. 建立 Ledger
         * ==========================================
         */

        const {
          data: ledger,
          error: ledgerError
        } = await supabase

          .from('ledgers')

          .insert({

            name:
              this.form.name,

            type:
              this.form.type,

            currency:
              this.form.currency,

            owner_id:
              user.id

          })

          .select()

          .single()


        if (ledgerError) {

          throw ledgerError

        }


        createdLedger = ledger


        /*
         * ==========================================
         * 2. 將建立者加入 ledger_members
         * ==========================================
         *
         * Owner 同時也是 ledger_members 的成員。
         *
         * 這裡要完整寫入：
         *
         * user_id
         * email
         * display_name
         * role
         *
         */

        if (memberError) {

          /*
           * Owner 加入失敗
           *
           * 刪除剛剛建立的 Ledger，
           * 避免產生沒有完整 Owner 的帳本。
           */

          console.error(
            'Create owner member error:',
            memberError
          )


          await supabase

            .from('ledgers')

            .delete()

            .eq(
              'id',
              ledger.id
            )


          throw memberError

        }


        /*
         * ==========================================
         * 3. 建立成功
         * ==========================================
         */

        /*
         * 儲存目前帳本
         *
         * 讓其他頁面可以直接取得
         * currentLedgerId
         */

        localStorage.setItem(
          'currentLedgerId',
          ledger.id
        )


        /*
         * 前往首頁
         */

        this.$router.push({
          name: 'home'
        })


      } catch (error) {

        console.error(
          'Create ledger error:',
          error
        )


        this.errorMessage =
          error.message ||
          '建立帳本失敗，請稍後再試。'


      } finally {

        this.isSaving = false

      }

    },


    /* ==================================================
       返回
    ================================================== */

    goBack() {

      this.$router.back()

    }

  }

}

</script>


<style scoped>

/* ==================================================
   Page
================================================== */

.ledger-page {

  min-height: 100vh;

  background: #f6f7f9;

  padding-bottom: 40px;

}


/* ==================================================
   Header
================================================== */

.ledger-header {

  height: 64px;

  display: grid;

  grid-template-columns:
    48px
    1fr
    48px;

  align-items: center;

  background: white;

  border-bottom:
    1px solid #e5e7eb;

  padding: 0 12px;

}


.ledger-header h1 {

  margin: 0;

  text-align: center;

  font-size: 20px;

  color: #111827;

}


/* ==================================================
   Back
================================================== */

.back-button {

  width: 40px;

  height: 40px;

  border: none;

  background: transparent;

  border-radius: 8px;

  font-size: 24px;

  cursor: pointer;

}


.back-button:hover {

  background: #f3f4f6;

}


/* ==================================================
   Content
================================================== */

.ledger-content {

  width: 100%;

  max-width: 600px;

  margin: 0 auto;

  padding: 24px 16px;

}


/* ==================================================
   Card
================================================== */

.ledger-card {

  background: white;

  border:
    1px solid #e5e7eb;

  border-radius: 14px;

  padding: 24px;

}


.ledger-card h2 {

  margin: 0;

  font-size: 22px;

  color: #111827;

}


.description {

  margin:
    8px 0 24px;

  color: #6b7280;

  font-size: 14px;

  line-height: 1.6;

}


/* ==================================================
   Field
================================================== */

.field {

  display: flex;

  flex-direction: column;

  gap: 8px;

  margin-bottom: 18px;

}


.field label {

  color: #374151;

  font-size: 15px;

  font-weight: 500;

}


.field input,
.field select {

  width: 100%;

  box-sizing: border-box;

  border:
    1px solid #d1d5db;

  border-radius: 10px;

  padding: 13px;

  background: white;

  color: #111827;

  font-family: inherit;

  font-size: 16px;

  outline: none;

}


.field input:focus,
.field select:focus {

  border-color: #2563eb;

  box-shadow:
    0 0 0 3px
    rgba(37, 99, 235, 0.1);

}


/* ==================================================
   Error
================================================== */

.form-error {

  margin-bottom: 16px;

  padding: 12px;

  border-radius: 10px;

  background: #fff0f0;

  color: #dc2626;

  font-size: 14px;

}


/* ==================================================
   Button
================================================== */

.create-button {

  width: 100%;

  border: none;

  border-radius: 12px;

  padding: 15px;

  background: #111827;

  color: white;

  font-size: 17px;

  font-weight: 600;

  cursor: pointer;

}


.create-button:hover {

  opacity: 0.9;

}


.create-button:disabled {

  opacity: 0.5;

  cursor: not-allowed;

}


/* ==================================================
   Mobile
================================================== */

@media (max-width: 600px) {

  .ledger-header {

    height: 60px;

  }


  .ledger-content {

    padding:
      20px 16px;

  }


  .ledger-card {

    padding: 20px;

  }

}


@media (max-width: 360px) {

  .ledger-content {

    padding-left: 12px;

    padding-right: 12px;

  }


  .ledger-card {

    padding: 16px;

  }

}

</style>
```
