<template>
  <div class="ai-page">

    <!-- ============================= -->
    <!-- Header -->
    <!-- ============================= -->
    <header class="page-header">

      <div>
        <h1>🤖 AI 記帳助手</h1>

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


    <main class="ai-container">

      <!-- ============================= -->
      <!-- 目前帳本 -->
      <!-- ============================= -->
      <section class="ledger-card">

        <div class="ledger-icon">
          📒
        </div>

        <div>
          <div class="ledger-label">
            目前分析帳本
          </div>

          <div class="ledger-name">
            {{ currentLedger?.name || '載入中...' }}
          </div>
        </div>

      </section>


      <!-- ============================= -->
      <!-- Loading -->
      <!-- ============================= -->
      <div
        v-if="loading"
        class="loading"
      >
        正在整理帳務資料...
      </div>


      <template v-else>

        <!-- ============================= -->
        <!-- 帳務摘要 -->
        <!-- ============================= -->
        <section class="summary-card">

          <div class="section-title">
            <span>📊</span>
            <h2>帳務摘要</h2>
          </div>


          <div class="summary-grid">

            <div class="summary-item income">

              <div class="summary-label">
                總收入
              </div>

              <div class="summary-value">
                {{ formatCurrency(totalIncome) }}
              </div>

            </div>


            <div class="summary-item expense">

              <div class="summary-label">
                總支出
              </div>

              <div class="summary-value">
                {{ formatCurrency(totalExpense) }}
              </div>

            </div>


            <div
              class="summary-item balance"
              :class="{
                negative: balance < 0
              }"
            >

              <div class="summary-label">
                結餘
              </div>

              <div class="summary-value">
                {{ formatCurrency(balance) }}
              </div>

            </div>

          </div>

        </section>


        <!-- ============================= -->
        <!-- AI 分析 -->
        <!-- ============================= -->
        <section class="ai-card">

          <div class="section-title">

            <span>🤖</span>

            <h2>AI 帳務分析</h2>

          </div>


          <div class="ai-message">

            <div class="ai-avatar">
              🤖
            </div>

            <div class="ai-content">

              <div class="ai-name">
                AI 記帳助手
              </div>

              <p>
                {{ aiSummary }}
              </p>

            </div>

          </div>

        </section>


        <!-- ============================= -->
        <!-- 快速問題 -->
        <!-- ============================= -->
        <section class="question-card">

          <div class="section-title">

            <span>💬</span>

            <h2>你可以問我</h2>

          </div>


          <div class="question-list">

            <button
              v-for="question in quickQuestions"
              :key="question"
              class="question-button"
              @click="askQuestion(question)"
            >
              {{ question }}
            </button>

          </div>


          <!-- ============================= -->
          <!-- 輸入問題 -->
          <!-- ============================= -->
          <div class="question-input">

            <input
              v-model="userQuestion"
              type="text"
              placeholder="例如：我這個月花最多錢在哪裡？"
              @keyup.enter="askQuestion(userQuestion)"
            />

            <button
              @click="askQuestion(userQuestion)"
              :disabled="!userQuestion.trim()"
            >
              送出
            </button>

          </div>


          <!-- AI 分析中 -->
          <div
            v-if="loadingAI"
            class="answer-box"
          >
            <div class="answer-title">
              🤖 AI 分析中...
            </div>

            <p>
              請稍候，正在取得 AI 回答。
            </p>
          </div>


          <!-- AI 回答 -->
          <div
            v-else-if="questionAnswer"
            class="answer-box"
          >
            <div class="answer-title">
              🤖 AI 回答
            </div>

            <p>
              {{ questionAnswer }}
            </p>
          </div>

        </section>

      </template>

    </main>

  </div>
</template>


<script>
import { supabase } from '../lib/supabase'

export default {

  name: 'AIAssistantView',


  data() {

    return {

      loading: true,

      currentLedger: null,

      ledgerId: null,

      transactions: [],

      totalIncome: 0,

      totalExpense: 0,

      aiSummary:
        '正在分析你的帳務資料...',

      userQuestion: '',

      questionAnswer: '',

      loadingAI: false,

      quickQuestions: [
        '我這個月花最多錢在哪裡？',
        '我的支出主要集中在哪些類別？',
        '我目前的收入和支出狀況如何？'
      ]

    }

  },


  computed: {

    balance() {

      return (
        this.totalIncome -
        this.totalExpense
      )

    }

  },


  async mounted() {

    await this.loadAIData()

  },


  methods: {

    // =====================================================
    // 載入 AI 所需資料
    // =====================================================
    async loadAIData() {

      this.loading = true

      try {

        const {
          data: {
            user
          }
        } = await supabase.auth.getUser()


        if (!user) {

          this.$router.push('/login')

          return

        }


        // ===================================================
        // 取得目前帳本
        // ===================================================
        const queryLedgerId =
          this.$route.query.ledger_id


        const savedLedgerId =
          localStorage.getItem(
            'currentLedgerId'
          )


        const targetLedgerId =
          queryLedgerId ||
          savedLedgerId


        if (!targetLedgerId) {

          alert('請先選擇帳本')

          this.$router.push('/')

          return

        }


        // ===================================================
        // 取得帳本
        // ===================================================
        const {
          data: ledger,
          error: ledgerError
        } = await supabase
          .from('ledgers')
          .select(`
            id,
            name,
            type,
            currency
          `)
          .eq(
            'id',
            targetLedgerId
          )
          .maybeSingle()


        if (
          ledgerError ||
          !ledger
        ) {

          console.error(
            '取得帳本失敗：',
            ledgerError
          )

          alert('找不到這個帳本')

          this.$router.push('/')

          return

        }


        // ===================================================
        // 分帳帳本不使用一般 AI 報表
        // ===================================================
        if (
          ledger.type === 'split'
        ) {

          this.$router.push({
            path: '/settlement',

            query: {
              ledger_id: ledger.id
            }
          })

          return

        }


        this.currentLedger = ledger

        this.ledgerId = ledger.id


        localStorage.setItem(
          'currentLedgerId',
          ledger.id
        )


        // ===================================================
        // 取得最近 3 個月交易
        // ===================================================
        const today = new Date()

        const startDate =
          new Date(
            today.getFullYear(),
            today.getMonth() - 2,
            1
          )


        const start =
          this.toDateString(startDate)


        const end =
          this.toDateString(today)


        const {
          data: transactions,
          error: transactionError
        } = await supabase
          .from('transactions')
          .select(`
            id,
            type,
            amount,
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
            start
          )
          .lte(
            'transaction_date',
            end
          )
          .order(
            'transaction_date',
            {
              ascending: false
            }
          )


        if (transactionError) {

          throw transactionError

        }


        this.transactions =
          transactions || []


        // ===================================================
        // 計算收入
        // ===================================================
        this.totalIncome =
          this.transactions
            .filter(
              transaction =>
                transaction.type === 'income'
            )
            .reduce(
              (sum, transaction) =>
                sum +
                Number(
                  transaction.amount || 0
                ),
              0
            )


        // ===================================================
        // 計算支出
        // ===================================================
        this.totalExpense =
          this.transactions
            .filter(
              transaction =>
                transaction.type === 'expense'
            )
            .reduce(
              (sum, transaction) =>
                sum +
                Number(
                  transaction.amount || 0
                ),
              0
            )


        // ===================================================
        // 先產生 MVP AI 摘要
        // ===================================================
        this.generateAISummary()

      } catch (error) {

        console.error(
          'AI 資料載入失敗：',
          error
        )

        alert(
          'AI 助理資料載入失敗'
        )

      } finally {

        this.loading = false

      }

    },


    // =====================================================
    // 產生 AI 摘要
    // =====================================================
    generateAISummary() {

      if (
        this.transactions.length === 0
      ) {

        this.aiSummary =
          '目前沒有足夠的交易資料可以分析。先新增一些收入或支出，我就可以幫你分析帳務。'

        return

      }


      const expenseMap = {}


      this.transactions
        .filter(
          transaction =>
            transaction.type === 'expense'
        )
        .forEach(
          transaction => {

            const category =
              transaction.category?.name ||
              '其他'


            const amount =
              Number(
                transaction.amount || 0
              )


            expenseMap[category] =
              (
                expenseMap[category] || 0
              ) + amount

          }
        )


      const categories =
        Object.entries(expenseMap)
          .sort(
            (a, b) =>
              b[1] - a[1]
          )


      if (
        categories.length === 0
      ) {

        this.aiSummary =
          `最近 3 個月共有 ${this.transactions.length} 筆交易，目前沒有支出資料。`

        return

      }


      const [
        topCategory,
        topAmount
      ] = categories[0]


      const expensePercentage =
        this.totalExpense > 0
          ? (
              topAmount /
              this.totalExpense
            ) * 100
          : 0


      this.aiSummary =
        `最近 3 個月共有 ${this.transactions.length} 筆交易。總收入為 ${this.formatCurrency(this.totalIncome)}，總支出為 ${this.formatCurrency(this.totalExpense)}，目前結餘 ${this.formatCurrency(this.balance)}。支出主要集中在「${topCategory}」，共 ${this.formatCurrency(topAmount)}，約占總支出的 ${expensePercentage.toFixed(1)}%。`

    },


    // =====================================================
    // 問 AI
    // =====================================================
    async askQuestion(question) {

      const text = question?.trim()

      if (!text) {
        return
      }

      this.userQuestion = text
      this.loadingAI = true
      this.questionAnswer = ''

      try {

        const response = await fetch(
          'https://ai-shared-ledger.onrender.com/api/ai/ask',
          {
            method: 'POST',

            headers: {
              'Content-Type': 'application/json'
            },

            body: JSON.stringify({
              question: text,
              ledger_id: this.ledgerId
            })
          }
        )

        const data = await response.json()

        if (!response.ok) {

          throw new Error(
            data.detail || 'AI API 呼叫失敗'
          )

        }

        this.questionAnswer =
          data.answer

      } catch (error) {

        console.error(
          'AI API Error:',
          error
        )

        this.questionAnswer =
          '目前無法取得 AI 回答，請確認 Python AI Backend 是否正在執行。'

      } finally {

        this.loadingAI = false

      }

    },


    // =====================================================
    // 日期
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
    // 金額
    // =====================================================
    formatCurrency(amount) {

      const currency =
        this.currentLedger?.currency ||
        'TWD'


      const symbols = {

        TWD: 'NT$',

        JPY: '¥',

        USD: '$',

        EUR: '€',

        KRW: '₩',

        GBP: '£'

      }


      const symbol =
        symbols[currency] ||
        currency + ' '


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
   整體
========================================================= */

.ai-page {

  min-height: 100vh;

  background: #f6f7f9;

  padding: 24px;

  box-sizing: border-box;

}


/* =========================================================
   Header
========================================================= */

.page-header {

  max-width: 900px;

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
   Container
========================================================= */

.ai-container {

  max-width: 900px;

  margin: 0 auto;

}


/* =========================================================
   Ledger
========================================================= */

.ledger-card {

  display: flex;

  align-items: center;

  gap: 14px;

  background: white;

  padding: 18px;

  border-radius: 14px;

  margin-bottom: 20px;

  box-shadow:
    0 1px 4px
    rgba(0, 0, 0, 0.06);

}


.ledger-icon {

  font-size: 30px;

}


.ledger-label {

  font-size: 13px;

  color: #9ca3af;

}


.ledger-name {

  margin-top: 4px;

  font-weight: 700;

  color: #111827;

}


/* =========================================================
   Summary
========================================================= */

.summary-card,
.ai-card,
.question-card {

  background: white;

  padding: 22px;

  border-radius: 14px;

  margin-bottom: 20px;

  box-shadow:
    0 1px 4px
    rgba(0, 0, 0, 0.06);

}


.section-title {

  display: flex;

  align-items: center;

  gap: 8px;

  margin-bottom: 18px;

}


.section-title h2 {

  margin: 0;

  font-size: 19px;

  color: #111827;

}


.summary-grid {

  display: grid;

  grid-template-columns:
    repeat(3, 1fr);

  gap: 12px;

}


.summary-item {

  padding: 16px;

  border-radius: 10px;

  background: #f9fafb;

}


.summary-label {

  font-size: 13px;

  color: #6b7280;

}


.summary-value {

  margin-top: 8px;

  font-size: 22px;

  font-weight: 700;

  color: #111827;

}


.summary-item.income
.summary-value {

  color: #16a34a;

}


.summary-item.expense
.summary-value {

  color: #dc2626;

}


.summary-item.balance.negative
.summary-value {

  color: #dc2626;

}


/* =========================================================
   AI
========================================================= */

.ai-message {

  display: flex;

  gap: 14px;

}


.ai-avatar {

  width: 42px;

  height: 42px;

  display: flex;

  align-items: center;

  justify-content: center;

  background: #f3f4f6;

  border-radius: 50%;

  flex-shrink: 0;

}


.ai-content {

  flex: 1;

}


.ai-name {

  font-weight: 700;

  color: #111827;

  margin-bottom: 6px;

}


.ai-content p {

  margin: 0;

  line-height: 1.7;

  color: #374151;

}


/* =========================================================
   Questions
========================================================= */

.question-list {

  display: flex;

  flex-wrap: wrap;

  gap: 10px;

  margin-bottom: 16px;

}


.question-button {

  border: none;

  background: #f3f4f6;

  color: #374151;

  padding: 10px 14px;

  border-radius: 10px;

  cursor: pointer;

}


.question-button:hover {

  background: #e5e7eb;

}


.question-input {

  display: flex;

  gap: 10px;

}


.question-input input {

  flex: 1;

  min-width: 0;

  border: 1px solid #d1d5db;

  border-radius: 10px;

  padding: 11px 13px;

  font-size: 14px;

  outline: none;

  box-sizing: border-box;

}


.question-input input:focus {

  border-color: #9ca3af;

}


.question-input button {

  border: none;

  background: #111827;

  color: white;

  padding: 0 18px;

  border-radius: 10px;

  cursor: pointer;

}


.question-input button:disabled {

  opacity: 0.4;

  cursor: not-allowed;

}


/* =========================================================
   Answer
========================================================= */

.answer-box {

  margin-top: 16px;

  padding: 16px;

  background: #f9fafb;

  border-radius: 10px;

}


.answer-title {

  font-weight: 700;

  color: #111827;

  margin-bottom: 6px;

}


.answer-box p {

  margin: 0;

  line-height: 1.7;

  color: #374151;

}


/* =========================================================
   Loading
========================================================= */

.loading {

  padding: 50px;

  text-align: center;

  color: #6b7280;

}


/* =========================================================
   Mobile
========================================================= */

@media (max-width: 600px) {

  .ai-page {

    padding: 16px;

  }


  .page-header {

    align-items: flex-start;

  }


  .page-header h1 {

    font-size: 24px;

  }


  .summary-grid {

    grid-template-columns: 1fr;

  }


  .summary-card,
  .ai-card,
  .question-card {

    padding: 18px;

  }


  .question-list {

    flex-direction: column;

  }


  .question-button {

    width: 100%;

    text-align: left;

  }


  .question-input {

    flex-direction: column;

  }


  .question-input button {

    padding: 11px;

  }

}

</style>