<template>
  <div class="transactions-page">

    <!-- ==================================================
         Header
    ================================================== -->

    <header class="page-header">

      <div class="header-inner">

        <button
          type="button"
          class="back-button"
          @click="goBack"
        >
          ←
        </button>

        <div class="header-title">

          <h1>
            所有記帳
          </h1>

          <p>
            查看與管理所有交易
          </p>

        </div>

        <button
          type="button"
          class="add-button"
          @click="goToAddTransaction"
        >
          ＋ 新增
        </button>

      </div>

    </header>


    <!-- ==================================================
         Main
    ================================================== -->

    <main class="container">

      <!-- ==================================================
           Error
      ================================================== -->

      <div
        v-if="errorMessage"
        class="form-error"
      >
        {{ errorMessage }}
      </div>


      <!-- ==================================================
           Loading
      ================================================== -->

      <div
        v-if="isLoading"
        class="loading"
      >
        載入記帳資料中...
      </div>


      <!-- ==================================================
           Content
      ================================================== -->

      <template v-else>


        <!-- ==================================================
             Summary
        ================================================== -->

        <section class="summary-grid">

          <!-- 收入 -->

          <div class="summary-card">

            <div class="summary-label">
              本月收入
            </div>

            <div class="summary-value income">
              {{ formatLedgerCurrency(monthlyIncome) }}
            </div>

          </div>


          <!-- 支出 -->

          <div class="summary-card">

            <div class="summary-label">
              本月支出
            </div>

            <div class="summary-value expense">
              {{ formatLedgerCurrency(monthlyExpense) }}
            </div>

          </div>


          <!-- 結餘 -->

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
              {{ formatLedgerCurrency(monthlyBalance) }}
            </div>

          </div>

        </section>


        <!-- ==================================================
             Transaction Section
        ================================================== -->

        <section class="section">


          <!-- Section Header -->

          <div class="section-header">

            <div>

              <h2>
                記帳紀錄
              </h2>

              <p>
                共 {{ transactions.length }} 筆
              </p>

            </div>


            <button
              type="button"
              class="add-small-button"
              @click="goToAddTransaction"
            >
              ＋ 新增記帳
            </button>

          </div>


          <!-- ==================================================
               Empty
          ================================================== -->

          <div
            v-if="transactions.length === 0"
            class="empty"
          >

            <div class="empty-icon">
              📝
            </div>

            <h3>
              目前還沒有記帳資料
            </h3>

            <p>
              開始新增第一筆記帳吧！
            </p>

            <button
              type="button"
              class="empty-button"
              @click="goToAddTransaction"
            >
              新增第一筆記帳
            </button>

          </div>


          <!-- ==================================================
               Transaction List
          ================================================== -->

          <div
            v-else
            class="transaction-list"
          >

            <div
              v-for="transaction in transactions"
              :key="transaction.id"
              class="transaction-item"
            >


              <!-- ==================================================
                   Transaction Main
              ================================================== -->

              <div class="transaction-main">


                <!-- Icon -->

                <div class="transaction-icon">

                  {{ getCategoryIcon(transaction.category) }}

                </div>


                <!-- Information -->

                <div class="transaction-info">

                  <div class="transaction-title">

                    {{ transaction.title }}

                  </div>


                  <div class="transaction-meta">

                    <span>

                      {{ formatDate(
                        transaction.transaction_date
                      ) }}

                    </span>


                    <span
                      v-if="transaction.category"
                    >
                      · {{ transaction.category.name }}
                    </span>


                    <span
                      v-else
                    >
                      · 未分類
                    </span>

                  </div>

                </div>

              </div>


              <!-- ==================================================
                   Amount
              ================================================== -->

              <div
                class="transaction-amount"
                :class="transaction.type"
              >

                {{
                  transaction.type === 'income'
                    ? '+'
                    : '-'
                }}{{ formatTransactionAmount(transaction) }}

              </div>


              <!-- ==================================================
                   Actions
              ================================================== -->

              <div class="transaction-actions">

                <!-- 編輯 -->

                <button
                  type="button"
                  class="edit-button"
                  @click="
                    editTransaction(
                      transaction.id
                    )
                  "
                >
                  編輯
                </button>


                <!-- 刪除 -->

                <button
                  type="button"
                  class="delete-button"
                  @click="
                    confirmDelete(
                      transaction
                    )
                  "
                >
                  刪除
                </button>

              </div>


            </div>

          </div>

        </section>

      </template>

    </main>


    <!-- ==================================================
         Delete Confirm Modal
    ================================================== -->

    <div
      v-if="deleteTarget"
      class="modal-overlay"
      @click.self="cancelDelete"
    >

      <div class="confirm-modal">


        <!-- Icon -->

        <div class="confirm-icon">
          🗑️
        </div>


        <!-- Title -->

        <h3>
          確定要刪除嗎？
        </h3>


        <!-- Description -->

        <p>

          確定要刪除

          <strong>
            {{ deleteTarget.title }}
          </strong>

          這筆記帳嗎？

        </p>


        <p class="warning-text">
          刪除後將無法復原。
        </p>


        <!-- Actions -->

        <div class="confirm-actions">

          <!-- Cancel -->

          <button
            type="button"
            class="cancel-button"
            :disabled="isDeleting"
            @click="cancelDelete"
          >
            取消
          </button>


          <!-- Confirm -->

          <button
            type="button"
            class="confirm-delete-button"
            :disabled="isDeleting"
            @click="deleteTransaction"
          >

            {{
              isDeleting
                ? '刪除中...'
                : '確定刪除'
            }}

          </button>

        </div>

      </div>

    </div>

  </div>
</template>


<script>

import { supabase } from '../lib/supabase'


export default {

  name: 'TransactionsView',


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
         Ledger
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

      monthlyExpense: 0,


      /* ==================================================
         Delete
      ================================================== */

      deleteTarget: null,

      isDeleting: false

    }

  },


  computed: {

    /* ==================================================
       Monthly Balance
    ================================================== */

    monthlyBalance() {

      return (
        this.monthlyIncome -
        this.monthlyExpense
      )

    }

  },


  async mounted() {

    await this.loadPageData()

  },


  methods: {


    /* ==================================================
       載入頁面資料
    ================================================== */

    async loadPageData() {

      this.isLoading = true

      this.errorMessage = ''


      try {


        /* ----------------------------------------------
           1. 取得目前登入使用者
        ---------------------------------------------- */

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


        /* ----------------------------------------------
           2. 取得 Ledger
        ---------------------------------------------- */

        await this.loadLedger()


        /* ----------------------------------------------
           3. 取得交易
        ---------------------------------------------- */

        if (this.ledgerId) {

          await this.loadTransactions()

        }


      } catch (error) {

        console.error(
          'Load transactions page error:',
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
       取得 Ledger
    ================================================== */

    async loadLedger() {

      /* ==================================================
        1. 優先取得目前選擇的帳本
      ================================================== */

      const currentLedgerId =
        localStorage.getItem(
          'currentLedgerId'
        )


      /* ==================================================
        2. 如果沒有目前帳本
      ================================================== */

      if (!currentLedgerId) {

        this.ledgerId = null

        this.errorMessage =
          '目前沒有選擇帳本。'

        return

      }


      /* ==================================================
        3. 確認目前使用者是否可以使用此帳本
      ================================================== */

      const {
        data: ledger,
        error: ledgerError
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
          currentLedgerId
        )

        .maybeSingle()


      if (ledgerError) {
        throw ledgerError
      }


      if (!ledger) {

        this.ledgerId = null

        this.errorMessage =
          '找不到目前的帳本。'

        return

      }


      /* ==================================================
        4. Owner 可以直接使用
      ================================================== */

      if (
        ledger.owner_id ===
        this.user.id
      ) {

        this.ledgerId =
          ledger.id

        this.currentLedger = {
          id: ledger.id,
          name: ledger.name,
          type: ledger.type || 'personal',
          currency: (
            ledger.base_currency ||
            ledger.currency ||
            'TWD'
          ).toUpperCase(),
          base_currency: (
            ledger.base_currency ||
            ledger.currency ||
            'TWD'
          ).toUpperCase()
        }

        return

      }


      /* ==================================================
        5. Member / Guest 使用者
           確認是否為帳本成員
      ================================================== */

      const {
        data: membership,
        error: membershipError
      } = await supabase

        .from('ledger_members')

        .select(`
          id,
          user_id,
          email
        `)

        .eq(
          'ledger_id',
          currentLedgerId
        )

        .eq(
          'user_id',
          this.user.id
        )

        .maybeSingle()


      if (membershipError) {
        throw membershipError
      }


      if (!membership) {

        this.ledgerId = null

        this.errorMessage =
          '你沒有權限查看此帳本。'

        return

      }


      /* ==================================================
        6. 設定目前帳本
      ================================================== */

      this.ledgerId =
        ledger.id

      this.currentLedger = {
        id: ledger.id,
        name: ledger.name,
        type: ledger.type || 'personal',
        currency: (
          ledger.base_currency ||
          ledger.currency ||
          'TWD'
        ).toUpperCase(),
        base_currency: (
          ledger.base_currency ||
          ledger.currency ||
          'TWD'
        ).toUpperCase()
      }

    },


    /* ==================================================
       取得所有交易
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
          exchange_rate,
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


      if (error) {
        throw error
      }


      this.transactions =
        data || []


      /* ----------------------------------------------
         更新本月統計
      ---------------------------------------------- */

      await this.loadMonthlySummary()

    },


    /* ==================================================
       本月收入 / 支出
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


      const {
        data,
        error
      } = await supabase

        .from('transactions')

        .select(`
          type,
          amount,
          currency,
          exchange_rate,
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
        const transaction of data || []
      ) {

        /*
         * 優先使用 base_amount
         *
         * base_amount =
         * 原始金額 × 建立交易時的匯率
         *
         * 舊資料如果沒有 base_amount，
         * 才退回使用 amount。
         */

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


    /* ==================================================
       編輯交易
    ================================================== */

    editTransaction(
      transactionId
    ) {

      this.$router.push({

        name: 'add',

        query: {
          edit: transactionId
        }

      })

    },


    /* ==================================================
       開啟刪除確認視窗
    ================================================== */

    confirmDelete(
      transaction
    ) {

      this.deleteTarget =
        transaction

    },


    /* ==================================================
       取消刪除
    ================================================== */

    cancelDelete() {

      if (this.isDeleting) {
        return
      }


      this.deleteTarget =
        null

    },


    /* ==================================================
       確定刪除
    ================================================== */

    async deleteTransaction() {

      if (
        !this.deleteTarget ||
        this.isDeleting
      ) {

        return

      }


      this.isDeleting = true

      this.errorMessage = ''


      try {


        const transactionId =
          this.deleteTarget.id


        /* ----------------------------------------------
           從 Supabase 刪除
        ---------------------------------------------- */

        const {
          error
        } = await supabase

          .from('transactions')

          .delete()

          .eq(
            'id',
            transactionId
          )

          .eq(
            'ledger_id',
            this.ledgerId
          )


        if (error) {
          throw error
        }


        /* ----------------------------------------------
           關閉確認視窗
        ---------------------------------------------- */

        this.deleteTarget =
          null


        /* ----------------------------------------------
           重新載入資料
        ---------------------------------------------- */

        await this.loadTransactions()


      } catch (error) {

        console.error(
          'Delete transaction error:',
          error
        )


        this.errorMessage =
          error.message ||
          '刪除失敗，請稍後再試。'


      } finally {

        this.isDeleting =
          false

      }

    },


    /* ==================================================
       格式化純數字
    ================================================== */

    formatAmount(
      amount
    ) {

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
       取得幣別符號
    ================================================== */

    getCurrencySymbol(
      currency
    ) {

      const symbols = {

        TWD: 'NT$',

        JPY: '¥',

        USD: '$',

        EUR: '€',

        KRW: '₩',

        GBP: '£',

        CNY: '¥',

        HKD: 'HK$',

        SGD: 'S$',

        AUD: 'A$',

        CAD: 'C$'

      }


      const code =
        (
          currency ||
          'TWD'
        ).toUpperCase()


      return (
        symbols[code] ||
        `${code} `
      )

    },


    /* ==================================================
       格式化帳本統計金額
       使用 Ledger Base Currency
    ================================================== */

    formatLedgerCurrency(
      amount
    ) {

      const currency =
        (
          this.currentLedger?.base_currency ||
          this.currentLedger?.currency ||
          'TWD'
        ).toUpperCase()


      return (
        this.getCurrencySymbol(currency) +
        this.formatAmount(amount)
      )

    },


    /* ==================================================
       格式化單筆交易金額
       使用該筆交易自己的 Currency
    ================================================== */

    formatTransactionAmount(
      transaction
    ) {

      const currency =
        (
          transaction.currency ||
          this.currentLedger?.base_currency ||
          this.currentLedger?.currency ||
          'TWD'
        ).toUpperCase()


      return (
        this.getCurrencySymbol(currency) +
        this.formatAmount(
          transaction.amount
        )
      )

    },


    /* ==================================================
       格式化日期
    ================================================== */

    formatDate(
      date
    ) {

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
       分類 Icon
    ================================================== */

    getCategoryIcon(
      category
    ) {

      if (!category) {
        return '📝'
      }


      const name =
        category.name || ''


      /* 餐飲 */

      if (
        name.includes('餐') ||
        name.includes('飲食')
      ) {

        return '🍜'

      }


      /* 交通 */

      if (
        name.includes('交通') ||
        name.includes('捷運') ||
        name.includes('汽車')
      ) {

        return '🚇'

      }


      /* 薪資 */

      if (
        name.includes('薪資') ||
        name.includes('收入')
      ) {

        return '💼'

      }


      /* 購物 */

      if (
        name.includes('購物') ||
        name.includes('服飾')
      ) {

        return '🛍️'

      }


      /* 娛樂 */

      if (
        name.includes('娛樂') ||
        name.includes('休閒')
      ) {

        return '🎮'

      }


      /* 住房 */

      if (
        name.includes('住房') ||
        name.includes('房租')
      ) {

        return '🏠'

      }


      /* 其他 */

      return '📝'

    },


    /* ==================================================
       前往新增記帳
    ================================================== */

    goToAddTransaction() {

      this.$router.push({
        name: 'add'
      })

    },


    /* ==================================================
       返回
    ================================================== */

    goBack() {

      this.$router.push({
        name: 'home'
      })

    }

  }

}

</script>


<style scoped>

/* ==================================================
   Page
================================================== */

.transactions-page {

  min-height: 100vh;

  background: #f6f7f9;

  padding-bottom: 40px;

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

.page-header {

  background: white;

  border-bottom:
    1px solid #e5e7eb;

}


.header-inner {

  max-width: 1200px;

  min-height: 80px;

  margin: 0 auto;

  padding:
    0 24px;

  display: grid;

  grid-template-columns:
    48px
    1fr
    auto;

  align-items: center;

  gap: 16px;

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


.header-title h1 {

  margin: 0;

  color: #111827;

  font-size: 24px;

}


.header-title p {

  margin:
    4px 0 0;

  color: #6b7280;

  font-size: 13px;

}


.add-button {

  border: none;

  border-radius: 10px;

  padding:
    11px 16px;

  background: #111827;

  color: white;

  font-size: 14px;

  font-weight: 600;

  cursor: pointer;

}


.add-button:hover {

  opacity: 0.88;

}


/* ==================================================
   Loading
================================================== */

.loading {

  padding:
    60px 20px;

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

  padding: 22px;

  background: white;

  border:
    1px solid #e5e7eb;

  border-radius: 14px;

}


.summary-label {

  color: #6b7280;

  font-size: 14px;

}


.summary-value {

  margin-top: 8px;

  color: #111827;

  font-size: 26px;

  font-weight: 700;

  overflow-wrap: anywhere;

}


.income {

  color: #2563eb;

}


.expense {

  color: #dc2626;

}


.balance {

  color: rgb(5, 5, 5);

}


/* ==================================================
   Section
================================================== */

.section {

  margin-top: 32px;

}


.section-header {

  display: flex;

  align-items: center;

  justify-content: space-between;

  gap: 12px;

  margin-bottom: 14px;

}


.section-header h2 {

  margin: 0;

  color: #111827;

  font-size: 20px;

}


.section-header p {

  margin:
    4px 0 0;

  color: #9ca3af;

  font-size: 13px;

}


.add-small-button {

  border:
    1px solid #d1d5db;

  border-radius: 9px;

  padding:
    9px 13px;

  background: white;

  color: #374151;

  font-size: 13px;

  cursor: pointer;

}


.add-small-button:hover {

  background: #f9fafb;

}


/* ==================================================
   Transaction List
================================================== */

.transaction-list {

  overflow: hidden;

  background: white;

  border:
    1px solid #e5e7eb;

  border-radius: 14px;

}


/* ==================================================
   Transaction Item
================================================== */

.transaction-item {

  display: grid;

  grid-template-columns:
    minmax(0, 1fr)
    auto
    auto;

  align-items: center;

  gap: 20px;

  padding:
    16px 20px;

  border-bottom:
    1px solid #f3f4f6;

}


.transaction-item:last-child {

  border-bottom: none;

}


/* ==================================================
   Main
================================================== */

.transaction-main {

  min-width: 0;

  display: flex;

  align-items: center;

  gap: 12px;

}


/* ==================================================
   Icon
================================================== */

.transaction-icon {

  width: 44px;

  height: 44px;

  flex-shrink: 0;

  display: flex;

  align-items: center;

  justify-content: center;

  background: #f3f4f6;

  border-radius: 10px;

  font-size: 21px;

}


/* ==================================================
   Info
================================================== */

.transaction-info {

  min-width: 0;

}


.transaction-title {

  overflow: hidden;

  color: #111827;

  font-size: 15px;

  font-weight: 600;

  white-space: nowrap;

  text-overflow: ellipsis;

}


.transaction-meta {

  margin-top: 4px;

  color: #9ca3af;

  font-size: 12px;

}


/* ==================================================
   Amount
================================================== */

.transaction-amount {

  min-width: 110px;

  text-align: right;

  font-size: 15px;

  font-weight: 700;

  white-space: nowrap;

}


/* ==================================================
   Actions
================================================== */

.transaction-actions {

  display: flex;

  align-items: center;

  gap: 8px;

}


.edit-button,
.delete-button {

  border: none;

  border-radius: 8px;

  padding:
    8px 12px;

  font-size: 13px;

  font-weight: 500;

  cursor: pointer;

}


.edit-button {

  background: #eff6ff;

  color: #2563eb;

}


.edit-button:hover {

  background: #dbeafe;

}


.delete-button {

  background: #fff1f2;

  color: #dc2626;

}


.delete-button:hover {

  background: #ffe4e6;

}


/* ==================================================
   Empty
================================================== */

.empty {

  padding:
    60px 20px;

  text-align: center;

  background: white;

  border:
    1px solid #e5e7eb;

  border-radius: 14px;

}


.empty-icon {

  font-size: 40px;

}


.empty h3 {

  margin:
    14px 0 0;

  color: #374151;

  font-size: 17px;

}


.empty p {

  margin:
    8px 0 20px;

  color: #9ca3af;

  font-size: 14px;

}


.empty-button {

  border: none;

  border-radius: 10px;

  padding:
    11px 18px;

  background: #111827;

  color: white;

  font-size: 14px;

  cursor: pointer;

}


/* ==================================================
   Modal Overlay
================================================== */

.modal-overlay {

  position: fixed;

  inset: 0;

  z-index: 1000;

  display: flex;

  align-items: center;

  justify-content: center;

  padding: 20px;

  background:
    rgba(0, 0, 0, 0.45);

}


/* ==================================================
   Confirm Modal
================================================== */

.confirm-modal {

  width: 100%;

  max-width: 380px;

  padding:
    28px 24px;

  background: white;

  border-radius: 16px;

  box-shadow:
    0 20px 40px
    rgba(0, 0, 0, 0.15);

  text-align: center;

}


/* ==================================================
   Confirm Icon
================================================== */

.confirm-icon {

  width: 52px;

  height: 52px;

  margin:
    0 auto 16px;

  display: flex;

  align-items: center;

  justify-content: center;

  background: #fff1f2;

  border-radius: 50%;

  font-size: 24px;

}


/* ==================================================
   Confirm Text
================================================== */

.confirm-modal h3 {

  margin: 0;

  color: #111827;

  font-size: 20px;

}


.confirm-modal p {

  margin:
    12px 0 0;

  color: #6b7280;

  font-size: 14px;

  line-height: 1.6;

}


.confirm-modal strong {

  color: #111827;

}


.warning-text {

  color: #dc2626 !important;

  font-size: 13px !important;

}


/* ==================================================
   Confirm Actions
================================================== */

.confirm-actions {

  display: grid;

  grid-template-columns:
    1fr
    1fr;

  gap: 10px;

  margin-top: 24px;

}


.cancel-button,
.confirm-delete-button {

  border: none;

  border-radius: 10px;

  padding: 12px;

  font-size: 15px;

  font-weight: 600;

  cursor: pointer;

}


.cancel-button {

  background: #f3f4f6;

  color: #374151;

}


.cancel-button:hover {

  background: #e5e7eb;

}


.confirm-delete-button {

  background: #dc2626;

  color: white;

}


.confirm-delete-button:hover {

  background: #b91c1c;

}


.cancel-button:disabled,
.confirm-delete-button:disabled {

  opacity: 0.5;

  cursor: not-allowed;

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

    padding:
      0 20px;

  }


  .header-inner {

    padding:
      0 20px;

  }


  .summary-grid {

    grid-template-columns:
      repeat(2, minmax(0, 1fr));

    gap: 16px;

  }


  .summary-card:last-child {

    grid-column:
      span 2;

  }


  .transaction-item {

    grid-template-columns:
      minmax(0, 1fr)
      auto;

    gap: 12px;

  }


  .transaction-actions {

    grid-column:
      1 / -1;

    justify-content: flex-end;

  }

}


/* ==================================================
   Mobile
================================================== */

@media (
  max-width: 600px
) {

  .container {

    padding:
      0 16px;

  }


  .header-inner {

    min-height: auto;

    padding:
      12px 16px;

    grid-template-columns:
      40px
      1fr
      auto;

    gap: 10px;

  }


  .header-title h1 {

    font-size: 20px;

  }


  .header-title p {

    display: none;

  }


  .add-button {

    padding:
      9px 12px;

    font-size: 13px;

  }


  .summary-grid {

    grid-template-columns: 1fr;

    gap: 12px;

  }


  .summary-card {

    padding: 18px;

  }


  .summary-value {

    font-size: 24px;

  }


  .section {

    margin-top: 24px;

  }


  .section-header {

    align-items: flex-end;

  }


  .add-small-button {

    padding:
      8px 10px;

    font-size: 12px;

  }


  .transaction-item {

    grid-template-columns:
      minmax(0, 1fr)
      auto;

    gap:
      10px;

    padding:
      14px 12px;

  }


  .transaction-main {

    min-width: 0;

    gap: 10px;

  }


  .transaction-icon {

    width: 40px;

    height: 40px;

    font-size: 19px;

  }


  .transaction-title {

    font-size: 14px;

  }


  .transaction-meta {

    font-size: 11px;

  }


  .transaction-amount {

    min-width: auto;

    font-size: 14px;

  }


  .transaction-actions {

    grid-column:
      1 / -1;

    justify-content:
      flex-end;

    padding-left: 50px;

  }


  .edit-button,
  .delete-button {

    padding:
      7px 12px;

  }


  /* ----------------------------------------------
     Modal
  ---------------------------------------------- */

  .modal-overlay {

    align-items: flex-end;

    padding: 0;

  }


  .confirm-modal {

    max-width: none;

    padding:
      24px 20px;

    border-radius:
      18px 18px 0 0;

  }

}


/* ==================================================
   Very Small Mobile
================================================== */

@media (
  max-width: 360px
) {

  .container {

    padding:
      0 12px;

  }


  .header-inner {

    padding-left: 12px;

    padding-right: 12px;

  }


  .header-title h1 {

    font-size: 18px;

  }


  .add-button {

    padding:
      8px 10px;

  }


  .summary-card {

    padding: 16px;

  }


  .summary-value {

    font-size: 22px;

  }


  .transaction-item {

    padding:
      12px;

  }


  .transaction-actions {

    padding-left: 48px;

  }


  .confirm-actions {

    gap: 8px;

  }

}

</style>