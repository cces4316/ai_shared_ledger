<template>
  <div class="report-page">

    <!-- ============================= -->
    <!-- 頁面標題 -->
    <!-- ============================= -->
    <header class="page-header">

      <div>
        <h1>📊 報表</h1>

        <p v-if="currentLedger">
          {{ currentLedger.name }}
        </p>
      </div>

      <button
        class="back-button"
        @click="goHome"
      >
        ← 回首頁
      </button>

    </header>


    <!-- ============================= -->
    <!-- 期間選擇 -->
    <!-- ============================= -->
    <section class="period-section">

      <div class="period-buttons">

        <button
          :class="{
            active: selectedPeriod === 'thisMonth'
          }"
          @click="changePeriod('thisMonth')"
        >
          本月
        </button>

        <button
          :class="{
            active: selectedPeriod === 'lastMonth'
          }"
          @click="changePeriod('lastMonth')"
        >
          上月
        </button>

        <button
          :class="{
            active: selectedPeriod === 'threeMonths'
          }"
          @click="changePeriod('threeMonths')"
        >
          最近 3 個月
        </button>

      </div>


      <div class="date-range">
        {{ formatDate(startDate) }}
        <span>～</span>
        {{ formatDate(endDate) }}
      </div>

    </section>


    <!-- ============================= -->
    <!-- Loading -->
    <!-- ============================= -->
    <div
      v-if="loading"
      class="loading"
    >
      正在載入報表...
    </div>


    <template v-else>

      <!-- ============================= -->
      <!-- 收支摘要 -->
      <!-- ============================= -->
      <section class="summary-grid">

        <!-- 總收入 -->
        <div class="summary-card income">

          <div class="summary-label">
            💰 總收入
          </div>

          <div class="summary-value">
            {{ formatCurrency(totalIncome) }}
          </div>

        </div>


        <!-- 總支出 -->
        <div class="summary-card expense">

          <div class="summary-label">
            💸 總支出
          </div>

          <div class="summary-value">
            {{ formatCurrency(totalExpense) }}
          </div>

        </div>


        <!-- 結餘 -->
        <div
          class="summary-card balance"
          :class="{
            negative: balance < 0
          }"
        >

          <div class="summary-label">
            💵 結餘
          </div>

          <div class="summary-value">
            {{ formatCurrency(balance) }}
          </div>

        </div>

      </section>


      <!-- ============================= -->
      <!-- 每月收支 -->
      <!-- ============================= -->
      <section class="report-card">

        <div class="section-header">

          <h2>📈 每月收支</h2>

        </div>


        <div
          v-if="monthlySummary.length === 0"
          class="empty-state"
        >
          目前沒有資料
        </div>


        <div
          v-else
          class="monthly-list"
        >

          <div
            v-for="month in monthlySummary"
            :key="month.month"
            class="monthly-item"
          >

            <div class="month-title">
              {{ formatMonth(month.month) }}
            </div>


            <!-- 收入 -->
            <div class="month-row">

              <span class="month-label income-label">
                收入
              </span>


              <div class="month-bar">

                <div
                  class="month-bar-fill income-bar"
                  :style="{
                    width:
                      getBarWidth(
                        month.income,
                        monthlyMax
                      ) + '%'
                  }"
                ></div>

              </div>


              <span class="month-amount">
                {{ formatCurrency(month.income) }}
              </span>

            </div>


            <!-- 支出 -->
            <div class="month-row">

              <span class="month-label expense-label">
                支出
              </span>


              <div class="month-bar">

                <div
                  class="month-bar-fill expense-bar"
                  :style="{
                    width:
                      getBarWidth(
                        month.expense,
                        monthlyMax
                      ) + '%'
                  }"
                ></div>

              </div>


              <span class="month-amount">
                {{ formatCurrency(month.expense) }}
              </span>

            </div>

          </div>

        </div>

      </section>


      <!-- ============================= -->
      <!-- 收入分類 -->
      <!-- ============================= -->
      <section class="report-card">

        <div class="section-header">

          <h2>💰 收入分類</h2>

          <span>
            {{ incomeTransactions.length }} 筆
          </span>

        </div>


        <div
          v-if="incomeCategorySummary.length === 0"
          class="empty-state"
        >
          目前沒有收入資料
        </div>


        <div
          v-else
          class="category-list"
        >

          <div
            v-for="item in incomeCategorySummary"
            :key="item.name"
            class="category-item"
          >

            <div class="category-top">

              <div class="category-name">

                <span class="category-dot income-dot"></span>

                {{ item.name }}

              </div>


              <div class="category-amount">
                {{ formatCurrency(item.amount) }}
              </div>

            </div>


            <div class="category-bar">

              <div
                class="category-bar-fill income-fill"
                :style="{
                  width: item.percentage + '%'
                }"
              ></div>

            </div>


            <div class="category-bottom">
              {{ item.percentage.toFixed(1) }}%
            </div>

          </div>

        </div>

      </section>


      <!-- ============================= -->
      <!-- 支出分類 -->
      <!-- ============================= -->
      <section class="report-card">

        <div class="section-header">

          <h2>💸 支出分類</h2>

          <span>
            {{ expenseTransactions.length }} 筆
          </span>

        </div>


        <div
          v-if="categorySummary.length === 0"
          class="empty-state"
        >
          目前沒有支出資料
        </div>


        <div
          v-else
          class="category-list"
        >

          <div
            v-for="item in categorySummary"
            :key="item.name"
            class="category-item"
          >

            <div class="category-top">

              <div class="category-name">

                <span class="category-dot expense-dot"></span>

                {{ item.name }}

              </div>


              <div class="category-amount">
                {{ formatCurrency(item.amount) }}
              </div>

            </div>


            <div class="category-bar">

              <div
                class="category-bar-fill expense-fill"
                :style="{
                  width: item.percentage + '%'
                }"
              ></div>

            </div>


            <div class="category-bottom">
              {{ item.percentage.toFixed(1) }}%
            </div>

          </div>

        </div>

      </section>


      <!-- ============================= -->
      <!-- 期間內交易 -->
      <!-- ============================= -->
      <section class="report-card">

        <div class="section-header">

          <h2>🧾 期間內交易</h2>

          <span>
            {{ transactions.length }} 筆
          </span>

        </div>


        <div
          v-if="transactions.length === 0"
          class="empty-state"
        >
          此期間沒有交易
        </div>


        <div
          v-else
          class="transaction-list"
        >

          <div
            v-for="transaction in transactions"
            :key="transaction.id"
            class="transaction-item"
          >

            <div class="transaction-info">

              <div class="transaction-title">
                {{ transaction.title }}
              </div>

              <div class="transaction-meta">

                {{ transaction.transaction_date }}

                ·

                {{ transaction.category?.name || '其他' }}

              </div>

            </div>


            <div
              class="transaction-amount"
              :class="transaction.type"
            >

              {{ transaction.type === 'income' ? '+' : '-' }}

              {{ formatCurrency(
                transaction.amount,
                transaction.currency
              ) }}

            </div>

          </div>

        </div>

      </section>

    </template>

  </div>
</template>


<script>
import { supabase } from '../lib/supabase'

export default {

  name: 'ReportView',


  data() {

    return {

      loading: true,

      // ================================
      // 帳本
      // ================================
      currentLedger: null,

      ledgerId: null,

      // 帳本基準幣別
      ledgerCurrency: 'TWD',


      // ================================
      // 報表期間
      // ================================
      selectedPeriod: 'thisMonth',

      startDate: '',

      endDate: '',


      // ================================
      // 交易
      // ================================
      transactions: [],


      // ================================
      // 總收入 / 總支出
      // ================================
      totalIncome: 0,

      totalExpense: 0,


      // ================================
      // 分類統計
      // ================================
      categorySummary: [],

      incomeCategorySummary: [],


      // ================================
      // 每月統計
      // ================================
      monthlySummary: []

    }

  },


  computed: {

    // ================================
    // 結餘
    // ================================
    balance() {

      return (
        this.totalIncome -
        this.totalExpense
      )

    },


    // ================================
    // 支出交易
    // ================================
    expenseTransactions() {

      return this.transactions.filter(
        transaction =>
          transaction.type === 'expense'
      )

    },


    // ================================
    // 收入交易
    // ================================
    incomeTransactions() {

      return this.transactions.filter(
        transaction =>
          transaction.type === 'income'
      )

    },


    // ================================
    // 每月長條圖最大值
    // ================================
    monthlyMax() {

      if (
        this.monthlySummary.length === 0
      ) {

        return 0

      }


      return Math.max(
        ...this.monthlySummary.flatMap(
          month => [
            month.income,
            month.expense
          ]
        )
      )

    }

  },


  async mounted() {

    await this.loadReport()

  },


  methods: {

    // =====================================================
    // 取得目前帳本
    // =====================================================
    async loadLedger() {

      const {
        data: {
          user
        }
      } = await supabase.auth.getUser()


      if (!user) {

        this.$router.push('/login')

        return false

      }


      // ===================================================
      // 優先使用網址上的 ledger_id
      // ===================================================
      const queryLedgerId =
        this.$route.query.ledger_id


      // ===================================================
      // 如果網址有 ledger_id
      // ===================================================
      if (queryLedgerId) {

        const {
          data,
          error
        } = await supabase
          .from('ledgers')
          .select(
            'id, name, type, currency, base_currency'
          )
          .eq(
            'id',
            queryLedgerId
          )
          .maybeSingle()


        if (!error && data) {

          this.currentLedger = data

          this.ledgerId = data.id

          this.ledgerCurrency =
            (
              data.base_currency ||
              data.currency ||
              'TWD'
            ).toUpperCase()

          localStorage.setItem(
            'currentLedgerId',
            data.id
          )

          return true

        }

      }


      // ===================================================
      // 沒有 query 時，使用目前選擇的帳本
      // ===================================================
      const savedLedgerId =
        localStorage.getItem(
          'currentLedgerId'
        )


      if (savedLedgerId) {

        const {
          data,
          error
        } = await supabase
          .from('ledgers')
          .select(
            'id, name, type, currency, base_currency'
          )
          .eq(
            'id',
            savedLedgerId
          )
          .eq(
            'owner_id',
            user.id
          )
          .maybeSingle()


        if (!error && data) {

          this.currentLedger = data

          this.ledgerId = data.id

          this.ledgerCurrency =
            (
              data.base_currency ||
              data.currency ||
              'TWD'
            ).toUpperCase()

          return true

        }

      }


      // ===================================================
      // 如果沒有目前帳本
      // 就取得使用者第一本帳本
      // ===================================================
      const {
        data,
        error
      } = await supabase
        .from('ledgers')
        .select(
          'id, name, type, currency, base_currency'
        )
        .eq(
          'owner_id',
          user.id
        )
        .order(
          'created_at',
          {
            ascending: true
          }
        )
        .limit(1)
        .maybeSingle()


      if (error) {

        console.error(
          '取得帳本失敗：',
          error
        )

        alert('無法取得帳本')

        return false

      }


      if (!data) {

        alert('目前沒有可用的帳本')

        this.$router.push('/')

        return false

      }


      this.currentLedger = data

      this.ledgerId = data.id

      this.ledgerCurrency =
        (
          data.base_currency ||
          data.currency ||
          'TWD'
        ).toUpperCase()


      localStorage.setItem(
        'currentLedgerId',
        data.id
      )


      return true

    },


    // =====================================================
    // 載入報表
    // =====================================================
    async loadReport() {

      this.loading = true


      try {

        const success =
          await this.loadLedger()


        if (!success) {
          return
        }


        // =================================================
        // 分帳帳本不使用報表
        // 直接前往結算
        // =================================================
        if (
          this.currentLedger.type === 'split'
        ) {

          this.$router.push({
            path: '/settlement',

            query: {
              ledger_id: this.ledgerId
            }
          })

          return

        }


        // =================================================
        // 個人 / 家庭帳本
        // =================================================
        this.setPeriod(
          this.selectedPeriod
        )


        await this.loadTransactions()


        this.calculateSummary()

        this.calculateCategorySummary()

        this.calculateMonthlySummary()

      } catch (error) {

        console.error(
          '載入報表失敗：',
          error
        )

        alert(
          '報表載入失敗，請稍後再試'
        )

      } finally {

        this.loading = false

      }

    },


    // =====================================================
    // 切換報表期間
    // =====================================================
    async changePeriod(period) {

      this.selectedPeriod = period

      this.setPeriod(period)

      await this.loadReportData()

    },


    // =====================================================
    // 設定日期區間
    // =====================================================
    setPeriod(period) {

      const today = new Date()

      let start

      let end


      // ---------------------------------------------------
      // 本月
      // ---------------------------------------------------
      if (
        period === 'thisMonth'
      ) {

        start = new Date(
          today.getFullYear(),
          today.getMonth(),
          1
        )


        end = new Date(
          today.getFullYear(),
          today.getMonth() + 1,
          0
        )

      }


      // ---------------------------------------------------
      // 上月
      // ---------------------------------------------------
      else if (
        period === 'lastMonth'
      ) {

        start = new Date(
          today.getFullYear(),
          today.getMonth() - 1,
          1
        )


        end = new Date(
          today.getFullYear(),
          today.getMonth(),
          0
        )

      }


      // ---------------------------------------------------
      // 最近 3 個月
      // ---------------------------------------------------
      else {

        start = new Date(
          today.getFullYear(),
          today.getMonth() - 2,
          1
        )


        end = new Date(
          today.getFullYear(),
          today.getMonth() + 1,
          0
        )

      }


      this.startDate =
        this.toDateString(start)


      this.endDate =
        this.toDateString(end)

    },


    // =====================================================
    // 從 Supabase 取得交易
    // =====================================================
    async loadTransactions() {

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
          category:categories (
            id,
            name
          )
        `)
        .eq(
          'ledger_id',
          this.ledgerId
        )
        .gte(
          'transaction_date',
          this.startDate
        )
        .lte(
          'transaction_date',
          this.endDate
        )
        .order(
          'transaction_date',
          {
            ascending: false
          }
        )


      if (error) {

        console.error(
          '取得交易失敗：',
          error
        )

        throw error

      }


      this.transactions =
        data || []

    },


    // =====================================================
    // 重新載入報表資料
    // =====================================================
    async loadReportData() {

      this.loading = true


      try {

        await this.loadTransactions()


        this.calculateSummary()

        this.calculateCategorySummary()

        this.calculateMonthlySummary()

      } catch (error) {

        console.error(
          error
        )

        alert(
          '報表載入失敗'
        )

      } finally {

        this.loading = false

      }

    },


    // =====================================================
    // 取得報表統計用金額
    // =====================================================
    getBaseAmount(transaction) {

      return Number(
        transaction.base_amount ??
        transaction.amount ??
        0
      )

    },


    // =====================================================
    // 計算總收入 / 總支出
    // =====================================================
    calculateSummary() {

      this.totalIncome =
        this.transactions
          .filter(
            transaction =>
              transaction.type === 'income'
          )
          .reduce(
            (sum, transaction) =>
              sum +
              this.getBaseAmount(transaction),
            0
          )


      this.totalExpense =
        this.transactions
          .filter(
            transaction =>
              transaction.type === 'expense'
          )
          .reduce(
            (sum, transaction) =>
              sum +
              this.getBaseAmount(transaction),
            0
          )

    },


    // =====================================================
    // 計算收入 / 支出分類
    // =====================================================
    calculateCategorySummary() {

      const expenseMap = {}

      const incomeMap = {}


      // ---------------------------------------------------
      // 將交易依收入 / 支出分類
      // ---------------------------------------------------
      this.transactions.forEach(
        transaction => {

          const name =
            transaction.category?.name ||
            '其他'


          const amount =
            this.getBaseAmount(
              transaction
            )


          // -----------------------------
          // 支出
          // -----------------------------
          if (
            transaction.type === 'expense'
          ) {

            if (
              !expenseMap[name]
            ) {

              expenseMap[name] = 0

            }


            expenseMap[name] += amount

          }


          // -----------------------------
          // 收入
          // -----------------------------
          else if (
            transaction.type === 'income'
          ) {

            if (
              !incomeMap[name]
            ) {

              incomeMap[name] = 0

            }


            incomeMap[name] += amount

          }

        }
      )


      // ---------------------------------------------------
      // 支出分類
      // ---------------------------------------------------
      this.categorySummary =
        this.createCategorySummary(
          expenseMap,
          this.totalExpense
        )


      // ---------------------------------------------------
      // 收入分類
      // ---------------------------------------------------
      this.incomeCategorySummary =
        this.createCategorySummary(
          incomeMap,
          this.totalIncome
        )

    },


    // =====================================================
    // 建立分類統計
    // =====================================================
    createCategorySummary(
      map,
      total
    ) {

      return Object.entries(map)
        .map(
          ([name, amount]) => ({

            name,

            amount,

            percentage:
              total > 0
                ? (
                    amount /
                    total
                  ) * 100
                : 0

          })
        )
        .sort(
          (a, b) =>
            b.amount - a.amount
        )

    },


    // =====================================================
    // 計算每月收支
    // =====================================================
    calculateMonthlySummary() {

      const monthMap = {}


      this.transactions.forEach(
        transaction => {

          const month =
            transaction.transaction_date
              .substring(0, 7)


          if (!monthMap[month]) {

            monthMap[month] = {

              month,

              income: 0,

              expense: 0

            }

          }


          const amount =
            this.getBaseAmount(
              transaction
            )


          if (
            transaction.type === 'income'
          ) {

            monthMap[month].income +=
              amount

          } else {

            monthMap[month].expense +=
              amount

          }

        }
      )


      this.monthlySummary =
        Object.values(monthMap)
          .sort(
            (a, b) =>
              a.month.localeCompare(
                b.month
              )
          )

    },


    // =====================================================
    // 日期轉 YYYY-MM-DD
    // =====================================================
    toDateString(date) {

      const year =
        date.getFullYear()


      const month =
        String(
          date.getMonth() + 1
        ).padStart(2, '0')


      const day =
        String(
          date.getDate()
        ).padStart(2, '0')


      return `${year}-${month}-${day}`

    },


    // =====================================================
    // 日期顯示
    // =====================================================
    formatDate(date) {

      if (!date) {
        return ''
      }


      const parts =
        date.split('-')


      return `${parts[0]}/${parts[1]}/${parts[2]}`

    },


    // =====================================================
    // 月份顯示
    // =====================================================
    formatMonth(month) {

      const parts =
        month.split('-')


      return `${parts[0]} 年 ${Number(parts[1])} 月`

    },


    // =====================================================
    // 金額格式
    // =====================================================
    formatCurrency(
      amount,
      currency = null
    ) {

      const code =
        (
          currency ||
          this.ledgerCurrency ||
          'TWD'
        ).toUpperCase()


      const symbols = {

        TWD: 'NT$',

        JPY: '¥',

        USD: '$',

        EUR: '€',

        KRW: '₩',

        GBP: '£'

      }


      const symbol =
        symbols[code] ||
        code + ' '


      return (
        symbol +
        Number(amount || 0)
          .toLocaleString(
            'en-US',
            {
              maximumFractionDigits: 2
            }
          )
      )

    },


    // =====================================================
    // 長條圖寬度
    // =====================================================
    getBarWidth(
      value,
      max
    ) {

      if (
        !max ||
        value <= 0
      ) {

        return 0

      }


      return Math.max(
        4,
        (value / max) * 100
      )

    },


    // =====================================================
    // 回首頁
    // =====================================================
    goHome() {

      this.$router.push('/')

    }

  }

}
</script>


<style scoped>

/* =========================================================
   整體頁面
========================================================= */

.report-page {

  min-height: 100vh;

  background: #f6f7f9;

  padding: 24px;

  box-sizing: border-box;

}


/* =========================================================
   Header
========================================================= */

.page-header {

  max-width: 1200px;

  margin: 0 auto 24px;

  display: flex;

  justify-content: space-between;

  align-items: center;

}


.page-header h1 {

  margin: 0;

  font-size: 28px;

  color: #111827;

}


.page-header p {

  margin: 6px 0 0;

  color: #6b7280;

}


.back-button {

  border: none;

  background: white;

  color: #374151;

  padding: 10px 16px;

  border-radius: 10px;

  cursor: pointer;

  box-shadow:
    0 1px 4px
    rgba(0, 0, 0, 0.08);

}


.back-button:hover {

  background: #f3f4f6;

}


/* =========================================================
   期間選擇
========================================================= */

.period-section {

  max-width: 1200px;

  margin: 0 auto 20px;

  background: white;

  padding: 16px;

  border-radius: 14px;

  display: flex;

  justify-content: space-between;

  align-items: center;

  gap: 16px;

  box-shadow:
    0 1px 4px
    rgba(0, 0, 0, 0.06);

}


.period-buttons {

  display: flex;

  gap: 8px;

}


.period-buttons button {

  border: none;

  background: #f3f4f6;

  color: #374151;

  padding: 9px 16px;

  border-radius: 9px;

  cursor: pointer;

}


.period-buttons button.active {

  background: #111827;

  color: white;

}


.date-range {

  color: #6b7280;

  font-size: 14px;

}


/* =========================================================
   Loading
========================================================= */

.loading {

  max-width: 1200px;

  margin: 40px auto;

  text-align: center;

  color: #6b7280;

}


/* =========================================================
   Summary
========================================================= */

.summary-grid {

  max-width: 1200px;

  margin: 0 auto 20px;

  display: grid;

  grid-template-columns:
    repeat(3, 1fr);

  gap: 16px;

}


.summary-card {

  background: white;

  padding: 22px;

  border-radius: 14px;

  box-shadow:
    0 1px 4px
    rgba(0, 0, 0, 0.06);

}


.summary-label {

  font-size: 14px;

  color: #6b7280;

}


.summary-value {
  margin-top: 10px;
  font-size: 28px;
  font-weight: 700;
  color: #111827;
}

/* 收入：藍色 */
.summary-card.income .summary-value {
  color: #2563eb;
}

/* 支出：紅色 */
.summary-card.expense .summary-value {
  color: #dc2626;
}

/* 結餘：預設深色 */
.summary-card.balance .summary-value {
  color: #111827;
}

/* 結餘為負數：紅色 */
.summary-card.balance.negative
.summary-value {
  color: #dc2626;
}


/* =========================================================
   Report Card
========================================================= */

.report-card {

  max-width: 1200px;

  margin: 0 auto 20px;

  background: white;

  padding: 22px;

  border-radius: 14px;

  box-shadow:
    0 1px 4px
    rgba(0, 0, 0, 0.06);

}


.section-header {

  display: flex;

  justify-content: space-between;

  align-items: center;

  margin-bottom: 18px;

}


.section-header h2 {

  margin: 0;

  font-size: 19px;

  color: #111827;

}


.section-header span {

  color: #6b7280;

  font-size: 14px;

}


/* =========================================================
   Category
========================================================= */

.category-item {

  margin-bottom: 18px;

}


.category-item:last-child {

  margin-bottom: 0;

}


.category-top {

  display: flex;

  justify-content: space-between;

  align-items: center;

  margin-bottom: 7px;

}


.category-name {

  display: flex;

  align-items: center;

  gap: 8px;

  color: #374151;

}


.category-dot {

  width: 9px;

  height: 9px;

  border-radius: 50%;

}


.income-dot {

  background: #2563eb;

}


.expense-dot {

  background: #dc2626;

}


.category-amount {

  font-weight: 600;

  color: #111827;

}


.category-bar {

  width: 100%;

  height: 8px;

  background: #f3f4f6;

  border-radius: 999px;

  overflow: hidden;

}


.category-bar-fill {

  height: 100%;

  border-radius: 999px;

  transition:
    width 0.3s ease;

}


.income-fill {

  background: #2563eb;

}


.expense-fill {

  background: #dc2626;

}


.category-bottom {

  text-align: right;

  font-size: 12px;

  color: #9ca3af;

  margin-top: 4px;

}


/* =========================================================
   Monthly
========================================================= */

.monthly-item {

  padding: 16px 0;

  border-bottom:
    1px solid #f0f0f0;

}


.monthly-item:last-child {

  border-bottom: none;

}


.month-title {

  font-weight: 600;

  margin-bottom: 12px;

  color: #374151;

}


.month-row {

  display: grid;

  grid-template-columns:
    40px 1fr 130px;

  align-items: center;

  gap: 10px;

  margin-bottom: 8px;

}


.month-row:last-child {

  margin-bottom: 0;

}


.month-label {

  font-size: 12px;

}


.income-label {

  color: #2563eb;

}


.expense-label {

  color: #dc2626;

}


.month-bar {

  height: 8px;

  background: #f3f4f6;

  border-radius: 999px;

  overflow: hidden;

}


.month-bar-fill {

  height: 100%;

  border-radius: 999px;

  transition:
    width 0.3s ease;

}


.income-bar {

  background: #2563eb;

}


.expense-bar {

  background: #dc2626;

}


.month-amount {

  text-align: right;

  font-size: 13px;

  color: #374151;

}


/* =========================================================
   Transactions
========================================================= */

.transaction-item {

  display: flex;

  justify-content: space-between;

  align-items: center;

  gap: 20px;

  padding: 14px 0;

  border-bottom:
    1px solid #f0f0f0;

}


.transaction-item:last-child {

  border-bottom: none;

}


.transaction-title {

  font-weight: 600;

  color: #374151;

}


.transaction-meta {

  margin-top: 4px;

  font-size: 13px;

  color: #9ca3af;

}


.transaction-amount {

  white-space: nowrap;

  font-weight: 600;

}


.transaction-amount.income {

  color: #2563eb;

}


.transaction-amount.expense {

  color: #dc2626;

}


/* =========================================================
   Empty
========================================================= */

.empty-state {

  padding: 30px;

  text-align: center;

  color: #9ca3af;

}


/* =========================================================
   Tablet
========================================================= */

@media (max-width: 1024px) {

  .summary-grid {

    grid-template-columns:
      repeat(2, 1fr);

  }

}


/* =========================================================
   Mobile
========================================================= */

@media (max-width: 600px) {

  .report-page {

    padding: 16px;

  }


  .page-header {

    align-items: flex-start;

  }


  .page-header h1 {

    font-size: 24px;

  }


  .period-section {

    flex-direction: column;

    align-items: stretch;

  }


  .period-buttons {

    width: 100%;

  }


  .period-buttons button {

    flex: 1;

    padding:
      9px 6px;

    font-size: 13px;

  }


  .date-range {

    text-align: center;

  }


  .summary-grid {

    grid-template-columns: 1fr;

    gap: 10px;

  }


  .summary-card {

    padding: 18px;

  }


  .summary-value {

    font-size: 24px;

  }


  .report-card {

    padding: 18px;

  }


  .month-row {

    grid-template-columns:
      40px 1fr;

    gap: 8px;

  }


  .month-amount {

    grid-column: 2;

    text-align: right;

    font-size: 12px;

  }


  .transaction-item {

    align-items: flex-start;

  }


  .transaction-amount {

    font-size: 14px;

  }

}

</style>