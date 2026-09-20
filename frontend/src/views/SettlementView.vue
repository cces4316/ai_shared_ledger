<template>
  <div class="settlement-page">
    <div class="page-header">
      <button class="back-button" @click="$router.back()">
        ←
      </button>

      <div>
        <div class="page-title">💸 結算</div>

        <div v-if="ledger" class="ledger-name">
          {{ ledger.name }}
        </div>
      </div>
    </div>

    <!-- 載入中 -->
    <div v-if="isLoading" class="state-message">
      正在載入結算資料...
    </div>

    <!-- 錯誤 -->
    <div v-else-if="errorMessage" class="state-message error">
      {{ errorMessage }}
    </div>

    <!-- 結算內容 -->
    <div v-else-if="ledger" class="settlement-content">

      <!-- 帳本資訊 -->
      <section class="summary-card">
        <div class="summary-label">目前帳本</div>

        <div class="summary-name">
          {{ ledger.name }}
        </div>

        <div class="summary-type">
          👥 分帳帳本
        </div>
      </section>

      <!-- 成員結算 -->
      <section class="card">
        <h2>成員結算</h2>

        <div
          v-for="member in members"
          :key="member.id"
          class="member-row"
        >
          <div class="member-info">
            <div class="member-name">
              {{ member.display_name || member.email || '未命名成員' }}
            </div>
          </div>

          <div class="member-amounts">
            <div>
              <span>已支付</span>
              <strong>
                {{ formatMoney(member.paid) }}
              </strong>
            </div>

            <div>
              <span>應負擔</span>
              <strong>
                {{ formatMoney(member.owed) }}
              </strong>
            </div>

            <div>
              <span>淨額</span>

              <strong
                :class="{
                  positive: member.balance > 0,
                  negative: member.balance < 0,
                  zero: member.balance === 0
                }"
              >
                {{ formatMoney(member.balance) }}
              </strong>
            </div>
          </div>
        </div>
      </section>

      <!-- 結算結果 -->
      <section class="card">
        <h2>結算結果</h2>

        <div v-if="settlements.length === 0" class="empty-message">
          目前沒有需要結算的款項。
        </div>

        <div
          v-for="item in settlements"
          :key="`${item.from.id}-${item.to.id}`"
          class="settlement-row"
        >
          <div class="settlement-person">
            {{ getMemberName(item.from) }}
          </div>

          <div class="settlement-arrow">
            →
          </div>

          <div class="settlement-person">
            {{ getMemberName(item.to) }}
          </div>

          <div class="settlement-amount">
            {{ formatMoney(item.amount) }}
          </div>
        </div>
      </section>

    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { supabase } from '../lib/supabase'

const isLoading = ref(true)
const errorMessage = ref('')

const ledger = ref(null)
const members = ref([])
const settlements = ref([])

onMounted(() => {
  loadSettlement()
})

async function loadSettlement() {
  try {
    isLoading.value = true
    errorMessage.value = ''

    // 取得目前登入者
    const {
      data: { user },
      error: userError
    } = await supabase.auth.getUser()

    if (userError) {
      throw userError
    }

    if (!user) {
      throw new Error('請先登入')
    }

    // ⭐ 使用 HomeView 目前選擇的帳本
    const currentLedgerId =
      localStorage.getItem('currentLedgerId')

    if (!currentLedgerId) {
      throw new Error('目前沒有選擇帳本')
    }

    // 取得目前帳本
    const {
      data: currentLedger,
      error: ledgerError
    } = await supabase
      .from('ledgers')
      .select(`
        id,
        name,
        type,
        currency,
        owner_id
      `)
      .eq('id', currentLedgerId)
      .maybeSingle()

    if (ledgerError) {
      throw ledgerError
    }

    if (!currentLedger) {
      localStorage.removeItem('currentLedgerId')
      localStorage.removeItem('currentLedgerName')

      throw new Error('目前選擇的帳本不存在')
    }

    // ⭐ 只有分帳帳本可以結算
    if (currentLedger.type !== 'split') {
      throw new Error('只有分帳帳本可以使用結算功能')
    }

    ledger.value = currentLedger

    // 取得帳本成員
    const {
      data: memberData,
      error: memberError
    } = await supabase
      .from('ledger_members')
      .select(`
        id,
        user_id,
        email,
        display_name,
        role
      `)
      .eq('ledger_id', currentLedger.id)

    if (memberError) {
      throw memberError
    }

    members.value = (memberData || []).map(member => ({
      ...member,
      paid: 0,
      owed: 0,
      balance: 0
    }))

    // 取得分帳帳本的支出
    const {
      data: transactions,
      error: transactionError
    } = await supabase
      .from('transactions')
      .select(`
        id,
        amount,
        title,
        transaction_date
      `)
      .eq('ledger_id', currentLedger.id)
      .eq('type', 'expense')

    if (transactionError) {
      throw transactionError
    }

    if (!transactions || transactions.length === 0) {
      calculateBalances([])
      return
    }

    // 取得所有分帳資料
    const transactionIds =
      transactions.map(transaction => transaction.id)

    const {
      data: splitData,
      error: splitError
    } = await supabase
      .from('transaction_splits')
      .select(`
        transaction_id,
        member_id,
        owed_amount
      `)
      .in('transaction_id', transactionIds)

    if (splitError) {
      throw splitError
    }

    const {
      data: paymentData,
      error: paymentError
    } = await supabase
      .from('transaction_payments')
      .select(`
        transaction_id,
        member_id,
        paid_amount
      `)
      .in('transaction_id', transactionIds)

    if (paymentError) {
      throw paymentError
    }

    // 計算每個人的已支付 / 應負擔
    // 計算結算
    calculateBalances(
      transactions,
      splitData || [],
      paymentData || []
    )

  } catch (error) {
    console.error('載入結算資料失敗：', error)

    errorMessage.value =
      error.message || '載入結算資料失敗'

  } finally {
    isLoading.value = false
  }
}


/**
 * 計算成員：
 *
 * paid = 實際支付
 * owed = 應負擔
 * balance = paid - owed
 */
function calculateBalances(
  transactions,
  splitData = [],
  paymentData = []
) {

  // 先歸零
  members.value.forEach(member => {
    member.paid = 0
    member.owed = 0
    member.balance = 0
  })


  // =========================
  // 1. 計算實際支付
  // =========================

  paymentData.forEach(payment => {

    const member = members.value.find(
      member =>
        member.id === payment.member_id
    )

    if (member) {
      member.paid += Number(payment.paid_amount)
    }
  })


  // =========================
  // 2. 計算應負擔
  // =========================

  splitData.forEach(split => {

    const member = members.value.find(
      member =>
        member.id === split.member_id
    )

    if (member) {
      member.owed += Number(split.owed_amount)
    }
  })


  // =========================
  // 3. 計算淨額
  // =========================

  members.value.forEach(member => {

    member.balance =
      member.paid - member.owed

  })


  // =========================
  // 4. 計算誰付給誰
  // =========================

  settlements.value =
    calculateSettlements()
}
/**
 * 將：
 *
 * +5000 → 應收
 * -5000 → 應付
 *
 * 轉換成：
 *
 * A → B 5000
 */
function calculateSettlements() {

  const creditors = members.value
    .filter(member => member.balance > 0)
    .map(member => ({
      ...member,
      remaining: member.balance
    }))

  const debtors = members.value
    .filter(member => member.balance < 0)
    .map(member => ({
      ...member,
      remaining: Math.abs(member.balance)
    }))

  const result = []

  let creditorIndex = 0
  let debtorIndex = 0

  while (
    creditorIndex < creditors.length &&
    debtorIndex < debtors.length
  ) {

    const creditor =
      creditors[creditorIndex]

    const debtor =
      debtors[debtorIndex]

    const amount =
      Math.min(
        creditor.remaining,
        debtor.remaining
      )

    result.push({
      from: debtor,
      to: creditor,
      amount
    })

    creditor.remaining -= amount
    debtor.remaining -= amount

    if (creditor.remaining <= 0.01) {
      creditorIndex++
    }

    if (debtor.remaining <= 0.01) {
      debtorIndex++
    }
  }

  return result
}


function getMemberName(member) {
  return (
    member.display_name ||
    member.email ||
    '未命名成員'
  )
}


function formatMoney(amount) {

  const currency =
    ledger.value?.currency || 'TWD'

  return new Intl.NumberFormat(
    'zh-TW',
    {
      style: 'currency',
      currency
    }
  ).format(amount || 0)
}
</script>

<style scoped>
.settlement-page {
  max-width: 900px;
  margin: 0 auto;
  padding: 24px 16px;
}

.page-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 24px;
}

.back-button {
  border: none;
  background: transparent;
  font-size: 24px;
  cursor: pointer;
}

.page-title {
  font-size: 24px;
  font-weight: 700;
}

.ledger-name {
  margin-top: 4px;
  color: #6b7280;
}

.summary-card,
.card {
  background: white;
  border-radius: 16px;
  padding: 20px;
  margin-bottom: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.summary-label {
  font-size: 14px;
  color: #6b7280;
}

.summary-name {
  font-size: 22px;
  font-weight: 700;
  margin-top: 6px;
}

.summary-type {
  margin-top: 8px;
  color: #6b7280;
}

.card h2 {
  margin-top: 0;
  margin-bottom: 16px;
  font-size: 18px;
}

.member-row {
  padding: 16px 0;
  border-bottom: 1px solid #e5e7eb;
}

.member-row:last-child {
  border-bottom: none;
}

.member-name {
  font-weight: 600;
  margin-bottom: 12px;
}

.member-amounts {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}

.member-amounts span {
  display: block;
  font-size: 13px;
  color: #6b7280;
  margin-bottom: 4px;
}

.positive {
  color: #15803d;
}

.negative {
  color: #dc2626;
}

.zero {
  color: #6b7280;
}

.settlement-row {
  display: grid;
  grid-template-columns: 1fr auto 1fr auto;
  gap: 12px;
  align-items: center;
  padding: 14px 0;
  border-bottom: 1px solid #e5e7eb;
}

.settlement-row:last-child {
  border-bottom: none;
}

.settlement-person {
  font-weight: 600;
}

.settlement-arrow {
  color: #6b7280;
}

.settlement-amount {
  font-weight: 700;
}

.empty-message,
.state-message {
  color: #6b7280;
  text-align: center;
  padding: 32px 16px;
}

.error {
  color: #dc2626;
}

@media (max-width: 600px) {

  .settlement-page {
    padding: 16px;
  }

  .member-amounts {
    grid-template-columns: 1fr;
    gap: 8px;
  }

  .settlement-row {
    grid-template-columns: 1fr auto 1fr;
  }

  .settlement-amount {
    grid-column: 1 / -1;
    text-align: right;
  }
}
</style>