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

      <h1>我的帳本</h1>

      <div></div>

    </header>


    <!-- Content -->
    <main class="ledger-content">

      <!-- Error -->
      <div
        v-if="errorMessage"
        class="form-error"
      >
        {{ errorMessage }}
      </div>


      <!-- Loading -->
      <div
        v-if="isLoading"
        class="loading"
      >
        載入帳本中...
      </div>


      <template v-else>

        <!-- 建立帳本 -->
        <section class="create-section">

          <div class="section-title">

            <h2>建立新帳本</h2>

            <p>
              建立個人或多人共同使用的帳本
            </p>

          </div>


          <!-- 帳本名稱 -->
          <div class="field">

            <label for="ledger-name">
              帳本名稱
            </label>

            <input
              id="ledger-name"
              v-model.trim="form.name"
              type="text"
              placeholder="例如：2026 大阪旅行"
              maxlength="100"
            />

          </div>


          <!-- 帳本類型 -->
          <div class="field">

            <label for="ledger-type">
              帳本類型
            </label>

            <select
              id="ledger-type"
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
                新台幣 TWD
              </option>

              <option value="JPY">
                日圓 JPY
              </option>

              <option value="USD">
                美金 USD
              </option>

              <option value="KRW">
                韓元 KRW
              </option>

            </select>

          </div>


          <!-- 建立 -->
          <button
            type="button"
            class="create-button"
            :disabled="isCreating"
            @click="createLedger"
          >
            {{
              isCreating
                ? '建立中...'
                : '＋ 建立帳本'
            }}
          </button>

        </section>


        <!-- 帳本列表 -->
        <section class="ledger-section">

          <div class="section-title">

            <h2>我的帳本</h2>

            <p>
              你可以建立多個帳本
            </p>

          </div>


          <!-- 沒有帳本 -->
          <div
            v-if="ledgers.length === 0"
            class="empty"
          >

            <div class="empty-icon">
              📖
            </div>

            <p>
              目前還沒有帳本
            </p>

          </div>


          <!-- Ledger List -->
          <div
            v-else
            class="ledger-list"
          >

            <button
              v-for="ledger in ledgers"
              :key="ledger.id"
              type="button"
              class="ledger-card"
              @click="selectLedger(ledger)"
            >

              <div class="ledger-icon">
                {{ getLedgerIcon(ledger.type) }}
              </div>


              <div class="ledger-info">

                <div class="ledger-name">
                  {{ ledger.name }}
                </div>

                <div class="ledger-meta">

                  {{ getLedgerTypeName(ledger.type) }}

                  <span>
                    ·
                  </span>

                  {{ ledger.currency }}

                </div>

              </div>


              <div class="ledger-arrow">
                ›
              </div>

            </button>

          </div>

        </section>

      </template>

    </main>

  </div>
</template>


<script>

import { supabase } from '../lib/supabase'


export default {

  name: 'LedgersView',


  data() {

    return {

      /*
       * 是否正在載入
       */
      isLoading: true,


      /*
       * 是否正在建立帳本
       */
      isCreating: false,


      /*
       * 錯誤訊息
       */
      errorMessage: '',


      /*
       * 目前使用者
       */
      user: null,


      /*
       * 帳本列表
       */
      ledgers: [],


      /*
       * 建立帳本表單
       */
      form: {

        name: '',

        type: 'travel',

        currency: 'TWD'

      }

    }

  },


  async mounted() {

    await this.initialize()

  },


  methods: {

    /* ==================================================
       初始化
    ================================================== */

    async initialize() {

      this.isLoading = true

      this.errorMessage = ''


      try {

        /*
         * 1. 取得目前登入使用者
         */
        const {
          data,
          error
        } = await supabase.auth.getUser()


        if (error) {
          throw error
        }


        /*
         * 尚未登入
         */
        if (!data.user) {

          this.$router.push({
            name: 'login'
          })

          return

        }


        this.user = data.user


        /*
         * 2. 取得帳本
         */
        await this.loadLedgers()


      } catch (error) {

        console.error(
          'Initialize ledger page error:',
          error
        )


        this.errorMessage =
          error.message ||
          '載入帳本失敗。'


      } finally {

        this.isLoading = false

      }

    },


    /* ==================================================
       取得帳本
    ================================================== */

    async loadLedgers() {

      if (!this.user) {
        return
      }


      const {
        data,
        error
      } = await supabase

        .from('ledgers')

        .select(`
          id,
          name,
          type,
          currency,
          owner_id,
          created_at
        `)

        .eq(
          'owner_id',
          this.user.id
        )

        .order(
          'created_at',
          {
            ascending: false
          }
        )


      if (error) {
        throw error
      }


      this.ledgers =
        data || []

    },


    /* ==================================================
       建立帳本
    ================================================== */

    async createLedger() {

      this.errorMessage = ''


      /*
       * ---------- 驗證 ----------
       */

      if (!this.user) {

        this.errorMessage =
          '目前沒有登入使用者。'

        return

      }


      if (!this.form.name) {

        this.errorMessage =
          '請輸入帳本名稱。'

        return

      }


      /*
       * 防止連續點擊
       */
      if (this.isCreating) {
        return
      }


      this.isCreating = true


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
              this.user.id

          })

          .select()

          .single()


        if (ledgerError) {

          throw ledgerError

        }



        /*
         * ==========================================
         * 3. 清空表單
         * ==========================================
         */

        this.form.name = ''


        /*
         * 建立成功後
         * 回到預設值
         */
        this.form.type = 'travel'

        this.form.currency = 'TWD'


        /*
         * ==========================================
         * 4. 重新取得帳本
         * ==========================================
         */

        await this.loadLedgers()


      } catch (error) {

        console.error(
          'Create ledger error:',
          error
        )


        /*
         * 針對重複資料提供較友善的訊息
         */
        if (
          error.code === '23505'
        ) {

          this.errorMessage =
            '這個帳本已經建立完成，請重新整理帳本列表。'

        } else {

          this.errorMessage =
            error.message ||
            '建立帳本失敗。'

        }


      } finally {

        this.isCreating = false

      }

    },


    /* ==================================================
       選擇帳本
    ================================================== */

    selectLedger(ledger) {

      /*
       * 目前先使用 localStorage
       *
       * 下一階段可以改成 Pinia
       */

      localStorage.setItem(
        'currentLedgerId',
        ledger.id
      )


      localStorage.setItem(
        'currentLedgerName',
        ledger.name
      )


      /*
       * 回首頁
       */
      this.$router.push({
        name: 'home'
      })

    },


    /* ==================================================
       返回
    ================================================== */

    goBack() {

      this.$router.back()

    },


    /* ==================================================
       帳本圖示
    ================================================== */

    getLedgerIcon(type) {

      if (type === 'travel') {
        return '✈️'
      }


      if (type === 'family') {
        return '🏠'
      }


      if (type === 'shared') {
        return '👥'
      }


      return '💰'

    },


    /* ==================================================
       帳本類型名稱
    ================================================== */

    getLedgerTypeName(type) {

      if (type === 'travel') {
        return '旅遊帳本'
      }


      if (type === 'family') {
        return '家庭帳本'
      }


      if (type === 'shared') {
        return '共同帳本'
      }


      return '個人帳本'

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

  border-bottom: 1px solid #e5e7eb;

  padding: 0 12px;
}


.ledger-header h1 {
  margin: 0;

  text-align: center;

  font-size: 20px;

  color: #111827;
}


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
   Loading
================================================== */

.loading {
  padding: 50px 20px;

  text-align: center;

  color: #6b7280;
}


/* ==================================================
   Section
================================================== */

.create-section,
.ledger-section {
  margin-bottom: 32px;
}


.section-title {
  margin-bottom: 18px;
}


.section-title h2 {
  margin: 0;

  font-size: 20px;

  color: #111827;
}


.section-title p {
  margin: 6px 0 0;

  color: #6b7280;

  font-size: 14px;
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

  border: 1px solid #d1d5db;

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
   Create Button
================================================== */

.create-button {
  width: 100%;

  border: none;

  border-radius: 12px;

  padding: 15px;

  background: #111827;

  color: white;

  font-size: 16px;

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
   Ledger List
================================================== */

.ledger-list {
  display: flex;

  flex-direction: column;

  gap: 10px;
}


/* ==================================================
   Ledger Card
================================================== */

.ledger-card {
  width: 100%;

  display: flex;

  align-items: center;

  gap: 14px;

  padding: 16px;

  background: white;

  border: 1px solid #e5e7eb;

  border-radius: 14px;

  text-align: left;

  cursor: pointer;

  transition:
    transform 0.15s,
    border-color 0.15s;
}


.ledger-card:hover {
  border-color: #9ca3af;

  transform: translateY(-1px);
}


/* ==================================================
   Icon
================================================== */

.ledger-icon {
  width: 46px;

  height: 46px;

  flex-shrink: 0;

  display: flex;

  align-items: center;

  justify-content: center;

  background: #f3f4f6;

  border-radius: 12px;

  font-size: 23px;
}


/* ==================================================
   Info
================================================== */

.ledger-info {
  min-width: 0;

  flex: 1;
}


.ledger-name {
  color: #111827;

  font-size: 16px;

  font-weight: 600;

  overflow: hidden;

  white-space: nowrap;

  text-overflow: ellipsis;
}


.ledger-meta {
  margin-top: 5px;

  color: #9ca3af;

  font-size: 13px;
}


.ledger-arrow {
  color: #9ca3af;

  font-size: 24px;
}


/* ==================================================
   Error
================================================== */

.form-error {
  margin-bottom: 18px;

  padding: 12px;

  border-radius: 10px;

  background: #fff0f0;

  color: #dc2626;

  font-size: 14px;
}


/* ==================================================
   Empty
================================================== */

.empty {
  padding: 40px 20px;

  text-align: center;

  background: white;

  border: 1px solid #e5e7eb;

  border-radius: 14px;

  color: #888;
}


.empty-icon {
  font-size: 36px;
}


.empty p {
  margin: 12px 0 0;
}


/* ==================================================
   Mobile
================================================== */

@media (max-width: 600px) {

  .ledger-header {
    height: 60px;
  }


  .ledger-content {
    padding: 20px 16px;
  }

}


@media (max-width: 360px) {

  .ledger-content {
    padding-left: 12px;

    padding-right: 12px;
  }

}

</style>

