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

      form: {
        type: 'expense',
        title: '',
        amount: '',
        category_id: '',
        transaction_date: this.getToday(),

        // 畫面上使用 ledger_members.id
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
        (amount - this.totalPaymentAmount).toFixed(2)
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
          this.selectedSplitMembers.reduce((total, member) => {
            return total + this.getEqualAmountForMember(member)
          }, 0)
      } else if (this.form.split_type === 'custom') {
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
        } else {
          // 新增時，個人帳本或一般帳本預設付款人為目前登入者
          this.setDefaultPayer(data.user.id)
        }
      } catch (error) {
        console.error(
          'Initialize add transaction error:',
          error
        )

        this.errorMessage =
          error.message || '載入資料失敗。'
      } finally {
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

        if (!memberData) {
          throw new Error(
            '目前沒有可使用的帳本，請先建立或加入帳本。'
          )
        }

        currentLedgerId = memberData.ledger_id

        localStorage.setItem(
          'currentLedgerId',
          currentLedgerId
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
       * 帳本擁有者即使沒有 ledger_members 紀錄，
       * 也應該可以使用自己的帳本。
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

      this.ledgerId = ledger.id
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
          email,
          joined_at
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
          /*
           * 這裡的 id 是 ledger_members.id，
           * 對應 transaction_splits.member_id
           * 以及 transaction_payments.member_id。
           */
          id: member.id,

          /*
           * payer_id 需要另外轉成 user_id。
           */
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

      console.log('Ledger members:', this.members)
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

    /*
     * 新增時，依登入者 user.id 找到對應的 ledger_members.id。
     * 畫面上的 payer_id 仍然保存 member.id。
     */
    setDefaultPayer(userId) {
      const currentMember = this.members.find(
        member => member.user_id === userId
      )

      if (currentMember) {
        this.form.payer_id = currentMember.id
      } else {
        this.form.payer_id = ''
      }
    },

    /*
     * 將畫面使用的 ledger_members.id
     * 轉換成 transactions.payer_id 所需的 auth.users.id。
     */
    getPayerUserId() {
      if (!this.form.payer_id) {
        return null
      }

      const member = this.members.find(
        item => item.id === this.form.payer_id
      )

      if (!member) {
        return null
      }

      return member.user_id || null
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
       * 重要：
       * data.payer_id 是 auth.users.id，
       * 但 form.payer_id 使用 ledger_members.id。
       *
       * 因此編輯時要反向轉換。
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

      /*
       * 沒有多人付款紀錄，代表單人付款。
       */
      if (payments.length === 0) {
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
        if (
          paymentMap[member.id] !== undefined
        ) {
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

      const splitMap = {}

      splits.forEach(split => {
        splitMap[split.member_id] =
          Number(split.owed_amount)
      })

      this.form.split_type = 'custom'

      const total = Number(this.form.amount) || 0

      /*
       * 以實際儲存的分帳金額判斷是否為平均分帳。
       * 最後一人補差額時，不會誤判成自訂分帳。
       */
      const expectedBase = Number(
        (total / splits.length).toFixed(2)
      )

      const expectedTotal = Number(
        (
          expectedBase *
          (splits.length - 1)
        ).toFixed(2)
      )

      const lastAmount = Number(
        (total - expectedTotal).toFixed(2)
      )

      const splitAmounts = splits.map(
        split => Number(split.owed_amount)
      )

      const isEqual = splits.every(
        (split, index) => {
          const expectedAmount =
            index === splits.length - 1
              ? lastAmount
              : expectedBase

          return (
            Number(split.owed_amount) ===
            expectedAmount
          )
        }
      )

      if (isEqual) {
        this.form.split_type = 'equal'
      }

      this.members = this.members.map(member => {
        if (
          splitMap[member.id] !== undefined
        ) {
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
      } else {
        /*
         * 切回支出時，若為單人付款，
         * 可以重新指定目前登入者。
         */
        this.form.is_multi_payment = false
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
      } else {
        /*
         * 多人付款時，payer_id 不再使用。
         */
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
       * 最後一人補差額。
       *
       * 例如 100 / 3：
       * 33.33、33.33、33.34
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

      if (!amount || amount <= 0) {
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
       * 多人付款驗證
       */
      if (
        this.form.type === 'expense' &&
        this.form.is_multi_payment
      ) {
        const selectedMembers =
          this.members.filter(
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
              ? `付款金額尚差 $${this.formatAmount(
                  this.paymentDifference
                )}`
              : `付款金額超過交易總額 $${this.formatAmount(
                  Math.abs(this.paymentDifference)
                )}`

          return
        }
      }

      /*
       * 分帳驗證
       */
      if (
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
              ? `分帳金額尚差 $${this.formatAmount(
                  this.splitDifference
                )}`
              : `分帳金額超過交易總額 $${this.formatAmount(
                  Math.abs(this.splitDifference)
                )}`

          return
        }
      }

      /*
       * 單人付款時，確認選到的成員有 user_id。
       *
       * 因為 transactions.payer_id 的 FK 指向 auth.users.id，
       * 訪客 user_id = NULL，不能直接寫入 payer_id。
       */
      if (
        this.form.type === 'expense' &&
        !this.form.is_multi_payment &&
        this.form.payer_id
      ) {
        const payerUserId = this.getPayerUserId()

        if (!payerUserId) {
          this.errorMessage =
            '目前選擇的付款人尚未註冊帳號，請改用多人付款，或選擇已註冊的成員。'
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
         * ★ 關鍵修正
         *
         * form.payer_id = ledger_members.id
         * transactions.payer_id = auth.users.id
         */
        const payerUserId =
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

          /*
           * 這裡不能直接使用 this.form.payer_id。
           * 必須使用對應的 auth.users.id。
           */
          payer_id: payerUserId,

          payment_method_id:
            this.form.payment_method_id || null,

          note: this.form.note || null
        }

        /*
         * 編輯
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

          await this.saveTransactionPayments(
            this.transactionId
          )

          await this.saveTransactionSplits(
            this.transactionId
          )

          this.$router.push({
            name: 'transactions'
          })

          return
        }

        /*
         * 新增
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

        await this.saveTransactionPayments(
          insertedTransaction.id
        )

        await this.saveTransactionSplits(
          insertedTransaction.id
        )

        this.$router.push({
          name: 'transactions'
        })
      } catch (error) {
        console.error(
          'Save transaction error:',
          error
        )

        this.errorMessage =
          error.message ||
          '儲存失敗，請稍後再試。'
      } finally {
        this.isSaving = false
      }
    },

    async saveTransactionPayments(transactionId) {
      /*
       * 收入不建立付款紀錄。
       */
      if (this.form.type !== 'expense') {
        return
      }

      /*
       * 先刪除舊的多人付款資料。
       */
      const {
        error: deleteError
      } = await supabase
        .from('transaction_payments')
        .delete()
        .eq('transaction_id', transactionId)

      if (deleteError) {
        throw deleteError
      }

      /*
       * 單人付款使用 transactions.payer_id，
       * 不需要建立 transaction_payments。
       */
      if (!this.form.is_multi_payment) {
        return
      }

      const selectedMembers =
        this.members.filter(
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

      const paymentRows =
        selectedMembers.map(member => ({
          transaction_id: transactionId,
          member_id: member.id,
          paid_amount: Number(
            Number(member.paid_amount).toFixed(2)
          )
        }))

      console.log(
        'transaction_payments:',
        paymentRows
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
      /*
       * 先刪除舊分帳資料。
       */
      const {
        error: deleteError
      } = await supabase
        .from('transaction_splits')
        .delete()
        .eq('transaction_id', transactionId)

      if (deleteError) {
        throw deleteError
      }

      /*
       * 收入不建立分帳。
       */
      if (this.form.type !== 'expense') {
        return
      }

      /*
       * 不分帳。
       */
      if (this.form.split_type === 'none') {
        return
      }

      const selectedMembers =
        this.members.filter(
          member => member.split_selected === true
        )

      if (selectedMembers.length === 0) {
        return
      }

      const splitRows =
        selectedMembers.map(member => {
          let owedAmount = 0

          if (this.form.split_type === 'equal') {
            owedAmount =
              this.getEqualAmountForMember(member)
          } else if (
            this.form.split_type === 'custom'
          ) {
            owedAmount =
              Number(member.split_amount) || 0
          }

          if (!member.id) {
            throw new Error(
              `分帳成員「${
                member.display_name || '未命名使用者'
              }」沒有有效的 member ID。`
            )
          }

          return {
            transaction_id: transactionId,
            member_id: member.id,
            owed_amount: Number(
              owedAmount.toFixed(2)
            )
          }
        })

      console.log(
        'transaction_splits:',
        splitRows
      )

      const {
        error
      } = await supabase
        .from('transaction_splits')
        .insert(splitRows)

      if (error) {
        console.error(
          'Insert transaction_splits error:',
          error
        )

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