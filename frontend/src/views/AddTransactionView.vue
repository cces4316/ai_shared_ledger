<template>
  <div class="add-transaction-page">

    <!-- ================================================= -->
    <!-- Header -->
    <!-- ================================================= -->
    <header class="page-header">
      <button
        type="button"
        class="back-button"
        @click="$router.back()"
      >
        ←
      </button>

      <div class="header-title">
        <h1>
          {{ isEditMode ? '編輯交易' : '新增交易' }}
        </h1>

        <p v-if="ledgerName">
          {{ ledgerName }}
        </p>
      </div>
    </header>


    <!-- ================================================= -->
    <!-- Loading -->
    <!-- ================================================= -->
    <div
      v-if="isLoading"
      class="loading-container"
    >
      <div class="loading-spinner"></div>
      <p>載入中...</p>
    </div>


    <!-- ================================================= -->
    <!-- Error -->
    <!-- ================================================= -->
    <div
      v-else-if="errorMessage"
      class="error-container"
    >
      <div class="error-icon">
        ⚠️
      </div>

      <p>
        {{ errorMessage }}
      </p>

      <button
        type="button"
        class="retry-button"
        @click="initializePage"
      >
        重新載入
      </button>
    </div>


    <!-- ================================================= -->
    <!-- Main -->
    <!-- ================================================= -->
    <main
      v-else
      class="form-container"
    >

      <!-- ================================================= -->
      <!-- 收入 / 支出 -->
      <!-- ================================================= -->
      <div class="type-switch">

        <button
          type="button"
          :class="[
            'type-button',
            {
              active:
                form.type === 'expense'
            }
          ]"
          @click="changeTransactionType('expense')"
        >
          支出
        </button>

        <button
          type="button"
          :class="[
            'type-button',
            {
              active:
                form.type === 'income'
            }
          ]"
          @click="changeTransactionType('income')"
        >
          收入
        </button>

      </div>


      <!-- ================================================= -->
      <!-- 標題 -->
      <!-- ================================================= -->
      <div class="field">

        <label for="title">
          項目名稱
        </label>

        <input
          id="title"
          v-model="form.title"
          type="text"
          placeholder="例如：晚餐、交通、住宿"
        />

      </div>


      <!-- ================================================= -->
      <!-- 金額 -->
      <!-- ================================================= -->
      <div class="field">

        <label for="amount">
          金額
        </label>

        <div class="amount-input">

          <input
            id="amount"
            v-model="form.amount"
            type="number"
            min="0"
            step="0.01"
            placeholder="0"
          />

          <button
            type="button"
            class="currency-selector"
            @click="
              showCurrencyList =
                !showCurrencyList
            "
          >
            <span>
              {{ form.currency || baseCurrency }}
            </span>

            <span>
              ▼
            </span>
          </button>

        </div>


        <!-- ================================================= -->
        <!-- 幣別選單 -->
        <!-- ================================================= -->
        <div
          v-if="showCurrencyList"
          class="currency-dropdown"
        >

          <input
            v-model="currencySearch"
            type="text"
            class="currency-search"
            placeholder="搜尋幣別，例如 JPY"
            @click.stop
          />


          <button
            v-for="currency in filteredCurrencies"
            :key="currency.code"
            type="button"
            class="currency-option"
            @click="
              selectCurrency(
                currency.code
              )
            "
          >

            <span class="currency-flag">
              {{ currency.flag || '💰' }}
            </span>

            <span class="currency-code">
              {{ currency.code }}
            </span>

            <span class="currency-name">
              {{ currency.name }}
            </span>

            <span class="currency-symbol">
              {{ currency.symbol || '' }}
            </span>

          </button>


          <div
            v-if="
              filteredCurrencies.length === 0
            "
            class="currency-empty"
          >
            找不到符合的幣別
          </div>


          <button
            type="button"
            class="currency-add-button"
            @click="addCustomCurrency"
          >
            ＋ 新增自訂幣別
          </button>

        </div>


        <!-- ================================================= -->
        <!-- 匯率資訊 -->
        <!-- ================================================= -->
        <div
          v-if="
            form.currency &&
            form.currency !== baseCurrency
          "
          class="exchange-rate-info"
        >

          <div
            v-if="exchangeRateLoading"
            class="rate-loading"
          >
            正在取得匯率...
          </div>


          <template
            v-else-if="form.exchange_rate"
          >

            <div class="rate-main">

              <span>
                1 {{ form.currency }}
                ≈
                {{ formatRate(form.exchange_rate) }}
                {{ baseCurrency }}
              </span>

              <small>
                {{ rateStatus }}
              </small>

            </div>


            <div
              v-if="
                calculatedBaseAmount !== null
              "
              class="base-amount-preview"
            >
              約
              {{ baseCurrencySymbol }}
              {{ formatAmount(calculatedBaseAmount) }}
              {{ baseCurrency }}
            </div>

          </template>


          <div
            v-if="rateError"
            class="rate-error"
          >
            {{ rateError }}
          </div>

        </div>


        <!-- ================================================= -->
        <!-- 相同主要幣別 -->
        <!-- ================================================= -->
        <div
          v-else-if="
            form.currency === baseCurrency
          "
          class="base-currency-info"
        >
          使用帳本主要幣別
          {{ baseCurrency }}
        </div>

      </div>


      <!-- ================================================= -->
      <!-- 分類 -->
      <!-- ================================================= -->
      <div class="field">

        <label for="category">
          分類
        </label>

        <select
          id="category"
          v-model="form.category_id"
        >

          <option value="">
            不指定分類
          </option>

          <option
            v-for="category in categories"
            :key="category.id"
            :value="category.id"
          >
            {{ category.name }}
          </option>

        </select>

      </div>


      <!-- ================================================= -->
      <!-- 日期 -->
      <!-- ================================================= -->
      <div class="field">

        <label for="transaction-date">
          日期
        </label>

        <input
          id="transaction-date"
          v-model="form.transaction_date"
          type="date"
        />

      </div>


      <!-- ================================================= -->
      <!-- 分帳 / 家庭帳本 -->
      <!-- ================================================= -->
      <template
        v-if="
          ledgerType === 'split' ||
          ledgerType === 'family'
        "
      >

        <!-- ================================================= -->
        <!-- 付款方式：單一付款人 / 多人付款 -->
        <!-- ================================================= -->
        <div class="field">

          <label>
            付款方式
          </label>

          <div class="payment-mode-switch">

            <button
              type="button"
              :class="[
                'payment-mode-button',
                {
                  active:
                    !form.is_multi_payment
                }
              ]"
              @click="
                form.is_multi_payment = false
              "
            >
              單一付款人
            </button>

            <button
              type="button"
              :class="[
                'payment-mode-button',
                {
                  active:
                    form.is_multi_payment
                }
              ]"
              @click="
                form.is_multi_payment = true
              "
            >
              多人付款
            </button>

          </div>

        </div>


        <!-- ================================================= -->
        <!-- 單一付款人 -->
        <!-- ================================================= -->
        <div
          v-if="!form.is_multi_payment"
          class="field"
        >

          <label for="payer">
            付款人
          </label>

          <select
            id="payer"
            v-model="form.payer_id"
          >

            <option value="">
              請選擇付款人
            </option>

            <option
              v-for="member in members"
              :key="member.id"
              :value="member.id"
            >
              {{ getMemberName(member) }}
            </option>

          </select>

        </div>


        <!-- ================================================= -->
        <!-- 多人付款 -->
        <!-- ================================================= -->
        <div
          v-if="form.is_multi_payment"
          class="field"
        >

          <label>
            多人付款
          </label>

          <div class="info-box">
            多人付款功能會依實際付款金額記錄。
          </div>

          <div
            v-for="member in members"
            :key="`payment-${member.id}`"
            class="member-row"
          >

            <div class="member-name">
              {{ getMemberName(member) }}
            </div>

            <input
              v-model="
                multiPaymentAmounts[
                  member.id
                ]
              "
              type="number"
              min="0"
              step="0.01"
              placeholder="0"
            />

          </div>

          <div class="summary-row">
            <span>
              已付款
            </span>

            <strong>
              {{ currencySymbol }}
              {{ formatAmount(totalMultiPayment) }}
              {{ form.currency }}
            </strong>
          </div>

        </div>


        <!-- ================================================= -->
        <!-- 分帳方式 -->
        <!-- ================================================= -->
        <div class="field">

          <label>
            分帳方式
          </label>

          <div class="split-type-list">

            <button
              type="button"
              :class="[
                'split-type-button',
                {
                  active:
                    form.split_type === 'none'
                }
              ]"
              @click="
                form.split_type = 'none'
              "
            >
              不分帳
            </button>

            <button
              type="button"
              :class="[
                'split-type-button',
                {
                  active:
                    form.split_type === 'equal'
                }
              ]"
              @click="
                form.split_type = 'equal'
              "
            >
              平均分帳
            </button>

            <button
              type="button"
              :class="[
                'split-type-button',
                {
                  active:
                    form.split_type === 'custom'
                }
              ]"
              @click="
                form.split_type = 'custom'
              "
            >
              自訂分帳
            </button>

          </div>

        </div>


        <!-- ================================================= -->
        <!-- 平均分帳 -->
        <!-- ================================================= -->
        <div
          v-if="
            form.split_type === 'equal'
          "
          class="field"
        >

          <label>
            分帳成員
          </label>

          <div class="member-selection">

            <label
              v-for="member in members"
              :key="`equal-${member.id}`"
              class="checkbox-row"
            >

              <input
                v-model="selectedSplitMembers"
                type="checkbox"
                :value="member.id"
              />

              <span>
                {{ getMemberName(member) }}
              </span>

            </label>

          </div>


          <div
            v-if="
              selectedSplitMembers.length > 0 &&
              form.amount
            "
            class="split-preview"
          >

            每人約：

            <strong>
              {{ currencySymbol }}
              {{
                formatAmount(
                  equalSplitAmount
                )
              }}
              {{ form.currency }}
            </strong>

          </div>

        </div>


        <!-- ================================================= -->
        <!-- 自訂分帳 -->
        <!-- ================================================= -->
        <div
          v-if="
            form.split_type === 'custom'
          "
          class="field"
        >

          <label>
            自訂分帳金額
          </label>

          <div
            v-for="member in members"
            :key="`custom-${member.id}`"
            class="member-row"
          >

            <div class="member-name">
              {{ getMemberName(member) }}
            </div>

            <input
              v-model="
                customSplitAmounts[
                  member.id
                ]
              "
              type="number"
              min="0"
              step="0.01"
              placeholder="0"
            />

          </div>


          <div class="summary-row">

            <span>
              分帳總額
            </span>

            <strong>
              {{ currencySymbol }}
              {{ formatAmount(totalCustomSplit) }}
              {{ form.currency }}
            </strong>

          </div>


          <div
            :class="[
              'split-validation',
              {
                valid:
                  isCustomSplitValid,
                invalid:
                  !isCustomSplitValid
              }
            ]"
          >
            {{
              customSplitDifference === 0
                ? '✓ 分帳金額正確'
                : `尚差 ${currencySymbol}${formatAmount(Math.abs(customSplitDifference))} ${form.currency}`
            }}
          </div>

        </div>

      </template>


      <!-- ================================================= -->
      <!-- 個人帳本付款方式 -->
      <!-- ================================================= -->
      <div
        v-if="
          ledgerType === 'personal'
        "
        class="field"
      >

        <label for="payment-method">
          付款方式
        </label>

        <select
          id="payment-method"
          v-model="
            form.payment_method_id
          "
        >

          <option value="">
            不指定付款方式
          </option>

          <option
            v-for="method in paymentMethods"
            :key="method.id"
            :value="method.id"
          >
            {{ method.name }}
          </option>

        </select>

      </div>


      <!-- ================================================= -->
      <!-- 分帳 / 家庭帳本付款方式 -->
      <!-- ================================================= -->
      <div
        v-else
        class="field"
      >

        <label for="payment-method">
          付款方式
        </label>

        <select
          id="payment-method"
          v-model="
            form.payment_method_id
          "
        >

          <option value="">
            不指定付款方式
          </option>

          <option
            v-for="method in paymentMethods"
            :key="method.id"
            :value="method.id"
          >
            {{ method.name }}
          </option>

        </select>

      </div>


      <!-- ================================================= -->
      <!-- 備註 -->
      <!-- ================================================= -->
      <div class="field">

        <label for="note">
          備註
        </label>

        <textarea
          id="note"
          v-model="form.note"
          rows="3"
          placeholder="可以輸入其他備註"
        ></textarea>

      </div>


      <!-- ================================================= -->
      <!-- 儲存前匯率提示 -->
      <!-- ================================================= -->
      <div
        v-if="
          form.currency !== baseCurrency &&
          form.exchange_rate
        "
        class="save-rate-info"
      >

        <div>
          本筆交易匯率
        </div>

        <strong>
          1 {{ form.currency }}
          =
          {{ formatRate(form.exchange_rate) }}
          {{ baseCurrency }}
        </strong>

        <small>
          儲存後會固定此匯率，不會因未來匯率變動而改變。
        </small>

      </div>


      <!-- ================================================= -->
      <!-- 儲存 -->
      <!-- ================================================= -->
      <button
        type="button"
        class="save-button"
        :disabled="
          isSaving ||
          exchangeRateLoading
        "
        @click="saveTransaction"
      >

        <span v-if="isSaving">
          儲存中...
        </span>

        <span v-else>
          {{ isEditMode ? '儲存修改' : '儲存交易' }}
        </span>

      </button>

    </main>

  </div>
</template>


<script>
import { supabase } from '../lib/supabase'

export default {

  name: 'AddTransactionView',

  data() {
    return {

      // ==================================================
      // Page
      // ==================================================
      isLoading: true,
      isEditMode: false,
      transactionId: null,
      isSaving: false,

      errorMessage: '',

      // ==================================================
      // Ledger
      // ==================================================
      ledgerId: null,
      ledgerName: '',
      ledgerType: 'personal',

      // 帳本主要幣別
      baseCurrency: 'TWD',

      // ==================================================
      // Currency
      // ==================================================
      currencies: [],

      showCurrencyList: false,

      currencySearch: '',

      exchangeRateLoading: false,

      rateStatus: '',

      rateSource: '',

      rateError: '',

      // ==================================================
      // Offline fallback
      //
      // 注意：
      // 這些不是即時匯率，只是完全離線時的保底值。
      // ==================================================
      offlineDefaultRatesToTWD: {

        TWD: 1,

        JPY: 0.20,

        USD: 32,

        EUR: 37,

        KRW: 0.022,

        HKD: 4.1,

        SGD: 25,

        CNY: 4.45,

        THB: 0.95,

        GBP: 43,

        AUD: 21.5,

        CAD: 23

      },

      // ==================================================
      // Form
      // ==================================================
      form: {

        type: 'expense',

        title: '',

        amount: '',

        category_id: '',

        transaction_date:
          this.getToday(),

        payer_id: '',

        payment_method_id: '',

        note: '',

        // 多人付款
        is_multi_payment: false,

        // none / equal / custom
        split_type: 'none',

        // 交易幣別
        currency: 'TWD',

        // 交易幣別 → 帳本主要幣別
        exchange_rate: 1,

        // 換算後主要幣別金額
        base_amount: ''

      },

      // ==================================================
      // Data
      // ==================================================
      categories: [],

      members: [],

      paymentMethods: [],

      // ==================================================
      // Split
      // ==================================================
      selectedSplitMembers: [],

      customSplitAmounts: {},

      multiPaymentAmounts: {},

      // ==================================================
      // Transaction data
      // ==================================================
      transactionPayments: [],

      transactionSplits: []

    }
  },


  // ====================================================
  // Computed
  // ====================================================
  computed: {

    // ==================================================
    // 幣別搜尋
    // ==================================================
    filteredCurrencies() {

      const keyword =
        this.currencySearch
          .trim()
          .toLowerCase()

      if (!keyword) {
        return this.currencies
      }

      return this.currencies.filter(
        currency => {

          return (
            currency.code
              .toLowerCase()
              .includes(keyword)

            ||

            (currency.name || '')
              .toLowerCase()
              .includes(keyword)
          )

        }
      )
    },


    // ==================================================
    // 選擇的幣別
    // ==================================================
    selectedCurrencyInfo() {

      return (
        this.currencies.find(
          currency =>
            currency.code ===
            this.form.currency
        ) || null
      )
    },


    // ==================================================
    // 交易幣別符號
    // ==================================================
    currencySymbol() {

      return (
        this.selectedCurrencyInfo?.symbol ||
        this.form.currency ||
        ''
      )
    },


    // ==================================================
    // Base currency info
    // ==================================================
    baseCurrencyInfo() {

      return (
        this.currencies.find(
          currency =>
            currency.code ===
            this.baseCurrency
        ) || null
      )
    },


    // ==================================================
    // Base currency symbol
    // ==================================================
    baseCurrencySymbol() {

      return (
        this.baseCurrencyInfo?.symbol ||
        this.baseCurrency ||
        ''
      )
    },


    // ==================================================
    // 換算後金額
    // ==================================================
    calculatedBaseAmount() {

      const amount =
        Number(this.form.amount)

      const rate =
        Number(this.form.exchange_rate)

      if (
        !Number.isFinite(amount) ||
        !Number.isFinite(rate) ||
        amount < 0 ||
        rate <= 0
      ) {
        return null
      }

      return Number(
        (
          amount * rate
        ).toFixed(2)
      )
    },


    // ==================================================
    // 多人付款總額
    // ==================================================
    totalMultiPayment() {

      return Object.values(
        this.multiPaymentAmounts
      ).reduce(
        (sum, value) => {

          const amount =
            Number(value) || 0

          return sum + amount

        },
        0
      )
    },


    // ==================================================
    // 平均分帳金額
    // ==================================================
    equalSplitAmount() {

      const amount =
        Number(this.form.amount)

      const count =
        this.selectedSplitMembers.length

      if (
        !amount ||
        count === 0
      ) {
        return 0
      }

      return Number(
        (
          amount / count
        ).toFixed(2)
      )
    },


    // ==================================================
    // 自訂分帳總額
    // ==================================================
    totalCustomSplit() {

      return Object.values(
        this.customSplitAmounts
      ).reduce(
        (sum, value) => {

          return (
            sum +
            (Number(value) || 0)
          )

        },
        0
      )
    },


    // ==================================================
    // 自訂分帳差額
    // ==================================================
    customSplitDifference() {

      const amount =
        Number(this.form.amount) || 0

      return Number(
        (
          amount -
          this.totalCustomSplit
        ).toFixed(2)
      )
    },


    // ==================================================
    // 自訂分帳是否正確
    // ==================================================
    isCustomSplitValid() {

      return (
        Math.abs(
          this.customSplitDifference
        ) < 0.01
      )
    }

  },


  // ====================================================
  // Mounted
  // ====================================================
  async mounted() {
    const editId = this.$route.query?.edit

    console.log('編輯交易 query:', this.$route.query)
    console.log('編輯交易 id:', editId)

    if (editId) {
      this.isEditMode = true
      this.transactionId = editId
    }

    await this.initializePage()
  },


  // ====================================================
  // Methods
  // ====================================================
  methods: {

    // ==================================================
    // 今天日期
    // ==================================================
    getToday() {

      const date =
        new Date()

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


    // ==================================================
    // 初始化
    // ==================================================
    async initializePage() {

      try {

        this.isLoading = true

        this.errorMessage = ''

        const {
          data: {
            user
          },
          error: userError
        } =
          await supabase.auth.getUser()

        if (userError) {
          throw userError
        }

        if (!user) {

          this.$router.push('/login')

          return
        }


        // ==============================================
        // 載入帳本
        // ==============================================
        await this.loadLedger(
          user.id
        )


        // ==============================================
        // 載入幣別
        // ==============================================
        await this.loadCurrencies()


        // ==============================================
        // 新增模式預設帳本主要幣別
        // ==============================================
        if (
          !this.isEditMode
        ) {

          this.form.currency =
            this.baseCurrency

          this.form.exchange_rate =
            1

          this.form.base_amount =
            ''

        }


        // ==============================================
        // 載入其他資料
        // ==============================================
        await Promise.all([

          this.loadCategories(),

          this.loadMembers(),

          this.loadPaymentMethods()

        ])


        // ==============================================
        // 初始化分帳資料
        // ==============================================
        this.initializeMemberAmounts()


        // ==============================================
        // 編輯模式
        // ==============================================
        if (
          this.isEditMode &&
          this.transactionId
        ) {

          await this.loadTransaction(
            this.transactionId
          )

          await this.loadTransactionPayments(
            this.transactionId
          )

          await this.loadTransactionSplits(
            this.transactionId
          )

        }

      } catch (error) {

        console.error(
          'initializePage error:',
          error
        )

        this.errorMessage =
          error.message ||
          '頁面初始化失敗'

      } finally {

        this.isLoading = false

      }
    },


    // ==================================================
    // 載入帳本
    // ==================================================
    async loadLedger(userId) {

      // ==============================================
      // 先找使用者擁有的帳本
      // ==============================================
      const {
        data: ownedLedger,
        error: ownedError
      } =
        await supabase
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
            userId
          )
          .order(
            'updated_at',
            {
              ascending: false
            }
          )
          .limit(1)
          .maybeSingle()

      if (ownedError) {
        throw ownedError
      }


      // ==============================================
      // 如果有目前帳本 localStorage
      // ==============================================
      const currentLedgerId =
        localStorage.getItem(
          'currentLedgerId'
        )

      let ledger = null


      if (currentLedgerId) {

        const {
          data,
          error
        } =
          await supabase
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

        if (!error && data) {

          // 確認使用者有權限
          const isOwner =
            data.owner_id === userId

          let isMember = false

          if (!isOwner) {

            const {
              data: member
            } =
              await supabase
                .from('ledger_members')
                .select('id')
                .eq(
                  'ledger_id',
                  data.id
                )
                .eq(
                  'user_id',
                  userId
                )
                .maybeSingle()

            isMember =
              !!member
          }

          if (
            isOwner ||
            isMember
          ) {
            ledger = data
          }
        }
      }


      // ==============================================
      // 沒有目前帳本 → 擁有的第一本
      // ==============================================
      if (!ledger && ownedLedger) {

        ledger = ownedLedger

      }


      // ==============================================
      // 還是沒有 → 找會員帳本
      // ==============================================
      if (!ledger) {

        const {
          data: memberData,
          error: memberError
        } =
          await supabase
            .from('ledger_members')
            .select(`
              ledger_id
            `)
            .eq(
              'user_id',
              userId
            )
            .limit(1)
            .maybeSingle()

        if (
          !memberError &&
          memberData
        ) {

          const {
            data
          } =
            await supabase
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

          if (data) {
            ledger = data
          }
        }
      }


      // ==============================================
      // 找不到帳本
      // ==============================================
      if (!ledger) {

        throw new Error(
          '目前沒有可使用的帳本，請先建立帳本。'
        )
      }


      // ==============================================
      // 設定目前帳本
      // ==============================================
      this.ledgerId =
        ledger.id

      this.ledgerName =
        ledger.name

      this.ledgerType =
        ledger.type


      // ==============================================
      // 主要幣別
      //
      // base_currency 是新的正式欄位
      // currency 只是舊資料 fallback
      // ==============================================
      this.baseCurrency =
        (
          ledger.base_currency ||
          ledger.currency ||
          'TWD'
        ).toUpperCase()


      // 儲存目前帳本
      localStorage.setItem(
        'currentLedgerId',
        ledger.id
      )

      localStorage.setItem(
        'currentLedgerName',
        ledger.name
      )
    },


    // ==================================================
    // 載入幣別
    // ==================================================
    async loadCurrencies() {

      const {
        data,
        error
      } =
        await supabase
          .from('currencies')
          .select(`
            code,
            name,
            symbol,
            flag,
            decimal_places,
            is_custom,
            is_active
          `)
          .eq(
            'is_active',
            true
          )
          .order(
            'is_custom',
            {
              ascending: true
            }
          )
          .order(
            'code',
            {
              ascending: true
            }
          )

      if (error) {
        throw error
      }


      this.currencies =
        data || []

      console.log('載入的幣別:', this.currencies)
      // ==============================================
      // 確保 base currency 存在
      // ==============================================
      const baseExists =
        this.currencies.some(
          currency =>
            currency.code ===
            this.baseCurrency
        )


      if (
        !baseExists &&
        this.baseCurrency
      ) {

        this.currencies.unshift({

          code:
            this.baseCurrency,

          name:
            this.baseCurrency,

          symbol:
            '',

          flag:
            '💰',

          decimal_places:
            2,

          is_custom:
            true,

          is_active:
            true

        })

      }


      if (
        !this.form.currency
      ) {

        this.form.currency =
          this.baseCurrency

      }
    },


    // ==================================================
    // 選擇幣別
    // ==================================================
    async selectCurrency(code) {

      this.form.currency =
        code.toUpperCase()

      this.showCurrencyList =
        false

      this.currencySearch =
        ''

      await this.updateExchangeRate()
    },


    // ==================================================
    // 取得線上匯率
    // ==================================================
    async fetchOnlineExchangeRate(
      from,
      to
    ) {

      const url =
        `https://api.frankfurter.dev/v2/rate/` +
        `${encodeURIComponent(from.toLowerCase())}/` +
        `${encodeURIComponent(to.toLowerCase())}`


      const response =
        await fetch(url)


      if (!response.ok) {

        throw new Error(
          '無法取得線上匯率'
        )
      }


      const data =
        await response.json()


      const rate =
        Number(data.rate)


      if (
        !Number.isFinite(rate) ||
        rate <= 0
      ) {

        throw new Error(
          '取得的匯率無效'
        )
      }


      return {

        rate,

        date:
          data.date

      }
    },


    // ==================================================
    // LocalStorage 匯率 Key
    // ==================================================
    getExchangeRateCacheKey(
      from,
      to
    ) {

      return (
        `exchangeRate:` +
        `${from.toUpperCase()}:` +
        `${to.toUpperCase()}`
      )
    },


    // ==================================================
    // 讀取本機快取
    // ==================================================
    getCachedExchangeRate(
      from,
      to
    ) {

      const key =
        this.getExchangeRateCacheKey(
          from,
          to
        )


      const raw =
        localStorage.getItem(key)


      if (!raw) {
        return null
      }


      try {

        const data =
          JSON.parse(raw)


        const rate =
          Number(data.rate)


        if (
          Number.isFinite(rate) &&
          rate > 0
        ) {

          return {

            rate,

            date:
              data.date || null,

            source:
              data.source ||
              'local'

          }

        }

      } catch (error) {

        console.warn(
          '讀取匯率快取失敗:',
          error
        )

      }


      return null
    },


    // ==================================================
    // 儲存本機匯率
    // ==================================================
    cacheExchangeRate(
      from,
      to,
      rate,
      date,
      source = 'frankfurter'
    ) {

      const key =
        this.getExchangeRateCacheKey(
          from,
          to
        )


      localStorage.setItem(

        key,

        JSON.stringify({

          rate,

          date,

          source

        })

      )
    },


    // ==================================================
    // Supabase 最近匯率
    // ==================================================
    async getDatabaseExchangeRate(
      from,
      to
    ) {

      const {
        data,
        error
      } =
        await supabase
          .from('exchange_rates')
          .select(`
            rate,
            rate_date,
            source
          `)
          .eq(
            'from_currency',
            from
          )
          .eq(
            'to_currency',
            to
          )
          .order(
            'rate_date',
            {
              ascending: false
            }
          )
          .limit(1)
          .maybeSingle()


      if (error) {

        console.warn(
          '讀取資料庫匯率失敗:',
          error
        )

        return null
      }


      if (
        !data ||
        !Number.isFinite(
          Number(data.rate)
        ) ||
        Number(data.rate) <= 0
      ) {

        return null
      }


      return {

        rate:
          Number(data.rate),

        date:
          data.rate_date,

        source:
          data.source ||
          'database'

      }
    },


    // ==================================================
    // 儲存 Supabase 匯率
    // ==================================================
    async saveExchangeRateToDatabase(
      from,
      to,
      rate,
      date
    ) {

      try {

        const {
          error
        } =
          await supabase
            .from('exchange_rates')
            .upsert(

              {

                from_currency:
                  from,

                to_currency:
                  to,

                rate,

                rate_date:
                  date,

                source:
                  'frankfurter'

              },

              {

                onConflict:
                  'from_currency,to_currency,rate_date'

              }

            )


        if (error) {

          console.warn(
            '儲存匯率到資料庫失敗:',
            error
          )

        }

      } catch (error) {

        console.warn(
          '儲存匯率發生錯誤:',
          error
        )

      }
    },


    // ==================================================
    // 自訂幣別離線匯率
    // 1 自訂幣別 = 幾 TWD
    // ==================================================
    getCustomDefaultRateToTWD(
      code
    ) {

      const key =
        `defaultRateToTWD:${code}`


      const raw =
        localStorage.getItem(key)


      if (!raw) {
        return null
      }


      const rate =
        Number(raw)


      if (
        Number.isFinite(rate) &&
        rate > 0
      ) {

        return rate
      }


      return null
    },


    // ==================================================
    // 幣別 → TWD
    // ==================================================
    getOfflineRateToTWD(
      code
    ) {

      const upperCode =
        code.toUpperCase()


      // 系統預設
      if (
        Object.prototype.hasOwnProperty.call(
          this.offlineDefaultRatesToTWD,
          upperCode
        )
      ) {

        return Number(
          this.offlineDefaultRatesToTWD[
            upperCode
          ]
        )
      }


      // 自訂幣別
      return this.getCustomDefaultRateToTWD(
        upperCode
      )
    },


    // ==================================================
    // 使用 TWD 作為中間幣別
    //
    // from → TWD
    // to   → TWD
    //
    // from → to
    // =
    // fromToTWD / toToTWD
    // ==================================================
    getOfflineCrossRate(
      from,
      to
    ) {

      const fromToTWD =
        this.getOfflineRateToTWD(
          from
        )


      const toToTWD =
        this.getOfflineRateToTWD(
          to
        )


      if (
        !fromToTWD ||
        !toToTWD
      ) {

        return null
      }


      return (
        fromToTWD /
        toToTWD
      )
    },


    // ==================================================
    // 更新匯率
    //
    // 優先順序：
    //
    // 1. 相同幣別
    // 2. Online API
    // 3. LocalStorage
    // 4. Supabase
    // 5. 離線預設
    //
    // ==================================================
    async updateExchangeRate() {

      const from =
        (
          this.form.currency ||
          this.baseCurrency
        ).toUpperCase()


      const to =
        (
          this.baseCurrency ||
          'TWD'
        ).toUpperCase()


      this.rateError = ''

      this.rateStatus = ''

      this.rateSource = ''


      // ==============================================
      // 相同幣別
      // ==============================================
      if (from === to) {

        this.form.exchange_rate =
          1

        this.rateStatus =
          '與帳本主要幣別相同'

        this.rateSource =
          'same'

        return
      }


      this.exchangeRateLoading =
        true


      try {

        // ============================================
        // 1. Online API
        // ============================================
        try {

          const onlineRate =
            await this.fetchOnlineExchangeRate(
              from,
              to
            )


          this.form.exchange_rate =
            onlineRate.rate


          this.rateStatus =
            `線上匯率 ${
              onlineRate.date || ''
            }`


          this.rateSource =
            'online'


          // LocalStorage
          this.cacheExchangeRate(

            from,

            to,

            onlineRate.rate,

            onlineRate.date,

            'frankfurter'

          )


          // Supabase
          await this.saveExchangeRateToDatabase(

            from,

            to,

            onlineRate.rate,

            onlineRate.date

          )


          return

        } catch (onlineError) {

          console.warn(
            '線上匯率取得失敗:',
            onlineError
          )

        }


        // ============================================
        // 2. LocalStorage
        // ============================================
        const cachedRate =
          this.getCachedExchangeRate(
            from,
            to
          )


        if (cachedRate) {

          this.form.exchange_rate =
            cachedRate.rate


          this.rateStatus =
            `使用本機快取 ${
              cachedRate.date
                ? `(${cachedRate.date})`
                : ''
            }`


          this.rateSource =
            'cache'


          return
        }


        // ============================================
        // 3. LocalStorage 反向匯率
        // ============================================
        const reverseRate =
          this.getCachedExchangeRate(
            to,
            from
          )


        if (reverseRate) {

          const rate =
            1 /
            reverseRate.rate


          this.form.exchange_rate =
            rate


          this.rateStatus =
            '使用本機反向匯率'


          this.rateSource =
            'cache-inverse'


          return
        }


        // ============================================
        // 4. Supabase
        // ============================================
        const databaseRate =
          await this.getDatabaseExchangeRate(
            from,
            to
          )


        if (databaseRate) {

          this.form.exchange_rate =
            databaseRate.rate


          this.rateStatus =
            `使用資料庫匯率 ${
              databaseRate.date
                ? `(${databaseRate.date})`
                : ''
            }`


          this.rateSource =
            'database'


          return
        }


        // ============================================
        // 5. Supabase 反向匯率
        // ============================================
        const databaseReverseRate =
          await this.getDatabaseExchangeRate(
            to,
            from
          )


        if (databaseReverseRate) {

          const rate =
            1 /
            databaseReverseRate.rate


          this.form.exchange_rate =
            rate


          this.rateStatus =
            '使用資料庫反向匯率'


          this.rateSource =
            'database-inverse'


          return
        }


        // ============================================
        // 6. 離線交叉匯率
        // ============================================
        const offlineCrossRate =
          this.getOfflineCrossRate(
            from,
            to
          )


        if (offlineCrossRate) {

          this.form.exchange_rate =
            offlineCrossRate


          this.rateStatus =
            '離線預設匯率'


          this.rateSource =
            'offline'


          return
        }


        // ============================================
        // 7. 找不到
        // ============================================
        this.form.exchange_rate =
          ''


        this.rateError =
          `目前沒有 ${from} → ${to} 的匯率資料，請確認網路或設定自訂幣別匯率。`

      } finally {

        this.exchangeRateLoading =
          false

      }
    },


    // ==================================================
    // 新增自訂幣別
    // ==================================================
    async addCustomCurrency() {

      const codeInput =
        window.prompt(
          '請輸入幣別代碼，例如 ABC'
        )


      if (!codeInput) {
        return
      }


      const code =
        codeInput
          .trim()
          .toUpperCase()


      if (
        !/^[A-Z]{3}$/.test(code)
      ) {

        alert(
          '幣別代碼必須是 3 個英文字母，例如 ABC'
        )

        return
      }


      // ==============================================
      // 檢查是否已存在
      // ==============================================
      const exists =
        this.currencies.some(
          currency =>
            currency.code === code
        )


      if (exists) {

        alert(
          `${code} 已經存在`
        )

        return
      }


      const name =
        window.prompt(
          '請輸入幣別名稱'
        )


      if (!name) {
        return
      }


      const symbol =
        window.prompt(
          '請輸入幣別符號，例如 $、¥、₱',
          ''
        ) || ''


      const defaultRateInput =
        window.prompt(
          `請輸入離線預設匯率\n1 ${code} = 幾 TWD？`,
          ''
        )


      const defaultRate =
        Number(defaultRateInput)


      if (
        !Number.isFinite(
          defaultRate
        ) ||
        defaultRate <= 0
      ) {

        alert(
          '請輸入大於 0 的匯率'
        )

        return
      }


      try {

        const {
          data: {
            user
          }
        } =
          await supabase.auth.getUser()


        if (!user) {

          alert(
            '請先登入'
          )

          return
        }


        // ==========================================
        // 寫入 currencies
        // ==========================================
        const {
          error
        } =
          await supabase
            .from('currencies')
            .insert({

              code,

              name:
                name.trim(),

              symbol:
                symbol.trim(),

              flag:
                '💰',

              decimal_places:
                2,

              is_custom:
                true,

              is_active:
                true,

              created_by:
                user.id

            })


        if (error) {
          throw error
        }


        // ==========================================
        // 儲存離線匯率
        // ==========================================
        localStorage.setItem(

          `defaultRateToTWD:${code}`,

          String(defaultRate)

        )


        // ==========================================
        // 重新載入
        // ==========================================
        await this.loadCurrencies()


        // 自動選擇
        await this.selectCurrency(
          code
        )


        alert(
          `已新增 ${code}`
        )

      } catch (error) {

        console.error(
          '新增自訂幣別失敗:',
          error
        )


        alert(
          error.message ||
          '新增自訂幣別失敗'
        )
      }
    },


    // ==================================================
    // 初始化成員金額
    // ==================================================
    initializeMemberAmounts() {

      this.members.forEach(
        member => {

          if (
            this.multiPaymentAmounts[
              member.id
            ] === undefined
          ) {

            this.multiPaymentAmounts[member.id] = ''

          }


          if (
            this.customSplitAmounts[
              member.id
            ] === undefined
          ) {

            this.customSplitAmounts[member.id] = ''

          }

        }
      )
    },


    // ==================================================
    // 取得成員名稱
    // ==================================================
    getMemberName(member) {

      return (
        member.name ||
        member.display_name ||
        member.email ||
        '未命名成員'
      )
    },


    // ==================================================
    // 載入分類
    // ==================================================
    async loadCategories() {
          const { data, error } = await supabase
            .from('categories')
            .select('id, name, type')
            .eq('type', this.form.type)
            .eq('is_active', true)
            .order('sort_order', { ascending: true })

          if (error) {
            console.error('載入分類失敗:', error)
            return
          }

          this.categories = data || []
        },async changeTransactionType(type) {
      this.form.type = type
      this.form.category_id = ''

      await this.loadCategories()

      if (type === 'income') {
        this.form.payer_id = ''
        this.form.is_multi_payment = false
        this.form.split_type = 'none'
      }
    },


    // ==================================================
    // 載入成員
    // ==================================================
    async loadMembers() {

      const {
        data,
        error
      } =
        await supabase
          .from('ledger_members')
          .select('*')
          .eq(
            'ledger_id',
            this.ledgerId
          )


      if (error) {
        throw error
      }


      this.members =
        data || []


      this.initializeMemberAmounts()
    },


    // ==================================================
    // 載入付款方式
    // ==================================================
    async loadPaymentMethods() {

      const {
        data,
        error
      } =
        await supabase
          .from('payment_methods')
          .select('*')
          .order(
            'name',
            {
              ascending: true
            }
          )


      if (error) {
        throw error
      }


      this.paymentMethods =
        data || []
    },


    // ==================================================
    // 載入交易
    // ==================================================
    async loadTransaction(
      transactionId
    ) {

      const {
        data,
        error
      } =
        await supabase
          .from('transactions')
          .select(`
            id,
            ledger_id,
            type,
            amount,
            currency,
            exchange_rate,
            base_amount,
            category_id,
            title,
            transaction_date,
            payer_id,
            payment_method_id,
            note
          `)
          .eq(
            'id',
            transactionId
          )
          .single()


      if (error) {
        throw error
      }


      if (!data) {

        throw new Error(
          '找不到這筆交易'
        )
      }


      // ==============================================
      // 確認帳本
      // ==============================================
      if (
        data.ledger_id !==
        this.ledgerId
      ) {

        throw new Error(
          '這筆交易不屬於目前帳本'
        )
      }

      console.log('編輯交易資料:', data)


      // ==============================================
      // 填入表單
      // ==============================================
      
      
      this.form.type =
        data.type || 'expense'


      this.form.amount =
        data.amount


      // ==============================================
      // 歷史交易使用儲存的幣別
      // ==============================================
      this.form.currency =
        (
          data.currency ||
          this.baseCurrency
        ).toUpperCase()


      // ==============================================
      // 歷史交易使用儲存的匯率
      // ==============================================
      this.form.exchange_rate =
        Number(
          data.exchange_rate
        ) || 1


      this.form.base_amount =
        data.base_amount ||
        ''


      this.form.category_id =
        data.category_id ||
        ''


      this.form.title =
        data.title ||
        ''


      this.form.transaction_date =
        data.transaction_date ||
        this.getToday()


      this.form.payer_id =
        data.payer_id ||
        ''


      this.form.payment_method_id =
        data.payment_method_id ||
        ''


      this.form.note =
        data.note ||
        ''
    },


    // ==================================================
    // 載入付款資料
    // ==================================================
    async loadTransactionPayments(
      transactionId
    ) {

      try {

        const {
          data,
          error
        } =
          await supabase
            .from('transaction_payments')
            .select('*')
            .eq(
              'transaction_id',
              transactionId
            )


        if (error) {

          console.warn(
            '載入付款資料失敗:',
            error
          )

          return
        }


        this.transactionPayments =
          data || []


        if (
          this.transactionPayments.length >
          1
        ) {

          this.form.is_multi_payment =
            true


          this.transactionPayments.forEach(
            payment => {

              if (
                payment.member_id
              ) {

                this.multiPaymentAmounts[
                  payment.member_id
                ] = payment.paid_amount || ''

              }

            }
          )

        }

      } catch (error) {

        console.warn(
          'loadTransactionPayments error:',
          error
        )

      }
    },


    // ==================================================
    // 載入分帳資料
    // ==================================================
    async loadTransactionSplits(
      transactionId
    ) {

      try {

        const {
          data,
          error
        } =
          await supabase
            .from('transaction_splits')
            .select('*')
            .eq(
              'transaction_id',
              transactionId
            )


        if (error) {

          console.warn(
            '載入分帳資料失敗:',
            error
          )

          return
        }


        this.transactionSplits =
          data || []


        if (
          this.transactionSplits.length === 0
        ) {

          this.form.split_type =
            'none'

          return
        }


        this.selectedSplitMembers =
          this.transactionSplits.map(
            split =>
              split.member_id
          )


        // ==========================================
        // 判斷是否平均
        // ==========================================
        const amounts =
          this.transactionSplits.map(
            split =>
              Number(
                split.owed_amount
              )
          )


        const firstAmount =
          amounts[0]


        const isEqual =
          amounts.every(
            amount =>
              Math.abs(
                amount -
                firstAmount
              ) < 0.01
          )


        if (isEqual) {

          this.form.split_type =
            'equal'

        } else {

          this.form.split_type =
            'custom'

        }


        // ==========================================
        // 填入自訂金額
        // ==========================================
        this.transactionSplits.forEach(
          split => {

            this.customSplitAmounts[
              split.member_id
            ] = split.owed_amount

          }
        )

      } catch (error) {

        console.warn(
          'loadTransactionSplits error:',
          error
        )

      }
    },


    // ==================================================
    // 格式化金額
    // ==================================================
    formatAmount(
      amount
    ) {

      const number =
        Number(amount)


      if (
        !Number.isFinite(number)
      ) {

        return '0.00'
      }


      return number.toLocaleString(
        'zh-TW',
        {
          minimumFractionDigits: 2,
          maximumFractionDigits: 2
        }
      )
    },


    // ==================================================
    // 格式化匯率
    // ==================================================
    formatRate(
      rate
    ) {

      const number =
        Number(rate)


      if (
        !Number.isFinite(number)
      ) {

        return '-'
      }


      if (
        number >= 100
      ) {

        return number.toFixed(2)
      }


      if (
        number >= 1
      ) {

        return number.toFixed(4)
      }


      return number.toFixed(6)
    },


    // ==================================================
    // 建立分帳資料
    // ==================================================
    buildSplitRows(
      transactionId,
      amount,
      exchangeRate
    ) {

      const rows = []


      // ==============================================
      // 不分帳
      // ==============================================
      if (
        this.form.split_type ===
        'none'
      ) {

        return rows
      }


      // ==============================================
      // 平均分帳
      // ==============================================
      if (
        this.form.split_type ===
        'equal'
      ) {

        const members =
          this.selectedSplitMembers


        if (
          members.length === 0
        ) {

          throw new Error(
            '請至少選擇一位分帳成員'
          )
        }


        const count =
          members.length


        const eachAmount =
          Number(
            (
              amount / count
            ).toFixed(2)
          )


        let total =
          0


        members.forEach(
          (
            memberId,
            index
          ) => {

            let owedAmount =
              eachAmount


            // ======================================
            // 最後一人補差額
            // 避免 100 / 3 = 33.33 × 3 = 99.99
            // ======================================
            if (
              index ===
              count - 1
            ) {

              owedAmount =
                Number(
                  (
                    amount -
                    total
                  ).toFixed(2)
                )

            }


            total +=
              owedAmount


            rows.push({

              transaction_id:
                transactionId,

              member_id:
                memberId,

              owed_amount:
                owedAmount,

              base_owed_amount:
                Number(
                  (
                    owedAmount *
                    exchangeRate
                  ).toFixed(2)
                )

            })

          }
        )

      }


      // ==============================================
      // 自訂分帳
      // ==============================================
      if (
        this.form.split_type ===
        'custom'
      ) {

        if (
          !this.isCustomSplitValid
        ) {

          throw new Error(
            '自訂分帳金額與交易總額不一致'
          )
        }


        Object.entries(
          this.customSplitAmounts
        ).forEach(
          (
            [
              memberId,
              value
            ]
          ) => {

            const owedAmount =
              Number(value) || 0


            if (
              owedAmount <= 0
            ) {

              return
            }


            rows.push({

              transaction_id:
                transactionId,

              member_id:
                memberId,

              owed_amount:
                Number(
                  owedAmount.toFixed(2)
                ),

              base_owed_amount:
                Number(
                  (
                    owedAmount *
                    exchangeRate
                  ).toFixed(2)
                )

            })

          }
        )

      }


      return rows
    },


    // ==================================================
    // 建立多人付款資料
    // ==================================================
    buildPaymentRows(
      transactionId
    ) {

      const rows = []


      if (
        !this.form.is_multi_payment
      ) {

        return rows
      }


      Object.entries(
        this.multiPaymentAmounts
      ).forEach(
        (
          [
            memberId,
            value
          ]
        ) => {

          const amount =
            Number(value) || 0


          if (
            amount <= 0
          ) {

            return
          }


          rows.push({

            transaction_id:
              transactionId,

            member_id:
              memberId,

            paid_amount:

              Number(
                amount.toFixed(2)
              )

          })

        }
      )


      return rows
    },


    // ==================================================
    // 儲存交易
    // ==================================================
    async saveTransaction() {

      if (this.isSaving) {
        return
      }


      try {

        this.errorMessage = ''

        const {
          data: { user },
          error: userError
        } = await supabase.auth.getUser()

        if (userError) {
          throw userError
        }

        if (!user) {
          this.errorMessage = '登入狀態已失效，請重新登入'
          return
        }

        // ============================================
        // 基本驗證
        // ============================================
        const title =
          (
            this.form.title ||
            ''
          ).trim()


        const amount =
          Number(
            this.form.amount
          )


        if (!title) {

          this.errorMessage =
            '請輸入項目名稱'

          return
        }


        if (
          !Number.isFinite(amount) ||
          amount <= 0
        ) {

          this.errorMessage =
            '請輸入有效金額'

          return
        }


        // ============================================
        // 幣別
        // ============================================
        const currency =
          (
            this.form.currency ||
            this.baseCurrency
          ).toUpperCase()


        // ============================================
        // 匯率
        // ============================================
        let exchangeRate =
          Number(
            this.form.exchange_rate
          )


        if (
          currency ===
          this.baseCurrency
        ) {

          exchangeRate =
            1
        }


        if (
          !Number.isFinite(
            exchangeRate
          ) ||
          exchangeRate <= 0
        ) {

          this.errorMessage =
            '目前沒有有效匯率，無法儲存交易'

          return
        }


        // ============================================
        // Base amount
        // ============================================
        const baseAmount =
          Number(
            (
              amount *
              exchangeRate
            ).toFixed(2)
          )


        // ============================================
        // 自訂分帳驗證
        // ============================================
        if (
          this.form.split_type ===
          'custom' &&
          !this.isCustomSplitValid
        ) {

          this.errorMessage =
            '自訂分帳金額與交易總額不一致'

          return
        }


        // ============================================
        // 多人付款驗證
        // ============================================
        if (
          this.form.is_multi_payment
        ) {

          const difference =
            Number(
              (
                amount -
                this.totalMultiPayment
              ).toFixed(2)
            )


          if (
            Math.abs(difference) >=
            0.01
          ) {

            this.errorMessage =
              `多人付款總額與交易金額不一致，目前差額為 ${this.currencySymbol}${this.formatAmount(Math.abs(difference))}`

            return
          }
        }


        this.isSaving =
          true


        // ============================================
        // Transaction
        // ============================================
        const transactionData = {

          ledger_id:
            this.ledgerId,

          type:
            this.form.type,

          amount:
            amount,

          currency:
            currency,

          exchange_rate:
            exchangeRate,

          base_amount:
            baseAmount,

          category_id:
            this.form.category_id ||
            null,

          title:
            title,

          transaction_date:
            this.form.transaction_date,

          payer_id:
            this.form.is_multi_payment
              ? null
              : (
                  this.form.payer_id ||
                  null
                ),

          payment_method_id:
            this.form.payment_method_id ||
            null,

          note:
            this.form.note ||
            null

        }


        let savedTransactionId =
          this.transactionId


        // ============================================
        // Update
        // ============================================
        if (
          this.isEditMode &&
          this.transactionId
        ) {

          const {
            error
          } =
            await supabase
              .from('transactions')
              .update(
                transactionData
              )
              .eq(
                'id',
                this.transactionId
              )


          if (error) {
            throw error
          }

        }


        // ============================================
        // Insert
        // ============================================
        else {

          const {
            data,
            error
          } =
            await supabase
              .from('transactions')
              .insert({
                ...transactionData,
                created_by: user.id
              })
              .select('id')
              .single()


          if (error) {
            throw error
          }


          savedTransactionId =
            data.id
        }


        // ============================================
        // 刪除舊付款資料
        // ============================================
        if (
          this.isEditMode
        ) {

          await supabase
            .from(
              'transaction_payments'
            )
            .delete()
            .eq(
              'transaction_id',
              savedTransactionId
            )
        }


        // ============================================
        // 新增多人付款
        // ============================================
        const paymentRows =
          this.buildPaymentRows(
            savedTransactionId
          )


        if (
          paymentRows.length > 0
        ) {

          const {
            error
          } =
            await supabase
              .from(
                'transaction_payments'
              )
              .insert(
                paymentRows
              )


          if (error) {
            throw error
          }
        }


        // ============================================
        // 刪除舊分帳
        // ============================================
        if (
          this.isEditMode
        ) {

          const {
            error
          } =
            await supabase
              .from(
                'transaction_splits'
              )
              .delete()
              .eq(
                'transaction_id',
                savedTransactionId
              )


          if (error) {
            throw error
          }
        }


        // ============================================
        // 建立新的分帳
        // ============================================
        const splitRows =
          this.buildSplitRows(

            savedTransactionId,

            amount,

            exchangeRate

          )


        if (
          splitRows.length > 0
        ) {

          const {
            error
          } =
            await supabase
              .from(
                'transaction_splits'
              )
              .insert(
                splitRows
              )


          if (error) {
            throw error
          }
        }


        // ============================================
        // 更新帳本時間
        // ============================================
        await supabase
          .from('ledgers')
          .update({
            updated_at:
              new Date().toISOString()
          })
          .eq(
            'id',
            this.ledgerId
          )


        // ============================================
        // 完成
        // ============================================
        alert(
          this.isEditMode
            ? '交易修改成功'
            : '交易新增成功'
        )


        // 回首頁
        this.$router.push('/')

      } catch (error) {

        console.error(
          'saveTransaction error:',
          error
        )


        this.errorMessage =
          error.message ||
          '儲存交易失敗'

      } finally {

        this.isSaving =
          false

      }
    }

  }

}
</script>


<style scoped>

/* =====================================================
   Page
   ===================================================== */

.add-transaction-page {
  min-height: 100vh;

  background: #f6f7f9;

  color: #111827;
}


/* =====================================================
   Header
   ===================================================== */

.page-header {
  display: flex;

  align-items: center;

  gap: 12px;

  padding:
    16px 20px;

  background: #fff;

  border-bottom:
    1px solid #e5e7eb;
}

.back-button {
  width: 40px;

  height: 40px;

  border: none;

  border-radius: 10px;

  background: #f3f4f6;

  font-size: 22px;

  cursor: pointer;
}

.back-button:hover {
  background: #e5e7eb;
}

.header-title {
  flex: 1;
}

.header-title h1 {
  margin: 0;

  font-size: 20px;
}

.header-title p {
  margin:
    4px 0 0;

  color: #6b7280;

  font-size: 13px;
}


/* =====================================================
   Loading
   ===================================================== */

.loading-container {
  min-height: 60vh;

  display: flex;

  flex-direction: column;

  align-items: center;

  justify-content: center;

  color: #6b7280;
}

.loading-spinner {
  width: 32px;

  height: 32px;

  border:
    3px solid #e5e7eb;

  border-top-color:
    #111827;

  border-radius: 50%;

  animation:
    spin 0.8s linear infinite;
}

@keyframes spin {

  to {
    transform: rotate(360deg);
  }

}


/* =====================================================
   Error
   ===================================================== */

.error-container {
  max-width: 500px;

  margin:
    80px auto;

  padding: 24px;

  text-align: center;
}

.error-icon {
  font-size: 40px;
}

.error-container p {
  color: #dc2626;
}

.retry-button {
  padding:
    10px 18px;

  border: none;

  border-radius: 8px;

  background: #111827;

  color: #fff;

  cursor: pointer;
}


/* =====================================================
   Form
   ===================================================== */

.form-container {
  width: 100%;

  max-width: 720px;

  margin:
    0 auto;

  padding:
    24px 20px 48px;

  box-sizing: border-box;
}


/* =====================================================
   Type switch
   ===================================================== */

.type-switch {
  display: flex;

  margin-bottom: 24px;

  padding: 4px;

  border-radius: 12px;

  background: #e5e7eb;
}

.type-button {
  flex: 1;

  padding:
    11px;

  border: none;

  border-radius: 9px;

  background: transparent;

  font-weight: 600;

  cursor: pointer;
}

.type-button.active {
  background: #fff;

  box-shadow:
    0 1px 4px
    rgba(0, 0, 0, 0.08);
}


/* =====================================================
   Field
   ===================================================== */

.field {
  position: relative;

  margin-bottom: 20px;
}

.field > label {
  display: block;

  margin-bottom: 8px;

  font-size: 14px;

  font-weight: 600;
}

.field input,
.field select,
.field textarea {
  width: 100%;

  box-sizing: border-box;

  padding:
    11px 12px;

  border:
    1px solid #d1d5db;

  border-radius: 9px;

  background: #fff;

  color: #111827;

  font-size: 15px;

  outline: none;
}

.field input:focus,
.field select:focus,
.field textarea:focus {
  border-color:
    #6b7280;

  box-shadow:
    0 0 0 3px
    rgba(107, 114, 128, 0.12);
}

.field textarea {
  resize: vertical;
}


/* =====================================================
   Amount
   ===================================================== */

.amount-input {
  display: flex;

  width: 100%;

  gap: 8px;
}

.amount-input input {
  flex: 1;

  min-width: 0;

  font-size: 22px;

  font-weight: 600;
}

.currency-selector {
  min-width: 90px;

  padding:
    0 12px;

  border:
    1px solid #d1d5db;

  border-radius: 9px;

  background: #fff;

  color: #111827;

  font-size: 15px;

  font-weight: 600;

  cursor: pointer;

  display: flex;

  align-items: center;

  justify-content: space-between;

  gap: 8px;
}

.currency-selector:hover {
  background: #f9fafb;
}


/* =====================================================
   Currency dropdown
   ===================================================== */

.currency-dropdown {
  position: absolute;

  top: 100%;

  left: 0;

  right: 0;

  z-index: 1000;

  margin-top: 6px;

  max-height: 320px;

  overflow-y: auto;

  border:
    1px solid #d1d5db;

  border-radius: 10px;

  background: #fff;

  box-shadow:
    0 10px 30px
    rgba(0, 0, 0, 0.12);
}

.currency-search {
  position: sticky;

  top: 0;

  z-index: 2;

  width: 100% !important;

  box-sizing: border-box;

  border: none !important;

  border-bottom:
    1px solid #e5e7eb !important;

  border-radius: 0 !important;

  outline: none;

  background: #fff;
}

.currency-option {
  width: 100%;

  padding:
    10px 12px;

  border: none;

  border-bottom:
    1px solid #f3f4f6;

  background: #fff;

  display: grid;

  grid-template-columns:
    28px 50px 1fr auto;

  align-items: center;

  gap: 8px;

  text-align: left;

  cursor: pointer;
}

.currency-option:hover {
  background: #f3f4f6;
}

.currency-flag {
  font-size: 19px;
}

.currency-code {
  font-weight: 700;
}

.currency-name {
  color: #6b7280;

  font-size: 14px;
}

.currency-symbol {
  color: #374151;
}

.currency-empty {
  padding: 16px;

  text-align: center;

  color: #6b7280;

  font-size: 14px;
}

.currency-add-button {
  width: 100%;

  padding: 12px;

  border: none;

  border-top:
    1px solid #e5e7eb;

  background: #f9fafb;

  color: #111827;

  font-weight: 600;

  cursor: pointer;
}

.currency-add-button:hover {
  background: #f3f4f6;
}


/* =====================================================
   Exchange rate
   ===================================================== */

.exchange-rate-info {
  margin-top: 8px;

  padding:
    10px 12px;

  border-radius: 8px;

  background: #f9fafb;

  font-size: 13px;
}

.rate-main {
  display: flex;

  align-items: center;

  justify-content: space-between;

  gap: 10px;
}

.rate-main span {
  font-weight: 600;
}

.rate-main small {
  color: #6b7280;
}

.rate-loading {
  color: #6b7280;
}

.base-amount-preview {
  margin-top: 6px;

  font-weight: 600;

  font-size: 14px;
}

.base-currency-info {
  margin-top: 6px;

  color: #6b7280;

  font-size: 13px;
}

.rate-error {
  margin-top: 6px;

  color: #dc2626;

  font-size: 13px;
}


/* =====================================================
   Payment mode
   ===================================================== */

.payment-mode-switch {
  display: flex;

  gap: 8px;
}

.payment-mode-button {
  flex: 1;

  padding:
    10px;

  border:
    1px solid #d1d5db;

  border-radius: 8px;

  background: #fff;

  cursor: pointer;
}

.payment-mode-button.active {
  border-color:
    #111827;

  background: #111827;

  color: #fff;
}


/* =====================================================
   Split
   ===================================================== */

.split-type-list {
  display: flex;

  gap: 8px;

  flex-wrap: wrap;
}

.split-type-button {
  flex: 1;

  min-width: 100px;

  padding:
    10px;

  border:
    1px solid #d1d5db;

  border-radius: 8px;

  background: #fff;

  cursor: pointer;
}

.split-type-button.active {
  border-color:
    #111827;

  background: #111827;

  color: #fff;
}


/* =====================================================
   Member
   ===================================================== */

.member-selection {
  display: flex;

  flex-direction: column;

  gap: 8px;

  padding:
    12px;

  border:
    1px solid #e5e7eb;

  border-radius: 8px;

  background: #fff;
}

.checkbox-row {
  display: flex;

  align-items: center;

  gap: 8px;

  cursor: pointer;
}

.checkbox-row input {
  width: auto;
}

.member-row {
  display: flex;

  align-items: center;

  gap: 10px;

  margin-bottom: 8px;
}

.member-name {
  flex: 1;

  min-width: 0;
}

.member-row input {
  width: 140px;

  box-sizing: border-box;
}


/* =====================================================
   Summary
   ===================================================== */

.summary-row {
  display: flex;

  justify-content: space-between;

  align-items: center;

  margin-top: 10px;

  padding-top: 10px;

  border-top:
    1px solid #e5e7eb;
}

.split-preview {
  margin-top: 10px;

  padding:
    10px 12px;

  border-radius: 8px;

  background: #f9fafb;
}

.split-validation {
  margin-top: 8px;

  font-size: 13px;
}

.split-validation.valid {
  color: #16a34a;
}

.split-validation.invalid {
  color: #dc2626;
}


/* =====================================================
   Info
   ===================================================== */

.info-box {
  margin-bottom: 10px;

  padding:
    10px 12px;

  border-radius: 8px;

  background: #f9fafb;

  color: #6b7280;

  font-size: 13px;
}


/* =====================================================
   Save rate
   ===================================================== */

.save-rate-info {
  margin-bottom: 16px;

  padding:
    12px;

  border-radius: 9px;

  background: #f3f4f6;

  font-size: 13px;
}

.save-rate-info strong {
  display: block;

  margin-top: 4px;

  font-size: 15px;
}

.save-rate-info small {
  display: block;

  margin-top: 4px;

  color: #6b7280;
}


/* =====================================================
   Save
   ===================================================== */

.save-button {
  width: 100%;

  padding:
    14px;

  border: none;

  border-radius: 10px;

  background: #111827;

  color: #fff;

  font-size: 16px;

  font-weight: 700;

  cursor: pointer;
}

.save-button:hover {
  background: #1f2937;
}

.save-button:disabled {
  opacity: 0.6;

  cursor: not-allowed;
}


/* =====================================================
   Mobile
   ===================================================== */

@media (max-width: 600px) {

  .form-container {
    padding:
      20px 16px 40px;
  }


  .amount-input {
    gap: 6px;
  }


  .currency-selector {
    min-width: 78px;

    padding:
      0 10px;

    font-size: 14px;
  }


  .currency-option {
    grid-template-columns:
      28px 48px 1fr auto;

    padding:
      10px;
  }


  .currency-name {
    font-size: 13px;
  }


  .rate-main {
    align-items:
      flex-start;

    flex-direction:
      column;

    gap: 4px;
  }


  .member-row input {
    width: 120px;
  }


  .split-type-button {
    min-width: 90px;
  }

}

</style>