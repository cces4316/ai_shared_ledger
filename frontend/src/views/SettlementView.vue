<template>
  <div class="settlement-page">

    <div class="page-header">

      <button
        class="back-button"
        @click="$router.back()"
      >
        ←
      </button>

      <div>

        <div class="page-title">
          💸 結算
        </div>

        <div
          v-if="ledger"
          class="ledger-name"
        >
          {{ ledger.name }}
        </div>

      </div>

    </div>


    <!-- 載入中 -->
    <div
      v-if="isLoading"
      class="state-message"
    >
      正在載入結算資料...
    </div>


    <!-- 錯誤 -->
    <div
      v-else-if="errorMessage"
      class="state-message error"
    >
      {{ errorMessage }}
    </div>


    <!-- 結算內容 -->
    <div
      v-else-if="ledger"
      class="settlement-content"
    >

      <!-- ============================= -->
      <!-- 帳本資訊 -->
      <!-- ============================= -->
      <section class="summary-card">

        <div class="summary-label">
          目前帳本
        </div>

        <div class="summary-name">
          {{ ledger.name }}
        </div>

        <div class="summary-type">
          👥 分帳帳本
        </div>

        <div class="summary-currency">
          基準幣別：
          <strong>
            {{ ledgerCurrency }}
          </strong>
        </div>

      </section>


      <!-- ============================= -->
      <!-- 成員結算 -->
      <!-- ============================= -->
      <section class="card">

        <h2>
          成員結算
        </h2>


        <div
          v-if="members.length === 0"
          class="empty-message"
        >
          目前沒有帳本成員。
        </div>


        <div
          v-for="member in members"
          :key="member.id"
          class="member-row"
        >

          <div class="member-info">

            <div class="member-name">
              {{
                member.display_name ||
                member.email ||
                '未命名成員'
              }}
            </div>

          </div>


          <div class="member-amounts">

            <!-- 已支付 -->
            <div>

              <span>
                已支付
              </span>

              <strong>
                {{ formatMoney(member.paid) }}
              </strong>

            </div>


            <!-- 應負擔 -->
            <div>

              <span>
                應負擔
              </span>

              <strong>
                {{ formatMoney(member.owed) }}
              </strong>

            </div>


            <!-- 淨額 -->
            <div>

              <span>
                淨額
              </span>

              <strong
                :class="{
                  positive: member.balance > 0.01,
                  negative: member.balance < -0.01,
                  zero: Math.abs(member.balance) <= 0.01
                }"
              >
                {{ formatMoney(member.balance) }}
              </strong>

            </div>

          </div>

        </div>

      </section>


      <!-- ============================= -->
      <!-- 結算結果 -->
      <!-- ============================= -->
      <section class="card">

        <h2>
          結算結果
        </h2>


        <div
          v-if="settlements.length === 0"
          class="empty-message"
        >
          目前沒有需要結算的款項。
        </div>


        <div
          v-for="(item, index) in settlements"
          :key="`${item.from.id}-${item.to.id}-${index}`"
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

import {
  ref,
  computed,
  onMounted
} from 'vue'

import { supabase } from '../lib/supabase'


// =====================================================
// 狀態
// =====================================================

const isLoading = ref(true)

const errorMessage = ref('')

const ledger = ref(null)

const members = ref([])

const settlements = ref([])


// =====================================================
// 帳本基準幣別
// =====================================================

const ledgerCurrency = computed(() => {

  return (
    ledger.value?.base_currency ||
    ledger.value?.currency ||
    'TWD'
  ).toUpperCase()

})


// =====================================================
// 初始化
// =====================================================

onMounted(() => {

  loadSettlement()

})


// =====================================================
// 載入結算資料
// =====================================================

async function loadSettlement() {

  try {

    isLoading.value = true

    errorMessage.value = ''


    // ===================================================
    // 取得目前登入者
    // ===================================================

    const {
      data: {
        user
      },
      error: userError
    } = await supabase.auth.getUser()


    if (userError) {

      throw userError

    }


    if (!user) {

      throw new Error(
        '請先登入'
      )

    }


    // ===================================================
    // 使用目前選擇的帳本
    // ===================================================

    const currentLedgerId =
      localStorage.getItem(
        'currentLedgerId'
      )


    if (!currentLedgerId) {

      throw new Error(
        '目前沒有選擇帳本'
      )

    }


    // ===================================================
    // 取得目前帳本
    // ===================================================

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


    if (!currentLedger) {

      localStorage.removeItem(
        'currentLedgerId'
      )

      localStorage.removeItem(
        'currentLedgerName'
      )

      throw new Error(
        '目前選擇的帳本不存在'
      )

    }


    // ===================================================
    // 只有分帳帳本可以結算
    // ===================================================

    if (
      currentLedger.type !== 'split'
    ) {

      throw new Error(
        '只有分帳帳本可以使用結算功能'
      )

    }


    ledger.value =
      currentLedger


    // ===================================================
    // 取得帳本成員
    // ===================================================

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
      .eq(
        'ledger_id',
        currentLedger.id
      )


    if (memberError) {

      throw memberError

    }


    members.value =
      (memberData || []).map(
        member => ({

          ...member,

          paid: 0,

          owed: 0,

          balance: 0

        })
      )


    // ===================================================
    // 取得分帳帳本的支出
    // ===================================================

    const {
      data: transactions,
      error: transactionError
    } = await supabase
      .from('transactions')
      .select(`
        id,
        amount,
        currency,
        exchange_rate,
        base_amount,
        title,
        transaction_date
      `)
      .eq(
        'ledger_id',
        currentLedger.id
      )
      .eq(
        'type',
        'expense'
      )


    if (transactionError) {

      throw transactionError

    }


    if (
      !transactions ||
      transactions.length === 0
    ) {

      calculateBalances(
        [],
        [],
        []
      )

      return

    }


    // ===================================================
    // 取得所有交易 ID
    // ===================================================

    const transactionIds =
      transactions.map(
        transaction =>
          transaction.id
      )


    // ===================================================
    // 取得所有分帳資料
    //
    // owed_amount
    //      = 原始交易幣別的應負擔金額
    //
    // base_owed_amount
    //      = 帳本基準幣別的應負擔金額
    // ===================================================

    const {
      data: splitData,
      error: splitError
    } = await supabase
      .from('transaction_splits')
      .select(`
        transaction_id,
        member_id,
        owed_amount,
        base_owed_amount
      `)
      .in(
        'transaction_id',
        transactionIds
      )


    if (splitError) {

      throw splitError

    }


    // ===================================================
    // 取得所有付款資料
    //
    // paid_amount
    //      = 原始交易幣別的實際付款金額
    //
    // base_paid_amount
    //      = 帳本基準幣別的實際付款金額
    // ===================================================

    const {
      data: paymentData,
      error: paymentError
    } = await supabase
      .from('transaction_payments')
      .select(`
        transaction_id,
        member_id,
        paid_amount,
        base_paid_amount
      `)
      .in(
        'transaction_id',
        transactionIds
      )


    if (paymentError) {

      throw paymentError

    }


    // ===================================================
    // 計算成員結算
    // ===================================================

    calculateBalances(
      transactions,
      splitData || [],
      paymentData || []
    )


  } catch (error) {

    console.error(
      '載入結算資料失敗：',
      error
    )


    errorMessage.value =
      error.message ||
      '載入結算資料失敗'


  } finally {

    isLoading.value = false

  }

}


// =====================================================
// 取得基準幣別金額
//
// 優先使用新的 base 欄位。
// 舊資料若沒有 base 欄位，暫時退回原始金額。
//
// 注意：
// 新增的多幣別資料應該都有 base_owed_amount
// / base_paid_amount。
// =====================================================

function getBaseOwedAmount(split) {

  return Number(
    split.base_owed_amount ??
    split.owed_amount ??
    0
  )

}


function getBasePaidAmount(payment) {

  return Number(
    payment.base_paid_amount ??
    payment.paid_amount ??
    0
  )

}


// =====================================================
// 計算成員
//
// paid
// = 使用 base_paid_amount
//
// owed
// = 使用 base_owed_amount
//
// balance
// = paid - owed
//
// 所有金額皆為帳本基準幣別
// =====================================================

function calculateBalances(
  transactions,
  splitData = [],
  paymentData = []
) {

  // ===================================================
  // 先歸零
  // ===================================================

  members.value.forEach(
    member => {

      member.paid = 0

      member.owed = 0

      member.balance = 0

    }
  )


  // ===================================================
  // 1. 計算實際支付
  //
  // 使用 base_paid_amount
  // 避免 JPY / USD / TWD 混在一起直接加總
  // ===================================================

  paymentData.forEach(
    payment => {

      const member =
        members.value.find(
          member =>
            member.id ===
            payment.member_id
        )


      if (member) {

        member.paid +=
          getBasePaidAmount(
            payment
          )

      }

    }
  )


  // ===================================================
  // 2. 計算應負擔
  //
  // 使用 base_owed_amount
  // ===================================================

  splitData.forEach(
    split => {

      const member =
        members.value.find(
          member =>
            member.id ===
            split.member_id
        )


      if (member) {

        member.owed +=
          getBaseOwedAmount(
            split
          )

      }

    }
  )


  // ===================================================
  // 3. 計算淨額
  //
  // 正數 = 應收
  // 負數 = 應付
  // ===================================================

  members.value.forEach(
    member => {

      member.balance =
        Number(
          (
            member.paid -
            member.owed
          ).toFixed(2)
        )

    }
  )


  // ===================================================
  // 4. 計算誰付給誰
  // ===================================================

  settlements.value =
    calculateSettlements()

}


// =====================================================
// 計算結算方式
//
// balance > 0
// → 應收
//
// balance < 0
// → 應付
//
// 例如：
//
// A = -500
// B = +500
//
// A → B NT$500
// =====================================================

function calculateSettlements() {

  const creditors =
    members.value
      .filter(
        member =>
          member.balance > 0.01
      )
      .map(
        member => ({

          ...member,

          remaining:
            member.balance

        })
      )


  const debtors =
    members.value
      .filter(
        member =>
          member.balance < -0.01
      )
      .map(
        member => ({

          ...member,

          remaining:
            Math.abs(
              member.balance
            )

        })
      )


  const result = []


  let creditorIndex = 0

  let debtorIndex = 0


  while (
    creditorIndex <
      creditors.length &&
    debtorIndex <
      debtors.length
  ) {

    const creditor =
      creditors[
        creditorIndex
      ]


    const debtor =
      debtors[
        debtorIndex
      ]


    const amount =
      Number(
        Math.min(
          creditor.remaining,
          debtor.remaining
        ).toFixed(2)
      )


    if (amount > 0) {

      result.push({

        from: debtor,

        to: creditor,

        amount

      })

    }


    creditor.remaining =
      Number(
        (
          creditor.remaining -
          amount
        ).toFixed(2)
      )


    debtor.remaining =
      Number(
        (
          debtor.remaining -
          amount
        ).toFixed(2)
      )


    if (
      creditor.remaining <=
      0.01
    ) {

      creditorIndex++

    }


    if (
      debtor.remaining <=
      0.01
    ) {

      debtorIndex++

    }

  }


  return result

}


// =====================================================
// 成員名稱
// =====================================================

function getMemberName(member) {

  return (
    member.display_name ||
    member.email ||
    '未命名成員'
  )

}


// =====================================================
// 金額格式
//
// 所有結算金額都是帳本基準幣別
// =====================================================

function formatMoney(amount) {

  const currency =
    ledgerCurrency.value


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
    `${currency} `


  return (
    symbol +
    Number(amount || 0)
      .toLocaleString(
        'en-US',
        {
          minimumFractionDigits: 0,
          maximumFractionDigits: 2
        }
      )
  )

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

.summary-currency {
  margin-top: 8px;
  font-size: 14px;
  color: #6b7280;
}

.summary-currency strong {
  color: #374151;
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