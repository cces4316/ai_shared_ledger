```vue
<template>
  <div class="home">

    <!-- Header -->
    <header class="header">

      <div class="container header-inner">

        <div>
          <h1>AI 記帳助手</h1>
          <p>個人與多人共同記帳</p>
        </div>

        <button
          class="add-button"
          @click="goToAddTransaction"
        >
          ＋ 新增記帳
        </button>

        <button
          class="logout-button"
          @click="logout"
        >
          登出
        </button>
      </div>

    </header>


    <!-- Main -->
    <main class="container">

      <!-- Loading -->
      <div
        v-if="isLoading"
        class="loading"
      >
        載入記帳資料中...
      </div>


      <!-- Error -->
      <div
        v-if="errorMessage"
        class="form-error"
      >
        {{ errorMessage }}
      </div>


      <template v-if="!isLoading">

        <!-- ==================================================
             Current Ledger
        ================================================== -->

        <section class="current-ledger-section">

          <button
            type="button"
            class="current-ledger"
            @click="goToLedgers"
          >

            <div class="current-ledger-left">

              <div class="current-ledger-icon">
                {{ getLedgerIcon(currentLedger.type) }}
              </div>

              <div class="current-ledger-info">

                <div class="current-ledger-label">
                  目前帳本
                </div>

                <div class="current-ledger-name">
                  {{
                    currentLedger.name ||
                    '尚未選擇帳本'
                  }}
                </div>

              </div>

            </div>


            <div class="current-ledger-arrow">
              ›
            </div>

          </button>

        </section>


        <!-- ==================================================
             沒有帳本
        ================================================== -->

        <section
          v-if="!ledgerId"
          class="no-ledger"
        >

          <div class="no-ledger-icon">
            📖
          </div>

          <h2>
            目前還沒有帳本
          </h2>

          <p>
            建立一個帳本後，就可以開始記帳。
          </p>

          <button
            type="button"
            class="create-ledger-button"
            @click="goToLedgers"
          >
            ＋ 建立帳本
          </button>

        </section>


        <template v-else>

          <!-- ==================================================
               Summary
          ================================================== -->

          <section class="summary-grid">

            <!-- 本月收入 -->
            <div class="summary-card">

              <div class="summary-label">
                本月收入
              </div>

              <div class="summary-value income">
                {{
                  formatCurrency(
                    monthlyIncome,
                    currentLedger.base_currency
                  )
                }}
              </div>

            </div>

            <!-- 本月支出 -->
            <div class="summary-card">

              <div class="summary-label">
                本月支出
              </div>

              <div class="summary-value expense">
                {{
                  formatCurrency(
                    monthlyExpense,
                    currentLedger.base_currency
                  )
                }}
              </div>

            </div>

            <!-- 本月結餘 -->
            <div class="summary-card">

              <div class="summary-label">
                本月結餘
              </div>

              <div
                class="summary-value"
                :class="{
                  balance: monthlyBalance >= 0,
                  expense: monthlyBalance < 0
                }"
              >
                {{
                  formatCurrency(
                    monthlyBalance,
                    currentLedger.base_currency
                  )
                }}
              </div>

            </div>

          </section>


          <!-- ==================================================
               Quick Actions
          ================================================== -->

          <section class="section">

            <div class="section-title">
              <h2>快速功能</h2>
            </div>


            <div class="action-grid">

              <!-- 新增記帳 -->
              <button
                class="action-card"
                @click="goToAddTransaction"
              >

                <span class="action-icon">
                  💰
                </span>

                <span>
                  新增記帳
                </span>

              </button>


              <!-- 多人分帳 -->
              <button
                class="action-card"
                @click="goToLedgerMembers"
              >
                <span class="action-icon">👥</span>
                <span>帳本成員</span>
              </button>
              <!-- 查看報表 / 結算 -->
              <button
                class="action-card"
                @click="currentLedger.type === 'split'
                  ? goToSettlement()
                  : goToReport()"
              >
                <span class="action-icon">
                  {{ currentLedger.type === 'split' ? '💸' : '📊' }}
                </span>

                <span>
                  {{ currentLedger.type === 'split' ? '結算' : '查看報表' }}
                </span>
              </button>


              <!-- AI 分析 -->
              <button
                class="action-card"
                @click="goToAIAssistant"
              >

                <span class="action-icon">
                  ✦
                </span>

                <span>
                  AI 分析
                </span>

              </button>

            </div>

          </section>


          <!-- ==================================================
               Recent Transactions
          ================================================== -->

          <section class="section">

            <div class="section-header">

              <h2>
                最近記帳
              </h2>

              <button
                type="button"
                class="view-all"
                @click="goToTransactions"
              >
                查看全部
              </button>

            </div>


            <!-- 沒有資料 -->
            <div
              v-if="
                transactions.length === 0
              "
              class="empty"
            >

              <div class="empty-icon">
                📝
              </div>

              <p>
                目前還沒有記帳資料
              </p>

              <button
                class="empty-button"
                @click="goToAddTransaction"
              >
                新增第一筆記帳
              </button>

            </div>


            <!-- Transaction List -->
            <div
              v-else
              class="transaction-list"
            >

              <div
                v-for="transaction in transactions"
                :key="transaction.id"
                class="transaction-item"
              >

                <!-- 左側：圖示＋名稱 -->
                <div class="transaction-info">

                  <div class="transaction-icon">
                    {{
                      getCategoryIcon(
                        transaction.category
                      )
                    }}
                  </div>

                  <div class="transaction-text">

                    <div class="transaction-title">
                      {{ transaction.title }}
                    </div>

                  </div>

                </div>


                <!-- 日期 / 分類 -->
                <div class="transaction-date">

                  {{
                    formatDate(
                      transaction.transaction_date
                    )
                  }}

                  <span
                    v-if="transaction.category"
                  >
                    ·
                    {{ transaction.category.name }}
                  </span>

                </div>


                <!-- 金額 -->
                <div
                  class="transaction-amount"
                  :class="transaction.type"
                >

                  {{
                    transaction.type === 'income'
                      ? '+'
                      : '-'
                  }}{{ formatCurrency(
                    transaction.amount,
                    transaction.currency
                  ) }}

                </div>

              </div>

            </div>

          </section>

        </template>

      </template>

    </main>

  </div>
</template>


<script>

import { supabase } from '../lib/supabase'


export default {

  name: 'HomeView',


  data() {

    return {

      /* ==================================================
         Loading
      ================================================== */

      isLoading: true,


      /* ==================================================
         Error
      ================================================== */

      errorMessage: '',


      /* ==================================================
         User
      ================================================== */

      user: null,


      /* ==================================================
         Current Ledger
      ================================================== */

      ledgerId: null,

      currentLedger: {
        id: null,
        name: '',
        type: 'personal',
        currency: 'TWD',
        base_currency: 'TWD'
      },


      /* ==================================================
         Transactions
      ================================================== */

      transactions: [],


      /* ==================================================
         Monthly Summary
      ================================================== */

      monthlyIncome: 0,

      monthlyExpense: 0

    }

  },


  computed: {

    /* ==================================================
       本月結餘
    ================================================== */

    monthlyBalance() {

      return (
        this.monthlyIncome -
        this.monthlyExpense
      )

    }

  },


  async mounted() {

    await this.loadHomeData()

  },


  methods: {

    /* ==================================================
       首頁資料
    ================================================== */

    async loadHomeData() {

      this.isLoading = true

      this.errorMessage = ''

      try {

        /*
         * 1. 取得登入使用者
         */

        const {
          data,
          error
        } =
          await supabase.auth.getUser()


        if (error) {
          throw error
        }


        if (!data.user) {

          this.$router.push({
            name: 'login'
          })

          return

        }


        this.user =
          data.user


        /*
         * 2. 取得目前帳本
         */

        await this.loadLedger()


        /*
         * 3. 如果有帳本
         *    才載入交易
         */

        if (this.ledgerId) {

          await this.loadTransactions()

        }

      } catch (error) {

        console.error(
          'Load home data error:',
          error
        )

        this.errorMessage =
          error.message ||
          '載入資料失敗，請稍後再試。'

      } finally {

        this.isLoading = false

      }

    },


    /* ==================================================
       取得目前 Ledger
    ================================================== */

    async loadLedger() {

      /*
       * --------------------------------------------------
       * 1. 優先取得 localStorage 的帳本
       * --------------------------------------------------
       */

      const savedLedgerId =
        localStorage.getItem(
          'currentLedgerId'
        )


      /*
       * --------------------------------------------------
       * 2. 如果有儲存的帳本
       *    確認目前使用者是否可以使用
       * --------------------------------------------------
       */

      if (savedLedgerId) {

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
            base_currency,
            owner_id
          `)

          .eq(
            'id',
            savedLedgerId
          )

          .maybeSingle()


        if (
          !error &&
          data
        ) {

          /*
           * 確認：
           *
           * 1. 是自己的帳本
           * 或
           * 2. 是自己加入的帳本
           */

          const isOwner =
            data.owner_id ===
            this.user.id


          let isMember = false


          if (!isOwner) {

            const {
              data: member
            } =
              await supabase

                .from(
                  'ledger_members'
                )

                .select(
                  'ledger_id'
                )

                .eq(
                  'ledger_id',
                  data.id
                )

                .eq(
                  'user_id',
                  this.user.id
                )

                .maybeSingle()


            isMember =
              !!member

          }


          if (
            isOwner ||
            isMember
          ) {

            this.setCurrentLedger(
              data
            )

            return

          }

        }

        /*
         * 如果 localStorage 的帳本
         * 已不存在或無權限
         * 清除它
         */

        localStorage.removeItem(
          'currentLedgerId'
        )

        localStorage.removeItem(
          'currentLedgerName'
        )

      }


      /*
       * --------------------------------------------------
       * 3. 找自己的第一本帳本
       * --------------------------------------------------
       */

      const {
        data: ownedLedger,
        error: ownedError
      } = await supabase

        .from('ledgers')

        .select(`
          id,
          name,
          type,
          currency,
          base_currency,
          owner_id
        `)

        .eq(
          'owner_id',
          this.user.id
        )

        .order(
          'created_at',
          {
            ascending: true
          }
        )

        .limit(1)
        .maybeSingle()


      if (ownedError) {
        throw ownedError
      }


      if (ownedLedger) {

        this.setCurrentLedger(
          ownedLedger
        )

        return

      }


      /*
       * --------------------------------------------------
       * 4. 如果自己沒有建立帳本
       *    找加入的帳本
       * --------------------------------------------------
       */

      const {
        data: memberData,
        error: memberError
      } = await supabase

        .from('ledger_members')

        .select(`
          ledger_id
        `)

        .eq(
          'user_id',
          this.user.id
        )

        .limit(1)
        .maybeSingle()


      if (memberError) {
        throw memberError
      }


      if (memberData) {

        const {
          data: memberLedger,
          error: memberLedgerError
        } = await supabase

          .from('ledgers')

          .select(`
            id,
            name,
            type,
            currency,
            base_currency,
            owner_id
          `)
          .eq(
            'id',
            memberData.ledger_id
          )

          .maybeSingle()


        if (memberLedgerError) {
          throw memberLedgerError
        }


        if (memberLedger) {

          this.setCurrentLedger(
            memberLedger
          )

          return

        }

      }


      /*
       * --------------------------------------------------
       * 5. 完全沒有帳本
       * --------------------------------------------------
       */

      this.ledgerId = null

      this.currentLedger = {

        id: null,

        name: '',

        type: 'personal',

        currency: 'TWD'

      }

    },


    /* ==================================================
       設定目前帳本
    ================================================== */

    setCurrentLedger(ledger) {
      console.log('setCurrentLedger 收到的 ledger：', ledger)
      console.log('收到的 ledger.id：', ledger?.id)

      if (!ledger || !ledger.id) {
        console.error('錯誤：ledger 沒有 id')
        return
      }

      this.ledgerId = ledger.id

      this.currentLedger = {
        id: ledger.id,
        name: ledger.name,
        type: ledger.type || 'personal',
        currency: ledger.currency || 'TWD',
        base_currency: ledger.base_currency || ledger.currency || 'TWD'
      }

      localStorage.setItem(
        'currentLedgerId',
        ledger.id
      )

      localStorage.setItem(
        'currentLedgerName',
        ledger.name
      )

      console.log('設定後 currentLedger：', this.currentLedger)
      console.log('設定後 currentLedger.id：', this.currentLedger.id)
    },

    /* ==================================================
       取得交易資料
    ================================================== */

    async loadTransactions() {

      if (!this.ledgerId) {
        return
      }


      const {
        data,
        error
      } = await supabase

        .from('transactions')

        .select(`
          id,
          type,
          amount,
          currency,
          base_amount,
          title,
          transaction_date,
          created_at,
          category:categories (
            id,
            name
          )
        `)

        .eq(
          'ledger_id',
          this.ledgerId
        )

        .order(
          'transaction_date',
          {
            ascending: false
          }
        )

        .order(
          'created_at',
          {
            ascending: false
          }
        )

        .limit(5)


      if (error) {
        throw error
      }


      this.transactions =
        data || []


      /*
       * 計算本月收入 / 支出
       */

      await this.loadMonthlySummary()

    },


    /* ==================================================
       本月統計
    ================================================== */

    async loadMonthlySummary() {

      if (!this.ledgerId) {

        this.monthlyIncome = 0

        this.monthlyExpense = 0

        return

      }


      const now =
        new Date()


      const year =
        now.getFullYear()


      const month =
        String(
          now.getMonth() + 1
        ).padStart(
          2,
          '0'
        )


      const startDate =
        `${year}-${month}-01`


      const nextMonth =
        new Date(
          year,
          now.getMonth() + 1,
          1
        )


      const nextYear =
        nextMonth.getFullYear()


      const nextMonthNumber =
        String(
          nextMonth.getMonth() + 1
        ).padStart(
          2,
          '0'
        )


      const endDate =
        `${nextYear}-${nextMonthNumber}-01`


      /*
       * 查詢本月交易
       */

      const {
        data,
        error
      } = await supabase

        .from('transactions')

        .select(`
          type,
          amount,
          currency,
          base_amount,
          transaction_date
        `)

        .eq(
          'ledger_id',
          this.ledgerId
        )

        .gte(
          'transaction_date',
          startDate
        )

        .lt(
          'transaction_date',
          endDate
        )


      if (error) {
        throw error
      }


      let income = 0

      let expense = 0


      for (
        const transaction
        of data || []
      ) {

        const amount =
          Number(
            transaction.base_amount ??
            transaction.amount ??
            0
          )


        if (
          transaction.type ===
          'income'
        ) {

          income += amount

        }


        if (
          transaction.type ===
          'expense'
        ) {

          expense += amount

        }

      }


      this.monthlyIncome =
        income


      this.monthlyExpense =
        expense

    },

    //
    //幣別格式化
    //
    formatCurrency(amount, currency = 'TWD') {

      const currencySymbols = {
        TWD: 'NT$',
        USD: '$',
        JPY: '¥',
        EUR: '€',
        KRW: '₩',
        GBP: '£',
        CNY: '¥',
        HKD: 'HK$',
        SGD: 'S$',
        THB: '฿',
        AUD: 'A$',
        CAD: 'C$'
      }

      const symbol =
        currencySymbols[currency] ||
        currency

      return `${symbol} ${Number(
        amount || 0
      ).toLocaleString('zh-TW', {
        maximumFractionDigits: 2
      })}`
    },

    /* ==================================================
       格式化金額
    ================================================== */

    formatAmount(amount) {

      return Number(
        amount || 0
      ).toLocaleString(
        'zh-TW',
        {
          maximumFractionDigits: 2
        }
      )

    },


    /* ==================================================
       格式化日期
    ================================================== */

    formatDate(date) {

      if (!date) {
        return ''
      }


      const parts =
        date.split('-')


      if (
        parts.length !== 3
      ) {

        return date

      }


      const month =
        Number(
          parts[1]
        )


      const day =
        Number(
          parts[2]
        )


      return `${month}月${day}日`

    },


    /* ==================================================
       分類圖示
    ================================================== */

    getCategoryIcon(
      category
    ) {

      if (!category) {
        return '📝'
      }


      const name =
        category.name


      if (
        name.includes('餐') ||
        name.includes('飲食')
      ) {

        return '🍜'

      }


      if (
        name.includes('交通') ||
        name.includes('捷運') ||
        name.includes('汽車')
      ) {

        return '🚇'

      }


      if (
        name.includes('薪資') ||
        name.includes('收入')
      ) {

        return '💼'

      }


      return '📝'

    },


    /* ==================================================
       帳本圖示
    ================================================== */

    getLedgerIcon(
      type
    ) {
      if (
        type === 'family'
      ) {

        return '🏠'

      }


      if (
        type === 'split'
      ) {

        return '👥'

      }


      return '💰'

    },

    /* ==================================================
      登出
    ================================================== */

    async logout() {

      const confirmed =
        window.confirm(
          '確定要登出嗎？'
        )

      if (!confirmed) {
        return
      }

      try {

        const {
          error
        } = await supabase.auth.signOut()

        if (error) {
          throw error
        }

        /*
        * 清除目前帳本資訊
        */

        localStorage.removeItem(
          'currentLedgerId'
        )

        localStorage.removeItem(
          'currentLedgerName'
        )

        /*
        * 回到登入頁
        */

        this.$router.push({
          name: 'login'
        })

      } catch (error) {

        console.error(
          'Logout error:',
          error
        )

        this.errorMessage =
          error.message ||
          '登出失敗，請稍後再試。'

      }

    },


    /* ==================================================
       前往新增記帳
    ================================================== */

    goToAddTransaction() {
      console.log('currentLedger:', this.currentLedger)
      console.log('currentLedger.id:', this.currentLedger.id)
      
      const ledgerId =
        this.currentLedger.id ||
        this.ledgerId ||
        localStorage.getItem('currentLedgerId')

      if (!ledgerId) {
        alert('請先選擇帳本')
        return
      }

      console.log('前往新增記帳，帳本 ID：', ledgerId)

      this.$router.push({
        path: '/add',
        query: {
          ledger_id: ledgerId
        }
      })
    },


    /* ==================================================
       前往交易
    ================================================== */

    goToTransactions() {

      this.$router.push({
        name: 'transactions'
      })

    },


    /* ==================================================
       前往帳本
    ================================================== */

    goToLedgers() {

      this.$router.push({
        name: 'ledgers'
      })

    },

   /* ==================================================
       前往帳本成員
    ================================================== */
    goToLedgerMembers() {

      this.$router.push({
        name: 'ledger-members'
      })

    },


    /* ==================================================
      前往結算
    ================================================== */
    goToSettlement() {

      const ledgerId =
        this.currentLedger.id ||
        this.ledgerId ||
        localStorage.getItem('currentLedgerId')

      if (!ledgerId) {

        alert('請先選擇帳本')

        return

      }

      this.$router.push({
        path: '/settlement',
        query: {
          ledger_id: ledgerId
        }
      })

    },

    /* ==================================================
      前往報表
    ================================================== */

    goToReport() {

      const ledgerId =
        this.currentLedger.id ||
        this.ledgerId ||
        localStorage.getItem(
          'currentLedgerId'
        )


      if (!ledgerId) {

        alert('請先選擇帳本')

        return

      }


      this.$router.push({

        path: '/report',

        query: {
          ledger_id: ledgerId
        }

      })

    },


    /* ==================================================
      前往AI助手
    ================================================== */

    goToAIAssistant() {
      const ledgerId =
        this.currentLedger.id ||
        this.ledgerId ||
        localStorage.getItem('currentLedgerId')

      if (!ledgerId) {
        alert('請先選擇帳本')
        return
      }

      this.$router.push({
        path: '/ai-assistant',
        query: {
          ledger_id: ledgerId
        }
      })
    },



    /* ==================================================
       尚未完成的功能
    ================================================== */

    showComingSoon(
      feature
    ) {

      alert(
        `${feature}目前尚未完成。`
      )

    }

  }

}

</script>


<style scoped>

/* ==================================================
   Home
================================================== */

.home {
  min-height: 100vh;

  background: #f6f7f9;
}


/* ==================================================
   Container
================================================== */

.container {
  width: 100%;

  max-width: 1200px;

  margin: 0 auto;

  padding-left: 24px;

  padding-right: 24px;
}


/* ==================================================
   Header
================================================== */

.header {
  background: white;

  border-bottom: 1px solid #e5e7eb;
}


.header-inner {
  min-height: 80px;

  display: flex;

  align-items: center;

  justify-content: space-between;

  gap: 20px;
}


.header h1 {
  margin: 0;

  font-size: 28px;

  line-height: 1.3;

  color: #111827;
}


.header p {
  margin: 6px 0 0;

  color: #6b7280;

  font-size: 14px;
}


/* ==================================================
   Add Button
================================================== */

.add-button {
  border: none;

  border-radius: 10px;

  padding: 12px 18px;

  background: #111827;

  color: white;

  font-size: 15px;

  font-weight: 600;

  white-space: nowrap;

  cursor: pointer;

  transition: opacity 0.2s;
}


.add-button:hover {
  opacity: 0.85;
}


/* ==================================================
   Loading
================================================== */

.loading {
  padding: 40px 20px;

  text-align: center;

  color: #6b7280;
}


/* ==================================================
   Error
================================================== */

.form-error {
  margin-top: 24px;

  padding: 12px;

  border-radius: 10px;

  background: #fff0f0;

  color: #dc2626;

  font-size: 14px;
}


/* ==================================================
   Current Ledger
================================================== */

.current-ledger-section {
  padding-top: 24px;
}


.current-ledger {
  width: 100%;

  display: flex;

  align-items: center;

  justify-content: space-between;

  gap: 16px;

  padding: 16px 18px;

  background: white;

  border: 1px solid #e5e7eb;

  border-radius: 14px;

  text-align: left;

  cursor: pointer;

  transition:
    border-color 0.15s,
    transform 0.15s;
}


.current-ledger:hover {
  border-color: #9ca3af;

  transform: translateY(-1px);
}


.current-ledger-left {
  min-width: 0;

  display: flex;

  align-items: center;

  gap: 12px;
}


.current-ledger-icon {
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


.current-ledger-info {
  min-width: 0;
}


.current-ledger-label {
  color: #9ca3af;

  font-size: 12px;

  margin-bottom: 3px;
}


.current-ledger-name {
  color: #111827;

  font-size: 17px;

  font-weight: 600;

  white-space: nowrap;

  overflow: hidden;

  text-overflow: ellipsis;
}


.current-ledger-arrow {
  color: #9ca3af;

  font-size: 26px;

  flex-shrink: 0;
}


/* ==================================================
   No Ledger
================================================== */

.no-ledger {
  margin-top: 24px;

  padding: 50px 20px;

  text-align: center;

  background: white;

  border: 1px solid #e5e7eb;

  border-radius: 14px;
}


.no-ledger-icon {
  font-size: 42px;
}


.no-ledger h2 {
  margin: 12px 0 8px;

  color: #111827;

  font-size: 20px;
}


.no-ledger p {
  margin: 0 0 20px;

  color: #6b7280;

  font-size: 14px;
}


.create-ledger-button {
  border: none;

  border-radius: 10px;

  padding: 11px 18px;

  background: #111827;

  color: white;

  font-size: 14px;

  font-weight: 600;

  cursor: pointer;
}


/* ==================================================
   Summary
================================================== */

.summary-grid {
  display: grid;

  grid-template-columns:
    repeat(3, minmax(0, 1fr));

  gap: 20px;

  padding-top: 24px;
}


.summary-card {
  min-width: 0;

  padding: 24px;

  background: white;

  border: 1px solid #e5e7eb;

  border-radius: 14px;
}


.summary-label {
  color: #6b7280;

  font-size: 14px;
}


.summary-value {
  margin-top: 8px;

  font-size: 28px;

  font-weight: 700;

  color: #111827;

  overflow-wrap: anywhere;
}


.income {
  color: #2563eb;
}


.balance {
  color: rgb(5, 5, 5);
}


.expense {
  color: #dc2626;
}


/* ==================================================
   Section
================================================== */

.section {
  margin-top: 32px;
}


.section-title h2,
.section-header h2 {
  margin: 0;

  font-size: 20px;

  color: #111827;
}


.section-header {
  display: flex;

  justify-content: space-between;

  align-items: center;

  gap: 12px;

  margin-bottom: 14px;
}


/* ==================================================
   View All
================================================== */

.view-all {
  border: none;

  background: transparent;

  color: #2563eb;

  font-size: 14px;

  cursor: pointer;

  white-space: nowrap;
}


/* ==================================================
   Quick Actions
================================================== */

.action-grid {
  display: grid;

  grid-template-columns:
    repeat(4, minmax(0, 1fr));

  gap: 16px;

  margin-top: 16px;
}


.action-card {
  min-height: 120px;

  display: flex;

  flex-direction: column;

  align-items: center;

  justify-content: center;

  gap: 8px;

  background: white;

  border: 1px solid #e5e7eb;

  border-radius: 14px;

  font-size: 15px;

  cursor: pointer;

  transition:
    transform 0.15s,
    border-color 0.15s;
}


.action-card:hover {
  border-color: #9ca3af;

  transform: translateY(-2px);
}


.action-icon {
  font-size: 30px;

  line-height: 1;
}


/* ==================================================
   Transaction List
================================================== */

.transaction-list {
  background: white;

  border: 1px solid #e5e7eb;

  border-radius: 14px;

  overflow: hidden;
}


.transaction-item {
  display: grid;

  grid-template-columns:
    minmax(0, 1fr)
    180px
    100px;

  align-items: center;

  gap: 20px;

  padding: 16px 20px;

  border-bottom: 1px solid #f3f4f6;
}


.transaction-item:last-child {
  border-bottom: none;
}


/* ==================================================
   Transaction Info
================================================== */

.transaction-info {
  min-width: 0;

  display: flex;

  flex-direction: row;

  align-items: center;

  gap: 12px;
}


.transaction-icon {
  width: 42px;

  height: 42px;

  flex-shrink: 0;

  display: flex;

  align-items: center;

  justify-content: center;

  background: #f3f4f6;

  border-radius: 10px;

  font-size: 20px;
}


.transaction-text {
  min-width: 0;
}


.transaction-title {
  color: #111827;

  font-weight: 600;

  white-space: nowrap;

  overflow: hidden;

  text-overflow: ellipsis;
}


/* ==================================================
   Transaction Date
================================================== */

.transaction-date {
  color: #9ca3af;

  font-size: 13px;

  white-space: nowrap;
}


/* ==================================================
   Transaction Amount
================================================== */

.transaction-amount {
  font-weight: 700;

  text-align: right;

  white-space: nowrap;
}


/* ==================================================
   Empty
================================================== */

.empty {
  padding: 50px 20px;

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
  margin: 12px 0 20px;
}


.empty-button {
  border: none;

  border-radius: 10px;

  padding: 10px 16px;

  background: #111827;

  color: white;

  font-size: 14px;

  cursor: pointer;
}


/* ==================================================
   Tablet
================================================== */

@media (
  min-width: 601px
) and (
  max-width: 1024px
) {

  .container {
    max-width: 900px;

    padding-left: 20px;

    padding-right: 20px;
  }


  .header-inner {
    min-height: 76px;
  }


  .header h1 {
    font-size: 26px;
  }


  .summary-grid {
    grid-template-columns:
      repeat(2, minmax(0, 1fr));

    gap: 16px;
  }


  .summary-card:last-child {
    grid-column: span 2;
  }


  .action-grid {
    grid-template-columns:
      repeat(2, minmax(0, 1fr));

    gap: 14px;
  }

}


/* ==================================================
   Mobile
================================================== */

@media (
  max-width: 600px
) {

  .container {
    padding-left: 16px;

    padding-right: 16px;
  }


  .header-inner {
    min-height: auto;

    padding-top: 16px;

    padding-bottom: 16px;

    flex-direction: column;

    align-items: stretch;
  }


  .header h1 {
    font-size: 24px;
  }


  .add-button {
    width: 100%;
  }


  .current-ledger-section {
    padding-top: 20px;
  }


  .current-ledger {
    padding: 14px;
  }


  .current-ledger-icon {
    width: 42px;

    height: 42px;

    font-size: 21px;
  }


  .current-ledger-name {
    font-size: 16px;
  }


  .summary-grid {
    grid-template-columns: 1fr;

    gap: 12px;
  }


  .summary-card {
    padding: 20px;
  }


  .summary-value {
    font-size: 24px;
  }


  .action-grid {
    grid-template-columns:
      repeat(2, minmax(0, 1fr));

    gap: 12px;
  }


  .action-card {
    min-height: 100px;
  }


  /*
   * 手機交易
   */

  .transaction-item {
    grid-template-columns:
      minmax(0, 1fr)
      auto;

    gap: 4px 10px;

    padding: 14px 12px;
  }


  .transaction-info {
    gap: 10px;
  }


  .transaction-icon {
    width: 38px;

    height: 38px;

    font-size: 18px;
  }


  .transaction-title {
    font-size: 15px;
  }


  .transaction-date {
    grid-column: 1;

    font-size: 12px;

    padding-left: 48px;
  }


  .transaction-amount {
    grid-column: 2;

    grid-row: 1 / span 2;

    align-self: center;

    font-size: 14px;
  }

}


/* ==================================================
   Very Small Mobile
================================================== */

@media (
  max-width: 360px
) {

  .container {
    padding-left: 12px;

    padding-right: 12px;
  }


  .header h1 {
    font-size: 22px;
  }


  .summary-card {
    padding: 16px;
  }


  .summary-value {
    font-size: 22px;
  }


  .action-card {
    min-height: 90px;

    font-size: 13px;
  }


  .action-icon {
    font-size: 24px;
  }


  .transaction-item {
    padding: 12px;
  }

}

</style>
