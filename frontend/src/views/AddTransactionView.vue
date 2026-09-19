<template>
  <div class="add-page">
    <!-- Header -->
    <header class="add-header">
      <button
        type="button"
        class="back-button"
        @click="goBack"
      >
        ←
      </button>

      <h1>
        {{ isEditMode ? '編輯記帳' : '新增記帳' }}
      </h1>

      <div></div>
    </header>

    <!-- Content -->
    <main class="add-content">
      <div
        v-if="isLoading"
        class="loading"
      >
        載入資料中...
      </div>

      <template v-else>
        <div
          v-if="errorMessage"
          class="form-error"
        >
          {{ errorMessage }}
        </div>

        <!-- 收入 / 支出 -->
        <div class="type-switch">
          <button
            type="button"
            :class="{ active: form.type === 'expense' }"
            @click="changeTransactionType('expense')"
          >
            支出
          </button>

          <button
            type="button"
            :class="{ active: form.type === 'income' }"
            @click="changeTransactionType('income')"
          >
            收入
          </button>
        </div>

        <!-- 項目名稱 -->
        <div class="field">
          <label for="title">項目名稱</label>

          <input
            id="title"
            v-model.trim="form.title"
            type="text"
            placeholder="例如：午餐、薪資"
          />
        </div>

        <!-- 金額 -->
        <div class="field">
          <label for="amount">金額</label>

          <div class="amount-input">
            <span>$</span>

            <input
              id="amount"
              v-model="form.amount"
              type="number"
              min="0"
              step="0.01"
              placeholder="0"
            />
          </div>
        </div>

        <!-- 分類 -->
        <div class="field">
          <label for="category">分類</label>

          <select
            id="category"
            v-model="form.category_id"
          >
            <option value="">不指定分類</option>

            <option
              v-for="category in categories"
              :key="category.id"
              :value="category.id"
            >
              {{ category.name }}
            </option>
          </select>
        </div>

        <!-- 日期 -->
        <div class="field">
          <label for="date">日期</label>

          <input
            id="date"
            v-model="form.transaction_date"
            type="date"
          />
        </div>

        <!--
          以下為多人帳本功能
          個人帳本不顯示
        -->

        <!-- 付款人 -->
        <div
          v-if="
            ledgerType !== 'personal' &&
            form.type === 'expense'
          "
          class="field"
        >
          <label for="payer">付款人</label>

          <select
            id="payer"
            v-model="form.payer_id"
            :disabled="form.is_multi_payment"
          >
            <option value="">不指定</option>

            <option
              v-for="member in registeredMembers"
              :key="`payer-${member.id}`"
              :value="member.id"
            >
              {{ member.display_name }}
            </option>
          </select>

          <small
            v-if="form.is_multi_payment"
            class="field-hint"
          >
            多人付款時，付款人會記錄在「多人付款」中。
          </small>
        </div>

        <!-- 單人付款 / 多人付款 -->
        <div
          v-if="
            ledgerType !== 'personal' &&
            form.type === 'expense'
          "
          class="field"
        >
          <label>付款方式</label>

          <div class="payment-type">
            <button
              type="button"
              :class="{ active: !form.is_multi_payment }"
              @click="setMultiPayment(false)"
            >
              單人付款
            </button>

            <button
              type="button"
              :class="{ active: form.is_multi_payment }"
              @click="setMultiPayment(true)"
            >
              多人付款
            </button>
          </div>
        </div>

        <!-- 多人付款 -->
        <div
          v-if="
            ledgerType !== 'personal' &&
            form.type === 'expense' &&
            form.is_multi_payment
          "
          class="multi-payment-section"
        >
          <div class="multi-payment-header">
            <div class="multi-payment-title">
              共同付款
            </div>

            <div class="multi-payment-description">
              選擇實際付款的人，並輸入各自支付的金額。
            </div>
          </div>

          <div
            v-if="members.length === 0"
            class="no-members"
          >
            目前沒有帳本成員。
          </div>

          <div
            v-for="member in members"
            :key="`payment-${member.id}`"
            class="member-payment"
          >
            <label class="member-check">
              <input
                v-model="member.selected"
                type="checkbox"
                @change="handleMemberChange(member)"
              />

              <span class="member-name">
                {{ member.display_name }}

                <span
                  v-if="member.role === 'viewer'"
                  class="member-role"
                >
                  訪客
                </span>
              </span>
            </label>

            <div
              v-if="member.selected"
              class="member-amount"
            >
              <span>$</span>

              <input
                v-model="member.paid_amount"
                type="number"
                min="0"
                step="0.01"
                placeholder="0"
              />
            </div>
          </div>

          <div class="payment-summary">
            <div class="payment-summary-row">
              <span>交易總額</span>
              <strong>${{ formatAmount(form.amount) }}</strong>
            </div>

            <div class="payment-summary-row">
              <span>已分配付款</span>
              <strong>${{ formatAmount(totalPaymentAmount) }}</strong>
            </div>

            <div
              class="payment-summary-row remaining"
              :class="{
                valid:
                  paymentDifference === 0 &&
                  totalPaymentAmount > 0,
                invalid:
                  paymentDifference !== 0 ||
                  totalPaymentAmount === 0
              }"
            >
              <span>
                {{
                  paymentDifference > 0
                    ? '尚未分配'
                    : paymentDifference < 0
                      ? '超出金額'
                      : totalPaymentAmount > 0
                        ? '已完成分配'
                        : '尚未分配'
                }}
              </span>

              <strong>
                ${{ formatAmount(Math.abs(paymentDifference)) }}
              </strong>
            </div>
          </div>

          <div
            v-if="
              form.amount &&
              (
                paymentDifference !== 0 ||
                totalPaymentAmount === 0
              )
            "
            class="payment-warning"
          >
            {{
              totalPaymentAmount === 0
                ? '請至少選擇一位付款人。'
                : paymentDifference > 0
                  ? `付款金額尚差 $${formatAmount(paymentDifference)}`
                  : `付款金額超過交易總額 $${formatAmount(Math.abs(paymentDifference))}`
            }}
          </div>
        </div>

        <!-- 分帳方式 -->
        <div
          v-if="
            ledgerType !== 'personal' &&
            form.type === 'expense'
          "
          class="field"
        >
          <label>分帳方式</label>

          <div class="split-type">
            <button
              type="button"
              :class="{ active: form.split_type === 'none' }"
              @click="setSplitType('none')"
            >
              不分帳
            </button>

            <button
              type="button"
              :class="{ active: form.split_type === 'equal' }"
              @click="setSplitType('equal')"
            >
              平均分帳
            </button>

            <button
              type="button"
              :class="{ active: form.split_type === 'custom' }"
              @click="setSplitType('custom')"
            >
              自訂金額
            </button>
          </div>
        </div>

        <!-- 平均分帳 -->
        <div
          v-if="
            ledgerType !== 'personal' &&
            form.type === 'expense' &&
            form.split_type === 'equal'
          "
          class="multi-payment-section"
        >
          <div class="multi-payment-header">
            <div class="multi-payment-title">
              平均分帳
            </div>

            <div class="multi-payment-description">
              選擇需要共同負擔這筆費用的成員。
            </div>
          </div>

          <div
            v-if="members.length === 0"
            class="no-members"
          >
            目前沒有帳本成員。
          </div>

          <div
            v-for="member in members"
            :key="`equal-${member.id}`"
            class="member-payment"
          >
            <label class="member-check">
              <input
                v-model="member.split_selected"
                type="checkbox"
              />

              <span class="member-name">
                {{ member.display_name }}

                <span
                  v-if="member.role === 'viewer'"
                  class="member-role"
                >
                  訪客
                </span>
              </span>
            </label>

            <strong
              v-if="member.split_selected"
              class="split-amount-preview"
            >
              ${{ formatAmount(getEqualAmountForMember(member)) }}
            </strong>
          </div>

          <div class="payment-summary">
            <div class="payment-summary-row">
              <span>分帳人數</span>
              <strong>{{ selectedSplitMembers.length }} 人</strong>
            </div>

            <div class="payment-summary-row">
              <span>每人負擔</span>
              <strong>${{ formatAmount(equalSplitAmount) }}</strong>
            </div>

            <div
              class="payment-summary-row remaining"
              :class="{
                valid:
                  selectedSplitMembers.length > 0 &&
                  splitDifference === 0,
                invalid:
                  selectedSplitMembers.length === 0 ||
                  splitDifference !== 0
              }"
            >
              <span>分帳狀態</span>

              <strong
                :class="{
                  'success-text':
                    selectedSplitMembers.length > 0 &&
                    splitDifference === 0
                }"
              >
                {{
                  selectedSplitMembers.length > 0 &&
                  splitDifference === 0
                    ? '已完成'
                    : '未完成'
                }}
              </strong>
            </div>
          </div>

          <div
            v-if="
              form.amount &&
              selectedSplitMembers.length === 0
            "
            class="payment-warning"
          >
            請至少選擇一位分帳成員。
          </div>
        </div>

        <!-- 自訂分帳 -->
        <div
          v-if="
            ledgerType !== 'personal' &&
            form.type === 'expense' &&
            form.split_type === 'custom'
          "
          class="multi-payment-section"
        >
          <div class="multi-payment-header">
            <div class="multi-payment-title">
              自訂分帳
            </div>

            <div class="multi-payment-description">
              選擇成員並輸入每個人應負擔的金額。
            </div>
          </div>

          <div
            v-if="members.length === 0"
            class="no-members"
          >
            目前沒有帳本成員。
          </div>

          <div
            v-for="member in members"
            :key="`custom-${member.id}`"
            class="member-payment"
          >
            <label class="member-check">
              <input
                v-model="member.split_selected"
                type="checkbox"
              />

              <span class="member-name">
                {{ member.display_name }}

                <span
                  v-if="member.role === 'viewer'"
                  class="member-role"
                >
                  訪客
                </span>
              </span>
            </label>

            <div
              v-if="member.split_selected"
              class="member-amount"
            >
              <span>$</span>

              <input
                v-model="member.split_amount"
                type="number"
                min="0"
                step="0.01"
                placeholder="0"
              />
            </div>
          </div>

          <div class="payment-summary">
            <div class="payment-summary-row">
              <span>交易總額</span>
              <strong>${{ formatAmount(form.amount) }}</strong>
            </div>

            <div class="payment-summary-row">
              <span>已分帳</span>
              <strong>${{ formatAmount(totalSplitAmount) }}</strong>
            </div>

            <div
              class="payment-summary-row remaining"
              :class="{
                valid:
                  selectedSplitMembers.length > 0 &&
                  splitDifference === 0,
                invalid:
                  selectedSplitMembers.length === 0 ||
                  splitDifference !== 0
              }"
            >
              <span>
                {{
                  selectedSplitMembers.length === 0
                    ? '尚未分帳'
                    : splitDifference > 0
                      ? '尚未分配'
                      : splitDifference < 0
                        ? '超出金額'
                        : '已完成分帳'
                }}
              </span>

              <strong
                :class="{
                  'success-text':
                    selectedSplitMembers.length > 0 &&
                    splitDifference === 0
                }"
              >
                ${{ formatAmount(Math.abs(splitDifference)) }}
              </strong>
            </div>
          </div>

          <div
            v-if="
              form.amount &&
              (
                selectedSplitMembers.length === 0 ||
                splitDifference !== 0
              )
            "
            class="payment-warning"
          >
            {{
              selectedSplitMembers.length === 0
                ? '請至少選擇一位分帳成員。'
                : splitDifference > 0
                  ? `分帳金額尚差 $${formatAmount(splitDifference)}`
                  : `分帳金額超過交易總額 $${formatAmount(Math.abs(splitDifference))}`
            }}
          </div>
        </div>

        <!-- 付款方式 -->
        <div class="field">
          <label for="payment-method">
            付款方式
            <small>（可選）</small>
          </label>

          <select
            id="payment-method"
            v-model="form.payment_method_id"
          >
            <option value="">不指定</option>

            <option
              v-for="method in paymentMethods"
              :key="method.id"
              :value="method.id"
            >
              {{ method.name }}
            </option>
          </select>
        </div>

        <!-- 備註 -->
        <div class="field">
          <label for="note">
            備註
            <small>（可選）</small>
          </label>

          <textarea
            id="note"
            v-model.trim="form.note"
            rows="3"
            placeholder="可以輸入其他備註"
          ></textarea>
        </div>

        <!-- 儲存 -->
        <button
          type="button"
          class="save-button"
          :disabled="isSaving"
          @click="saveTransaction"
        >
          {{
            isSaving
              ? '儲存中...'
              : isEditMode
                ? '儲存修改'
                : '儲存記帳'
          }}
        </button>
      </template>
    </main>
  </div>
</template>

<script>
import { supabase } from '../lib/supabase'

export default {
  name: 'AddTransactionView',

  data() {
    return {
      isLoading: true,
      isEditMode: false,
      transactionId: null,
      isSaving: false,
      errorMessage: '',

      ledgerId: null,
      ledgerType: 'personal',

      form: {
        type: 'expense',
        title: '',
        amount: '',
        category_id: '',
        transaction_date: this.getToday(),
        payer_id: '',
        payment_method_id: '',
        note: '',
        is_multi_payment: false,
        split_type: 'none'
      },

      categories: [],
      members: [],
      paymentMethods: []
    }
  },

  computed: {
    registeredMembers() {
      return this.members.filter(member => member.user_id)
    },

    totalPaymentAmount() {
      return this.members.reduce((total, member) => {
        if (!member.selected) {
          return total
        }

        return total + (Number(member.paid_amount) || 0)
      }, 0)
    },

    paymentDifference() {
      const amount = Number(this.form.amount) || 0

      return Number(
        (
          amount - this.totalPaymentAmount
        ).toFixed(2)
      )
    },

    selectedSplitMembers() {
      return this.members.filter(
        member => member.split_selected === true
      )
    },

    equalSplitAmount() {
      const amount = Number(this.form.amount) || 0
      const count = this.selectedSplitMembers.length

      if (!count) {
        return 0
      }

      return Number(
        (amount / count).toFixed(2)
      )
    },

    totalSplitAmount() {
      return this.members.reduce((total, member) => {
        if (!member.split_selected) {
          return total
        }

        return total + (Number(member.split_amount) || 0)
      }, 0)
    },

    actualSplitTotal() {
      if (this.form.split_type === 'equal') {
        return Number(
          (
            this.equalSplitAmount *
            this.selectedSplitMembers.length
          ).toFixed(2)
        )
      }

      if (this.form.split_type === 'custom') {
        return Number(
          this.totalSplitAmount.toFixed(2)
        )
      }

      return 0
    },

    splitDifference() {
      const amount = Number(this.form.amount) || 0
      let splitAmount = 0

      if (this.form.split_type === 'equal') {
        splitAmount =
          this.equalSplitAmount *
          this.selectedSplitMembers.length
      }
      else if (this.form.split_type === 'custom') {
        splitAmount = this.totalSplitAmount
      }

      return Number(
        (amount - splitAmount).toFixed(2)
      )
    }
  },

  async mounted() {
    await this.initializePage()
  },

  methods: {
    async initializePage() {
      this.isLoading = true
      this.errorMessage = ''

      try {
        const {
          data,
          error
        } = await supabase.auth.getUser()

        if (error) {
          throw error
        }

        if (!data.user) {
          this.$router.push({
            name: 'login'
          })

          return
        }

        await this.loadLedger(data.user.id)

        await Promise.all([
          this.loadCategories(),
          this.loadMembers(),
          this.loadPaymentMethods()
        ])

        const editId = this.$route.query.edit

        if (editId) {
          this.isEditMode = true
          this.transactionId = editId

          await this.loadTransaction(editId)
          await this.loadTransactionPayments(editId)
          await this.loadTransactionSplits(editId)
        }
      }
      catch (error) {
        console.error(
          'Initialize add transaction error:',
          error
        )

        this.errorMessage =
          error.message ||
          '載入資料失敗。'
      }
      finally {
        this.isLoading = false
      }
    },

    getToday() {
      const today = new Date()

      const year = today.getFullYear()

      const month = String(
        today.getMonth() + 1
      ).padStart(2, '0')

      const day = String(
        today.getDate()
      ).padStart(2, '0')

      return `${year}-${month}-${day}`
    },

    async loadLedger(userId) {
      let currentLedgerId =
        localStorage.getItem('currentLedgerId')

      /*
       * 如果沒有目前帳本，
       * 優先尋找使用者所屬帳本。
       */
      if (!currentLedgerId) {
        const {
          data: memberData,
          error: memberError
        } = await supabase
          .from('ledger_members')
          .select('ledger_id')
          .eq('user_id', userId)
          .limit(1)
          .maybeSingle()

        if (memberError) {
          throw memberError
        }

        if (memberData) {
          currentLedgerId = memberData.ledger_id

          localStorage.setItem(
            'currentLedgerId',
            currentLedgerId
          )
        }
      }

      /*
       * 如果仍然沒有帳本，
       * 尋找目前使用者擁有的個人帳本。
       */
      if (!currentLedgerId) {
        const {
          data: ownerLedger,
          error: ownerLedgerError
        } = await supabase
          .from('ledgers')
          .select(`
            id,
            name,
            type,
            currency,
            owner_id
          `)
          .eq('owner_id', userId)
          .order('created_at', {
            ascending: true
          })
          .limit(1)
          .maybeSingle()

        if (ownerLedgerError) {
          throw ownerLedgerError
        }

        if (ownerLedger) {
          currentLedgerId = ownerLedger.id

          localStorage.setItem(
            'currentLedgerId',
            currentLedgerId
          )
        }
      }

      if (!currentLedgerId) {
        throw new Error(
          '目前沒有可使用的帳本，請先建立或加入帳本。'
        )
      }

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
          owner_id
        `)
        .eq('id', currentLedgerId)
        .single()

      if (ledgerError) {
        throw ledgerError
      }

      if (!ledger) {
        throw new Error(
          '找不到目前使用的帳本。'
        )
      }

      /*
       * 儲存帳本 ID 與帳本類型。
       */
      this.ledgerId = ledger.id
      this.ledgerType = ledger.type || 'personal'

      /*
       * 帳本擁有者可以直接使用自己的帳本。
       * 其他使用者則需要確認是否為成員。
       */
      if (ledger.owner_id !== userId) {
        const {
          data: membership,
          error: membershipError
        } = await supabase
          .from('ledger_members')
          .select(`
            id,
            user_id,
            role
          `)
          .eq('ledger_id', ledger.id)
          .eq('user_id', userId)
          .maybeSingle()

        if (membershipError) {
          throw membershipError
        }

        if (!membership) {
          throw new Error(
            '你不是此帳本的成員，無法使用此帳本。'
          )
        }
      }

      /*
       * 個人帳本不使用付款人與分帳功能。
       */
      if (this.ledgerType === 'personal') {
        this.form.payer_id = ''
        this.form.is_multi_payment = false
        this.form.split_type = 'none'
      }
    },

    async loadCategories() {
      const {
        data,
        error
      } = await supabase
        .from('categories')
        .select(`
          id,
          name
        `)
        .order('name')

      if (error) {
        throw error
      }

      this.categories = data || []
    },

    async loadMembers() {
      const {
        data,
        error
      } = await supabase
        .from('ledger_members')
        .select(`
          id,
          user_id,
          role,
          display_name,
          email
        `)
        .eq('ledger_id', this.ledgerId)
        .order('joined_at', {
          ascending: true
        })

      if (error) {
        throw error
      }

      this.members = (data || [])
        .filter(member => !!member.id)
        .map(member => ({
          id: member.id,
          user_id: member.user_id || null,
          display_name:
            member.display_name ||
            member.email ||
            '未命名使用者',
          email: member.email || '',
          role: member.role || 'member',

          selected: false,
          paid_amount: '',

          split_selected: false,
          split_amount: ''
        }))
    },

    async loadPaymentMethods() {
      const {
        data,
        error
      } = await supabase
        .from('payment_methods')
        .select(`
          id,
          name
        `)
        .order('name')

      if (error) {
        throw error
      }

      this.paymentMethods = data || []
    },

    async loadTransaction(transactionId) {
      const {
        data,
        error
      } = await supabase
        .from('transactions')
        .select(`
          id,
          ledger_id,
          type,
          amount,
          category_id,
          title,
          transaction_date,
          payer_id,
          payment_method_id,
          note
        `)
        .eq('id', transactionId)
        .eq('ledger_id', this.ledgerId)
        .single()

      if (error) {
        throw error
      }

      if (!data) {
        throw new Error(
          '找不到這筆記帳資料。'
        )
      }

      this.form.type = data.type || 'expense'
      this.form.title = data.title || ''
      this.form.amount = data.amount || ''
      this.form.category_id = data.category_id || ''
      this.form.transaction_date =
        data.transaction_date || this.getToday()

      /*
       * transactions.payer_id 儲存的是 auth.users.id。
       * 畫面下拉選單使用的是 ledger_members.id，
       * 因此編輯時需要轉換回 member.id。
       */
      const payerMember = this.members.find(
        member => member.user_id === data.payer_id
      )

      this.form.payer_id = payerMember
        ? payerMember.id
        : ''

      this.form.payment_method_id =
        data.payment_method_id || ''

      this.form.note = data.note || ''

      if (this.ledgerType === 'personal') {
        this.form.payer_id = ''
        this.form.is_multi_payment = false
        this.form.split_type = 'none'
      }
    },

    async loadTransactionPayments(transactionId) {
      const {
        data,
        error
      } = await supabase
        .from('transaction_payments')
        .select(`
          member_id,
          paid_amount
        `)
        .eq('transaction_id', transactionId)

      if (error) {
        throw error
      }

      const payments = data || []

      if (payments.length === 0) {
        this.form.is_multi_payment = false
        return
      }

      if (this.ledgerType === 'personal') {
        this.form.is_multi_payment = false
        return
      }

      this.form.is_multi_payment = true

      const paymentMap = {}

      payments.forEach(payment => {
        paymentMap[payment.member_id] =
          Number(payment.paid_amount)
      })

      this.members = this.members.map(member => {
        if (paymentMap[member.id] !== undefined) {
          return {
            ...member,
            selected: true,
            paid_amount: paymentMap[member.id]
          }
        }

        return member
      })
    },

    async loadTransactionSplits(transactionId) {
      const {
        data,
        error
      } = await supabase
        .from('transaction_splits')
        .select(`
          member_id,
          owed_amount
        `)
        .eq('transaction_id', transactionId)

      if (error) {
        throw error
      }

      const splits = data || []

      if (splits.length === 0) {
        this.form.split_type = 'none'
        return
      }

      if (this.ledgerType === 'personal') {
        this.form.split_type = 'none'
        return
      }

      const splitMap = {}

      splits.forEach(split => {
        splitMap[split.member_id] =
          Number(split.owed_amount)
      })

      this.form.split_type = 'custom'

      const total = Number(this.form.amount) || 0

      const expected = Number(
        (total / splits.length).toFixed(2)
      )

      const isEqual = splits.every(
        split =>
          Number(split.owed_amount) === expected
      )

      if (isEqual) {
        this.form.split_type = 'equal'
      }

      this.members = this.members.map(member => {
        if (splitMap[member.id] !== undefined) {
          return {
            ...member,
            split_selected: true,
            split_amount: splitMap[member.id]
          }
        }

        return member
      })
    },

    changeTransactionType(type) {
      this.form.type = type

      if (type === 'income') {
        this.form.payer_id = ''
        this.form.is_multi_payment = false
        this.form.split_type = 'none'

        this.clearPaymentAndSplitState()
      }
    },

    clearPaymentAndSplitState() {
      this.members.forEach(member => {
        member.selected = false
        member.paid_amount = ''

        member.split_selected = false
        member.split_amount = ''
      })
    },

    setMultiPayment(value) {
      this.form.is_multi_payment = value

      if (!value) {
        this.members.forEach(member => {
          member.selected = false
          member.paid_amount = ''
        })
      }
      else {
        this.form.payer_id = ''
      }
    },

    setSplitType(type) {
      this.form.split_type = type

      this.members.forEach(member => {
        member.split_selected = false
        member.split_amount = ''
      })
    },

    handleMemberChange(member) {
      if (!member.selected) {
        member.paid_amount = ''
        return
      }

      if (
        member.paid_amount === '' ||
        member.paid_amount === null
      ) {
        member.paid_amount = 0
      }
    },

    getEqualAmountForMember(member) {
      const selected = this.selectedSplitMembers

      const index = selected.findIndex(
        item => item.id === member.id
      )

      if (index === -1) {
        return 0
      }

      const amount = Number(this.form.amount) || 0
      const count = selected.length

      if (!count) {
        return 0
      }

      /*
       * 最後一人補差額，避免 100 / 3
       * 產生 33.33 + 33.33 + 33.33 = 99.99。
       */
      if (index === count - 1) {
        const base = Number(
          (amount / count).toFixed(2)
        )

        const previousTotal =
          base * (count - 1)

        return Number(
          (amount - previousTotal).toFixed(2)
        )
      }

      return Number(
        (amount / count).toFixed(2)
      )
    },

    /*
     * 將畫面上的 ledger_members.id
     * 轉換成 transactions.payer_id 所需的 auth.users.id。
     */
    getPayerUserId() {
      if (!this.form.payer_id) {
        return null
      }

      const member = this.members.find(
        item => item.id === this.form.payer_id
      )

      return member
        ? (member.user_id || null)
        : null
    },

    async saveTransaction() {
      this.errorMessage = ''

      if (this.isSaving) {
        return
      }

      if (!this.ledgerId) {
        this.errorMessage =
          '找不到可使用的帳本。'
        return
      }

      if (!this.form.title) {
        this.errorMessage =
          '請輸入項目名稱。'
        return
      }

      const amount = Number(this.form.amount)

      if (amount==='' || amount < 0) {
        this.errorMessage =
          '請輸入正確的金額。'
        return
      }

      if (!this.form.transaction_date) {
        this.errorMessage =
          '請選擇日期。'
        return
      }

      /*
       * 個人帳本強制關閉多人付款與分帳。
       */
      if (this.ledgerType === 'personal') {
        this.form.payer_id = ''
        this.form.is_multi_payment = false
        this.form.split_type = 'none'
      }

      /*
       * 多人付款驗證
       */
      if (
        this.ledgerType !== 'personal' &&
        this.form.type === 'expense' &&
        this.form.is_multi_payment
      ) {
        const selectedMembers = this.members.filter(
          member => member.selected
        )

        if (selectedMembers.length === 0) {
          this.errorMessage =
            '請至少選擇一位付款人。'
          return
        }

        if (this.paymentDifference !== 0) {
          this.errorMessage =
            this.paymentDifference > 0
              ? `付款金額尚差 $${this.formatAmount(this.paymentDifference)}`
              : `付款金額超過交易總額 $${this.formatAmount(Math.abs(this.paymentDifference))}`

          return
        }
      }

      /*
       * 分帳驗證
       */
      if (
        this.ledgerType !== 'personal' &&
        this.form.type === 'expense' &&
        this.form.split_type !== 'none'
      ) {
        if (this.selectedSplitMembers.length === 0) {
          this.errorMessage =
            '請至少選擇一位分帳成員。'
          return
        }

        if (this.splitDifference !== 0) {
          this.errorMessage =
            this.splitDifference > 0
              ? `分帳金額尚差 $${this.formatAmount(this.splitDifference)}`
              : `分帳金額超過交易總額 $${this.formatAmount(Math.abs(this.splitDifference))}`

          return
        }
      }

      this.isSaving = true

      try {
        const {
          data: userData,
          error: userError
        } = await supabase.auth.getUser()

        if (userError) {
          throw userError
        }

        const user = userData.user

        if (!user) {
          this.$router.push({
            name: 'login'
          })

          return
        }

        /*
         * 個人帳本不寫入付款人。
         * 多人帳本的單人付款才使用 payer_id。
         */
        const payerUserId =
          this.ledgerType !== 'personal' &&
          this.form.type === 'expense' &&
          !this.form.is_multi_payment
            ? this.getPayerUserId()
            : null

        const transactionData = {
          ledger_id: this.ledgerId,
          type: this.form.type,
          amount,
          category_id: this.form.category_id || null,
          title: this.form.title,
          transaction_date: this.form.transaction_date,
          payer_id: payerUserId,
          payment_method_id:
            this.form.payment_method_id || null,
          note: this.form.note || null
        }

        /*
         * 編輯交易
         */
        if (
          this.isEditMode &&
          this.transactionId
        ) {
          const {
            error
          } = await supabase
            .from('transactions')
            .update(transactionData)
            .eq('id', this.transactionId)
            .eq('ledger_id', this.ledgerId)

          if (error) {
            throw error
          }

          if (this.ledgerType !== 'personal') {
            await this.saveTransactionPayments(
              this.transactionId
            )

            await this.saveTransactionSplits(
              this.transactionId
            )
          }
          else {
            await this.deleteTransactionPayments(
              this.transactionId
            )

            await this.deleteTransactionSplits(
              this.transactionId
            )
          }

          this.$router.push({
            name: 'transactions'
          })

          return
        }

        /*
         * 新增交易
         */
        transactionData.created_by = user.id

        const {
          data: insertedTransaction,
          error
        } = await supabase
          .from('transactions')
          .insert(transactionData)
          .select('id')
          .single()

        if (error) {
          throw error
        }

        if (this.ledgerType !== 'personal') {
          await this.saveTransactionPayments(
            insertedTransaction.id
          )

          await this.saveTransactionSplits(
            insertedTransaction.id
          )
        }

        this.$router.push({
          name: 'transactions'
        })
      }
      catch (error) {
        console.error(
          'Save transaction error:',
          error
        )

        this.errorMessage =
          error.message ||
          '儲存失敗，請稍後再試。'
      }
      finally {
        this.isSaving = false
      }
    },

    async deleteTransactionPayments(transactionId) {
      const {
        error
      } = await supabase
        .from('transaction_payments')
        .delete()
        .eq('transaction_id', transactionId)

      if (error) {
        throw error
      }
    },

    async deleteTransactionSplits(transactionId) {
      const {
        error
      } = await supabase
        .from('transaction_splits')
        .delete()
        .eq('transaction_id', transactionId)

      if (error) {
        throw error
      }
    },

    async saveTransactionPayments(transactionId) {
      if (this.form.type !== 'expense') {
        return
      }

      await this.deleteTransactionPayments(
        transactionId
      )

      if (!this.form.is_multi_payment) {
        return
      }

      const selectedMembers = this.members.filter(
        member =>
          member.selected &&
          member.id &&
          Number(member.paid_amount) > 0
      )

      if (selectedMembers.length === 0) {
        throw new Error(
          '沒有有效的付款人資料。'
        )
      }

      const paymentRows = selectedMembers.map(
        member => ({
          transaction_id: transactionId,
          member_id: member.id,
          paid_amount: Number(member.paid_amount)
        })
      )

      const {
        error
      } = await supabase
        .from('transaction_payments')
        .insert(paymentRows)

      if (error) {
        throw error
      }
    },

    async saveTransactionSplits(transactionId) {
      await this.deleteTransactionSplits(
        transactionId
      )

      if (this.form.type !== 'expense') {
        return
      }

      if (this.form.split_type === 'none') {
        return
      }

      const selectedMembers = this.members.filter(
        member => member.split_selected === true
      )

      if (selectedMembers.length === 0) {
        return
      }

      const splitRows = selectedMembers.map(
        member => {
          let owedAmount = 0

          if (this.form.split_type === 'equal') {
            owedAmount =
              this.getEqualAmountForMember(member)
          }
          else if (this.form.split_type === 'custom') {
            owedAmount =
              Number(member.split_amount) || 0
          }

          if (!member.id) {
            throw new Error(
              `分帳成員「${member.display_name || '未命名使用者'}」沒有有效的 member ID。`
            )
          }

          return {
            transaction_id: transactionId,
            member_id: member.id,
            owed_amount: Number(
              owedAmount.toFixed(2)
            )
          }
        }
      )

      const {
        error
      } = await supabase
        .from('transaction_splits')
        .insert(splitRows)

      if (error) {
        throw error
      }
    },

    formatAmount(amount) {
      return Number(
        amount || 0
      ).toLocaleString(
        'zh-TW',
        {
          minimumFractionDigits: 0,
          maximumFractionDigits: 2
        }
      )
    },

    goBack() {
      if (this.isEditMode) {
        this.$router.push({
          name: 'transactions'
        })

        return
      }

      this.$router.back()
    }
  }
}
</script>

<style scoped>
.add-page {
  min-height: 100vh;
  background: #f6f7f9;
  padding-bottom: 40px;
}

.add-header {
  height: 64px;
  display: grid;
  grid-template-columns: 48px 1fr 48px;
  align-items: center;
  background: white;
  border-bottom: 1px solid #e5e7eb;
  padding: 0 12px;
}

.add-header h1 {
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

.add-content {
  width: 100%;
  max-width: 600px;
  margin: 0 auto;
  padding: 24px 16px;
  box-sizing: border-box;
}

.loading {
  padding: 50px 20px;
  text-align: center;
  color: #6b7280;
}

.type-switch {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 4px;
  background: #e9eaec;
  padding: 4px;
  border-radius: 12px;
  margin-bottom: 24px;
}

.type-switch button {
  border: none;
  background: transparent;
  border-radius: 9px;
  padding: 12px;
  font-size: 16px;
  cursor: pointer;
}

.type-switch button.active {
  background: white;
  font-weight: 600;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
}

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

.field small {
  color: #9ca3af;
  font-weight: 400;
}

.field-hint {
  color: #9ca3af;
  font-size: 12px;
}

.field input,
.field select,
.field textarea {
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
.field select:focus,
.field textarea:focus {
  border-color: #2563eb;
  box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.1);
}

.field select:disabled {
  background: #f3f4f6;
  color: #9ca3af;
}

.field textarea {
  resize: vertical;
}

.amount-input {
  display: flex;
  align-items: center;
  gap: 8px;
  background: white;
  border: 1px solid #d1d5db;
  border-radius: 10px;
  padding: 0 13px;
}

.amount-input span {
  color: #6b7280;
  font-size: 18px;
  font-weight: 600;
}

.amount-input input {
  flex: 1;
  border: none;
  outline: none;
  padding-left: 0;
}

.amount-input:focus-within {
  border-color: #2563eb;
  box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.1);
}

.payment-type,
.split-type {
  display: grid;
  gap: 8px;
}

.payment-type {
  grid-template-columns: 1fr 1fr;
}

.split-type {
  grid-template-columns: 1fr 1fr 1fr;
}

.payment-type button,
.split-type button {
  border: 1px solid #d1d5db;
  background: white;
  border-radius: 10px;
  padding: 12px;
  font-size: 14px;
  cursor: pointer;
}

.payment-type button.active,
.split-type button.active {
  border-color: #2563eb;
  background: #eff6ff;
  color: #2563eb;
  font-weight: 600;
}

.multi-payment-section {
  margin-bottom: 18px;
  padding: 18px;
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 14px;
}

.multi-payment-header {
  margin-bottom: 16px;
}

.multi-payment-title {
  color: #111827;
  font-size: 16px;
  font-weight: 600;
}

.multi-payment-description {
  margin-top: 4px;
  color: #9ca3af;
  font-size: 13px;
  line-height: 1.5;
}

.no-members {
  padding: 16px;
  text-align: center;
  color: #9ca3af;
  background: #f9fafb;
  border-radius: 10px;
}

.member-payment {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 12px 0;
  border-bottom: 1px solid #f3f4f6;
}

.member-payment:last-of-type {
  border-bottom: none;
}

.member-check {
  display: flex;
  align-items: center;
  gap: 10px;
  margin: 0;
  cursor: pointer;
}

.member-check input {
  width: 18px;
  height: 18px;
  cursor: pointer;
}

.member-name {
  color: #374151;
  font-size: 15px;
}

.member-role {
  display: inline-block;
  margin-left: 6px;
  padding: 2px 7px;
  border-radius: 999px;
  background: #f3f4f6;
  color: #6b7280;
  font-size: 11px;
}

.member-amount {
  display: flex;
  align-items: center;
  gap: 4px;
  width: 130px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  padding: 8px 10px;
  background: white;
}

.member-amount span {
  color: #6b7280;
}

.member-amount input {
  width: 100%;
  border: none;
  outline: none;
  font-size: 15px;
}

.split-amount-preview {
  color: #111827;
  font-size: 15px;
}

.payment-summary {
  margin-top: 16px;
  padding-top: 12px;
  border-top: 1px solid #e5e7eb;
}

.payment-summary-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 5px 0;
  color: #6b7280;
  font-size: 14px;
}

.payment-summary-row strong {
  color: #111827;
}

.payment-summary-row.remaining.valid strong {
  color: #047857;
}

.payment-summary-row.remaining.invalid strong {
  color: #dc2626;
}

.success-text {
  color: #047857 !important;
}

.payment-warning {
  margin-top: 12px;
  padding: 10px 12px;
  background: #fff7ed;
  border-radius: 8px;
  color: #c2410c;
  font-size: 13px;
}

.save-button {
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

.save-button:hover {
  opacity: 0.9;
}

.save-button:disabled {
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
}

@media (max-width: 600px) {
  .add-header {
    height: 60px;
  }

  .add-content {
    padding: 20px 16px;
  }

  .multi-payment-section {
    padding: 16px;
  }

  .member-amount {
    width: 110px;
  }

  .split-type button {
    padding: 11px 6px;
    font-size: 13px;
  }
}

@media (max-width: 360px) {
  .add-content {
    padding-left: 12px;
    padding-right: 12px;
  }

  .type-switch button {
    padding: 11px;
    font-size: 15px;
  }

  .member-payment {
    gap: 8px;
  }

  .member-amount {
    width: 95px;
  }

  .split-type {
    gap: 4px;
  }

  .split-type button {
    padding: 10px 4px;
    font-size: 12px;
  }
}
</style>