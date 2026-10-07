<template>
  <div class="currency-amount">

    <label class="input-label">
      金額
    </label>

    <div class="amount-input-wrapper">

      <!-- 金額 -->
      <input
        v-model="localAmount"
        type="number"
        min="0"
        step="0.01"
        placeholder="0"
        class="amount-input"
        @input="emitAmount"
      />

      <!-- 幣別 -->
      <button
        type="button"
        class="currency-button"
        @click="showCurrencyList = !showCurrencyList"
      >
        {{ selectedCurrency }}
        <span class="arrow">▼</span>
      </button>

    </div>


    <!-- 幣別選擇 -->
    <div
      v-if="showCurrencyList"
      class="currency-dropdown"
    >

      <div class="currency-search">
        <input
          v-model="searchText"
          type="text"
          placeholder="搜尋幣別..."
        />
      </div>

      <button
        v-for="currency in filteredCurrencies"
        :key="currency.code"
        type="button"
        class="currency-option"
        @click="selectCurrency(currency)"
      >
        <span class="currency-flag">
          {{ currency.flag || "💰" }}
        </span>

        <span class="currency-info">
          <strong>{{ currency.code }}</strong>
          <small>{{ currency.name }}</small>
        </span>

        <span class="currency-symbol">
          {{ currency.symbol }}
        </span>
      </button>

      <div
        v-if="filteredCurrencies.length === 0"
        class="empty-currency"
      >
        找不到符合的幣別
      </div>

    </div>


    <!-- 換算資訊 -->
    <div
      v-if="convertedAmount !== null && selectedCurrency !== baseCurrency"
      class="conversion-info"
    >

      <div>
        1 {{ selectedCurrency }}
        =
        {{ exchangeRate }}
        {{ baseCurrency }}
      </div>

      <div class="converted-amount">
        約 {{ formatAmount(convertedAmount) }}
        {{ baseCurrency }}
      </div>

      <div class="rate-source">
        {{ rateSourceText }}
      </div>

    </div>

  </div>
</template>


<script setup>
import { ref, computed, watch } from "vue"

const props = defineProps({

  amount: {
    type: [Number, String],
    default: ""
  },

  currency: {
    type: String,
    default: "TWD"
  },

  baseCurrency: {
    type: String,
    default: "TWD"
  },

  currencies: {
    type: Array,
    default: () => []
  },

  exchangeRate: {
    type: Number,
    default: 1
  },

  rateSourceText: {
    type: String,
    default: ""
  }

})


const emit = defineEmits([
  "update:amount",
  "update:currency"
])


const localAmount = ref(props.amount)

const selectedCurrency = ref(props.currency)

const showCurrencyList = ref(false)

const searchText = ref("")


/* -----------------------------
   同步外部資料
----------------------------- */

watch(
  () => props.amount,
  (value) => {
    localAmount.value = value
  }
)


watch(
  () => props.currency,
  (value) => {
    selectedCurrency.value = value
  }
)


/* -----------------------------
   金額
----------------------------- */

function emitAmount() {

  emit(
    "update:amount",
    localAmount.value
  )

}


/* -----------------------------
   幣別
----------------------------- */

function selectCurrency(currency) {

  selectedCurrency.value = currency.code

  emit(
    "update:currency",
    currency.code
  )

  showCurrencyList.value = false

  searchText.value = ""

}


/* -----------------------------
   搜尋幣別
----------------------------- */

const filteredCurrencies = computed(() => {

  const keyword =
    searchText.value
      .trim()
      .toLowerCase()

  if (!keyword) {
    return props.currencies
  }

  return props.currencies.filter(
    currency =>
      currency.code
        .toLowerCase()
        .includes(keyword)
      ||
      currency.name
        .toLowerCase()
        .includes(keyword)
  )

})


/* -----------------------------
   換算金額
----------------------------- */

const convertedAmount = computed(() => {

  if (
    localAmount.value === ""
    ||
    localAmount.value === null
  ) {
    return null
  }

  const amount =
    Number(localAmount.value)

  if (Number.isNaN(amount)) {
    return null
  }

  return amount * props.exchangeRate

})


/* -----------------------------
   金額格式
----------------------------- */

function formatAmount(amount) {

  return new Intl.NumberFormat(
    "zh-TW",
    {
      minimumFractionDigits: 0,
      maximumFractionDigits: 2
    }
  ).format(amount)

}
</script>


<style scoped>

.currency-amount {
  position: relative;
  width: 100%;
}

.input-label {
  display: block;
  margin-bottom: 8px;
  font-weight: 600;
}

.amount-input-wrapper {
  display: flex;
  width: 100%;
  border: 1px solid #d1d5db;
  border-radius: 12px;
  background: white;
  overflow: hidden;
}

.amount-input {
  flex: 1;
  min-width: 0;
  border: none;
  outline: none;
  padding: 14px;
  font-size: 18px;
}

.currency-button {
  border: none;
  border-left: 1px solid #e5e7eb;
  background: #f9fafb;
  padding: 0 16px;
  font-weight: 600;
  cursor: pointer;
}

.arrow {
  margin-left: 6px;
  font-size: 10px;
}

.currency-dropdown {
  position: absolute;
  z-index: 20;
  top: 78px;
  right: 0;
  width: 100%;
  max-height: 320px;
  overflow-y: auto;

  background: white;

  border: 1px solid #e5e7eb;
  border-radius: 12px;

  box-shadow:
    0 10px 30px rgba(0, 0, 0, 0.12);
}

.currency-search {
  padding: 10px;
  border-bottom: 1px solid #eee;
}

.currency-search input {
  width: 100%;
  box-sizing: border-box;

  padding: 10px;

  border: 1px solid #ddd;
  border-radius: 8px;

  outline: none;
}

.currency-option {
  display: flex;
  align-items: center;

  width: 100%;

  padding: 12px;

  border: none;
  border-bottom: 1px solid #f3f4f6;

  background: white;

  cursor: pointer;

  text-align: left;
}

.currency-option:hover {
  background: #f9fafb;
}

.currency-flag {
  width: 32px;
  font-size: 20px;
}

.currency-info {
  display: flex;
  flex-direction: column;
  flex: 1;
}

.currency-info small {
  color: #6b7280;
  margin-top: 2px;
}

.currency-symbol {
  color: #6b7280;
}

.empty-currency {
  padding: 20px;
  text-align: center;
  color: #6b7280;
}

.conversion-info {
  margin-top: 10px;
  padding: 12px;

  border-radius: 10px;

  background: #f3f4f6;

  font-size: 14px;

  color: #4b5563;
}

.converted-amount {
  margin-top: 4px;

  font-size: 18px;

  font-weight: 700;

  color: #111827;
}

.rate-source {
  margin-top: 4px;

  font-size: 12px;

  color: #6b7280;
}

</style>