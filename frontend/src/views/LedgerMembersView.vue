```vue
<template>
  <div class="members-page">

    <!-- Header -->
    <header class="members-header">
      <button
        type="button"
        class="back-button"
        @click="goBack"
      >
        ←
      </button>

      <h1>帳本成員</h1>

      <div></div>
    </header>

    <!-- Content -->
    <main class="members-content">

      <!-- Loading -->
      <div
        v-if="isLoading"
        class="loading"
      >
        載入成員資料中...
      </div>

      <template v-else>

        <!-- Error -->
        <div
          v-if="errorMessage"
          class="form-error"
        >
          {{ errorMessage }}
        </div>

        <!-- Ledger Info -->
        <section class="ledger-info-card">

          <div class="ledger-icon">
            {{ getLedgerIcon(ledger.type) }}
          </div>

          <div class="ledger-info">

            <div class="ledger-name">
              {{ ledger.name }}
            </div>

            <div class="ledger-type">
              {{ getLedgerTypeName(ledger.type) }}
              ·
              {{ ledger.currency }}
            </div>

          </div>
        </section>

        <!-- Invitation -->
        <section class="invitation-section">

          <div class="section-title">
            <h2>邀請成員</h2>

            <p>
              建立邀請連結，分享給對方即可加入帳本
            </p>
          </div>

          <!-- Expiration -->
          <div class="field">

            <label for="expires-hours">
              邀請有效時間
            </label>

            <select
              id="expires-hours"
              v-model.number="invitationExpiresHours"
            >
              <option :value="24">
                24 小時
              </option>

              <option :value="72">
                3 天
              </option>

              <option :value="168">
                7 天
              </option>

              <option :value="720">
                30 天
              </option>
            </select>

          </div>

          <!-- Create Invitation -->
          <button
            type="button"
            class="invitation-button"
            :disabled="isCreatingInvitation"
            @click="createInvitationLink"
          >
            {{
              isCreatingInvitation
                ? '建立中...'
                : '🔗 建立邀請連結'
            }}
          </button>

          <!-- Invitation Result -->
          <div
            v-if="invitationLink"
            class="invitation-result"
          >

            <div class="invitation-label">
              邀請連結
            </div>

            <div class="invitation-link-row">

              <input
                :value="invitationLink"
                type="text"
                readonly
                @focus="$event.target.select()"
              />

              <button
                type="button"
                class="copy-button"
                @click="copyInvitationLink"
              >
                複製
              </button>

            </div>

            <p class="invitation-hint">
              將這個連結傳給朋友。
              對方只要輸入 Email 和名稱即可加入。
            </p>

            <div
              v-if="copySuccess"
              class="copy-success"
            >
              ✓ 已複製邀請連結
            </div>

          </div>

        </section>

        <!-- Direct Add Member -->
        <section class="add-member-section">

          <div class="section-title">

            <h2>直接新增成員</h2>

            <p>
              Owner 可以直接建立尚未註冊的成員
            </p>

          </div>

          <!-- Name -->
          <div class="field">

            <label for="member-name">
              名稱
            </label>

            <input
              id="member-name"
              v-model.trim="form.display_name"
              type="text"
              placeholder="例如：小明"
              maxlength="50"
            />

          </div>

          <!-- Email -->
          <div class="field">

            <label for="member-email">
              Email
            </label>

            <input
              id="member-email"
              v-model.trim="form.email"
              type="email"
              placeholder="例如：ming@gmail.com"
              maxlength="255"
              @keyup.enter="addMember"
            />

          </div>

          <!-- Add -->
          <button
            type="button"
            class="add-member-button"
            :disabled="isAdding"
            @click="addMember"
          >
            {{
              isAdding
                ? '加入中...'
                : '＋ 加入帳本'
            }}
          </button>

        </section>

        <!-- Members -->
        <section class="member-section">

          <div class="section-header">

            <div>

              <h2>
                成員

                <span class="member-count">
                  {{ members.length }}
                </span>
              </h2>

              <p>
                目前帳本中的成員
              </p>

            </div>

          </div>

          <!-- Empty -->
          <div
            v-if="members.length === 0"
            class="empty"
          >

            <div class="empty-icon">
              👥
            </div>

            <p>
              目前還沒有成員
            </p>

          </div>

          <!-- Member List -->
          <div
            v-else
            class="member-list"
          >

            <div
              v-for="member in members"
              :key="member.id"
              class="member-card"
            >

              <!-- Avatar -->
              <div class="member-avatar">
                {{ getMemberInitial(member) }}
              </div>

              <!-- Info -->
              <div class="member-info">

                <div class="member-name">
                  {{ member.display_name || '未設定名稱' }}
                </div>

                <div class="member-email">
                  {{ member.email || '尚未提供 Email' }}
                </div>

                <div class="member-status">

                  <span
                    v-if="member.user_id"
                    class="status registered"
                  >
                    已註冊
                  </span>

                  <span
                    v-else
                    class="status unregistered"
                  >
                    尚未註冊
                  </span>

                  <span class="role">
                    {{ getRoleName(member.role) }}
                  </span>

                </div>

              </div>

              <!-- Delete -->
              <button
                v-if="
                  member.role !== 'owner' &&
                  isOwner
                "
                type="button"
                class="delete-button"
                @click="confirmDeleteMember(member)"
              >
                刪除
              </button>

            </div>

          </div>

        </section>

      </template>

    </main>

    <!-- Delete Confirm Modal -->
    <div
      v-if="showDeleteModal"
      class="modal-overlay"
      @click.self="cancelDelete"
    >

      <div class="modal">

        <div class="modal-icon">
          ⚠️
        </div>

        <h2>
          確定要刪除嗎？
        </h2>

        <p>
          確定要將
          <strong>
            {{ deletingMember?.display_name }}
          </strong>
          從此帳本移除嗎？
        </p>

        <p class="modal-warning">
          刪除後，此成員將無法再參與此帳本。
        </p>

        <div class="modal-actions">

          <button
            type="button"
            class="cancel-button"
            :disabled="isDeleting"
            @click="cancelDelete"
          >
            取消
          </button>

          <button
            type="button"
            class="confirm-delete-button"
            :disabled="isDeleting"
            @click="deleteMember"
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
  name: 'LedgerMembersView',

  data() {
    return {
      isLoading: true,
      isAdding: false,
      isDeleting: false,
      isCreatingInvitation: false,

      errorMessage: '',
      copySuccess: false,

      user: null,

      ledger: {
        id: null,
        name: '',
        type: 'personal',
        currency: 'TWD',
        owner_id: null
      },

      members: [],

      form: {
        display_name: '',
        email: ''
      },

      invitationToken: '',
      invitationLink: '',
      invitationExpiresHours: 72,

      showDeleteModal: false,
      deletingMember: null
    }
  },

  computed: {
    isOwner() {
      if (!this.user || !this.ledger) {
        return false
      }

      return this.ledger.owner_id === this.user.id
    }
  },

  async mounted() {
    await this.initialize()
  },

  methods: {

    // ==================================================
    // 初始化
    // ==================================================
    async initialize() {
      this.isLoading = true
      this.errorMessage = ''

      try {
        // 1. 取得目前登入使用者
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

        this.user = data.user

        // 2. 取得目前帳本
        const ledgerId =
          localStorage.getItem('currentLedgerId')

        if (!ledgerId) {
          throw new Error(
            '目前沒有選擇帳本，請先選擇帳本。'
          )
        }

        // 3. 取得帳本
        await this.loadLedger(ledgerId)

        // 4. 取得成員
        await this.loadMembers()

      } catch (error) {
        console.error(
          'Initialize members error:',
          error
        )

        this.errorMessage =
          error.message ||
          '載入成員資料失敗。'

      } finally {
        this.isLoading = false
      }
    },


    // ==================================================
    // 取得帳本
    // ==================================================
    async loadLedger(ledgerId) {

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
          owner_id
        `)
        .eq('id', ledgerId)
        .single()

      if (error) {
        throw error
      }

      if (!data) {
        throw new Error(
          '找不到目前的帳本。'
        )
      }

      this.ledger = data

      if (data.owner_id !== this.user.id) {
        this.errorMessage =
          '只有帳本擁有者可以管理成員。'
      }
    },


    // ==================================================
    // 取得成員
    // ==================================================
    async loadMembers() {

      const {
        data,
        error
      } = await supabase
        .from('ledger_members')
        .select(`
          id,
          ledger_id,
          user_id,
          email,
          display_name,
          role,
          joined_at
        `)
        .eq(
          'ledger_id',
          this.ledger.id
        )
        .order(
          'role',
          {
            ascending: true
          }
        )
        .order(
          'joined_at',
          {
            ascending: true
          }
        )

      if (error) {
        throw error
      }

      this.members = data || []
    },


    // ==================================================
    // 建立邀請連結
    // ==================================================
    async createInvitationLink() {

      this.errorMessage = ''
      this.copySuccess = false
      this.invitationToken = ''
      this.invitationLink = ''

      // 必須是 Owner
      if (!this.isOwner) {
        this.errorMessage =
          '只有帳本擁有者可以建立邀請連結。'

        return
      }

      this.isCreatingInvitation = true

      try {

        // ==================================================
        // 呼叫 Supabase RPC
        // ==================================================
        const {
          data,
          error
        } = await supabase.rpc(
          'create_ledger_invitation',
          {
            p_ledger_id: this.ledger.id,
            p_expires_hours:
              this.invitationExpiresHours
          }
        )

        // RPC error
        if (error) {
          console.error(
            'RPC create_ledger_invitation error:',
            error
          )

          throw error
        }

        // ==================================================
        // RPC RETURNS TABLE
        //
        // 預期：
        //
        // [
        //   {
        //     id,
        //     token,
        //     ledger_id,
        //     expires_at
        //   }
        // ]
        // ==================================================

        const invitation = data?.[0]

        if (
          !invitation ||
          !invitation.token
        ) {
          console.error(
            'RPC returned unexpected data:',
            data
          )

          throw new Error(
            '建立邀請成功，但沒有取得邀請 Token。'
          )
        }

        // 儲存 token
        this.invitationToken =
          invitation.token

        // ==================================================
        // 建立邀請網址
        // ==================================================
        this.invitationLink =
          `${window.location.origin}/join/${invitation.token}`

        console.log(
          'Invitation created:',
          invitation
        )

      } catch (error) {

        console.error(
          'Create invitation error:',
          error
        )

        this.errorMessage =
          error.message ||
          '建立邀請連結失敗。'

      } finally {
        this.isCreatingInvitation = false
      }
    },


    // ==================================================
    // 複製邀請連結
    // ==================================================
    async copyInvitationLink() {

      if (!this.invitationLink) {
        return
      }

      this.errorMessage = ''

      try {

        // 現代瀏覽器
        if (
          navigator.clipboard &&
          window.isSecureContext
        ) {

          await navigator.clipboard.writeText(
            this.invitationLink
          )

        } else {

          // fallback
          const textarea =
            document.createElement('textarea')

          textarea.value =
            this.invitationLink

          textarea.style.position =
            'fixed'

          textarea.style.opacity =
            '0'

          document.body.appendChild(
            textarea
          )

          textarea.focus()
          textarea.select()

          document.execCommand('copy')

          document.body.removeChild(
            textarea
          )
        }

        this.copySuccess = true

        setTimeout(() => {
          this.copySuccess = false
        }, 3000)

      } catch (error) {

        console.error(
          'Copy invitation link error:',
          error
        )

        this.errorMessage =
          '複製失敗，請手動複製邀請連結。'
      }
    },


    // ==================================================
    // 直接新增成員
    // ==================================================
    async addMember() {

      this.errorMessage = ''

      // 必須是 Owner
      if (!this.isOwner) {
        this.errorMessage =
          '只有帳本擁有者可以新增成員。'

        return
      }

      // 名稱
      if (!this.form.display_name) {
        this.errorMessage =
          '請輸入成員名稱。'

        return
      }

      // Email
      if (!this.form.email) {
        this.errorMessage =
          '請輸入 Email。'

        return
      }

      // Email 格式
      const emailPattern =
        /^[^\s@]+@[^\s@]+\.[^\s@]+$/

      if (
        !emailPattern.test(
          this.form.email
        )
      ) {
        this.errorMessage =
          '請輸入正確的 Email 格式。'

        return
      }

      this.isAdding = true

      try {

        const email =
          this.form.email
            .trim()
            .toLowerCase()

        // ==================================================
        // 1. 查詢是否已存在
        // ==================================================
        const {
          data: existingMembers,
          error: existingError
        } = await supabase
          .from('ledger_members')
          .select(`
            id,
            email
          `)
          .eq(
            'ledger_id',
            this.ledger.id
          )
          .ilike(
            'email',
            email
          )

        if (existingError) {
          throw existingError
        }

        if (
          existingMembers &&
          existingMembers.length > 0
        ) {

          this.errorMessage =
            '這個 Email 已經在此帳本中。'

          return
        }

        // ==================================================
        // 2. 建立成員
        // ==================================================
        const memberData = {
          ledger_id: this.ledger.id,
          user_id: null,
          email: email,
          display_name:
            this.form.display_name,
          role: 'member'
        }

        const {
          error: insertError
        } = await supabase
          .from('ledger_members')
          .insert(memberData)

        // ==================================================
        // 3. 特別處理 23505
        // ==================================================
        if (insertError) {

          if (
            insertError.code === '23505'
          ) {

            this.errorMessage =
              '這個成員剛剛已經加入帳本，請重新整理成員列表。'

            await this.loadMembers()

            return
          }

          throw insertError
        }

        // ==================================================
        // 4. 清空表單
        // ==================================================
        this.form.display_name = ''
        this.form.email = ''

        // ==================================================
        // 5. 更新成員列表
        // ==================================================
        await this.loadMembers()

      } catch (error) {

        console.error(
          'Add member error:',
          error
        )

        this.errorMessage =
          error.message ||
          '新增成員失敗。'

      } finally {
        this.isAdding = false
      }
    },


    // ==================================================
    // 確認刪除
    // ==================================================
    confirmDeleteMember(member) {

      if (
        !this.isOwner ||
        member.role === 'owner'
      ) {
        return
      }

      this.deletingMember = member
      this.showDeleteModal = true
    },


    // ==================================================
    // 取消刪除
    // ==================================================
    cancelDelete() {

      if (this.isDeleting) {
        return
      }

      this.showDeleteModal = false
      this.deletingMember = null
    },


    // ==================================================
    // 刪除成員
    // ==================================================
    async deleteMember() {

      if (!this.deletingMember) {
        return
      }

      // Owner 不允許刪除
      if (
        this.deletingMember.role === 'owner'
      ) {

        this.cancelDelete()

        return
      }

      // 必須是 Owner
      if (!this.isOwner) {

        this.cancelDelete()

        this.errorMessage =
          '只有帳本擁有者可以刪除成員。'

        return
      }

      this.isDeleting = true
      this.errorMessage = ''

      try {

        const {
          error
        } = await supabase
          .from('ledger_members')
          .delete()
          .eq(
            'id',
            this.deletingMember.id
          )
          .eq(
            'ledger_id',
            this.ledger.id
          )

        if (error) {
          throw error
        }

        this.showDeleteModal = false
        this.deletingMember = null

        await this.loadMembers()

      } catch (error) {

        console.error(
          'Delete member error:',
          error
        )

        this.errorMessage =
          error.message ||
          '刪除成員失敗。'

      } finally {
        this.isDeleting = false
      }
    },


    // ==================================================
    // 成員名稱第一個字
    // ==================================================
    getMemberInitial(member) {

      const name =
        member.display_name ||
        member.email ||
        '?'

      return name
        .trim()
        .charAt(0)
        .toUpperCase()
    },


    // ==================================================
    // Role 名稱
    // ==================================================
    getRoleName(role) {

      if (role === 'owner') {
        return '擁有者'
      }

      if (role === 'editor') {
        return '編輯者'
      }

      if (role === 'viewer') {
        return '檢視者'
      }

      return '成員'
    },


    // ==================================================
    // Ledger Icon
    // ==================================================
    getLedgerIcon(type) {

      if (type === 'travel') {
        return '✈️'
      }

      if (type === 'family') {
        return '🏠'
      }

      if (type === 'shared') {
        return '👥'
      }

      return '💰'
    },


    // ==================================================
    // Ledger Type
    // ==================================================
    getLedgerTypeName(type) {

      if (type === 'travel') {
        return '旅遊帳本'
      }

      if (type === 'family') {
        return '家庭帳本'
      }

      if (type === 'shared') {
        return '共同帳本'
      }

      return '個人帳本'
    },


    // ==================================================
    // 返回
    // ==================================================
    goBack() {
      this.$router.back()
    }
  }
}
</script>


<style scoped>

.members-page {
  min-height: 100vh;
  background: #f6f7f9;
  padding-bottom: 40px;
}

.members-header {
  height: 64px;
  display: grid;
  grid-template-columns: 48px 1fr 48px;
  align-items: center;
  background: white;
  border-bottom: 1px solid #e5e7eb;
  padding: 0 12px;
}

.members-header h1 {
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

.members-content {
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

.form-error {
  margin-bottom: 18px;
  padding: 12px;
  border-radius: 10px;
  background: #fff0f0;
  color: #dc2626;
  font-size: 14px;
  line-height: 1.5;
}

.ledger-info-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 16px;
  margin-bottom: 20px;
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 14px;
}

.ledger-icon {
  width: 48px;
  height: 48px;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f3f4f6;
  border-radius: 12px;
  font-size: 24px;
}

.ledger-info {
  min-width: 0;
}

.ledger-name {
  color: #111827;
  font-size: 17px;
  font-weight: 600;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.ledger-type {
  margin-top: 4px;
  color: #9ca3af;
  font-size: 13px;
}

.invitation-section,
.add-member-section {
  padding: 20px;
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 14px;
  margin-bottom: 20px;
}

.section-title {
  margin-bottom: 20px;
}

.section-title h2,
.section-header h2 {
  margin: 0;
  color: #111827;
  font-size: 20px;
}

.section-title p,
.section-header p {
  margin: 6px 0 0;
  color: #6b7280;
  font-size: 14px;
  line-height: 1.5;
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

.field input,
.field select {
  width: 100%;
  box-sizing: border-box;
  padding: 13px;
  border: 1px solid #d1d5db;
  border-radius: 10px;
  background: white;
  color: #111827;
  font-family: inherit;
  font-size: 16px;
  outline: none;
}

.field input:focus,
.field select:focus {
  border-color: #2563eb;
  box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.1);
}

.invitation-button {
  width: 100%;
  border: none;
  border-radius: 12px;
  padding: 14px;
  background: #2563eb;
  color: white;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
}

.invitation-button:hover {
  opacity: 0.9;
}

.invitation-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.invitation-result {
  margin-top: 16px;
  padding: 14px;
  background: #f8fafc;
  border: 1px solid #dbeafe;
  border-radius: 12px;
}

.invitation-label {
  margin-bottom: 8px;
  color: #374151;
  font-size: 14px;
  font-weight: 600;
}

.invitation-link-row {
  display: flex;
  gap: 8px;
}

.invitation-link-row input {
  min-width: 0;
  flex: 1;
  box-sizing: border-box;
  padding: 11px;
  border: 1px solid #d1d5db;
  border-radius: 9px;
  background: white;
  color: #374151;
  font-size: 13px;
}

.copy-button {
  flex-shrink: 0;
  border: none;
  border-radius: 9px;
  padding: 0 16px;
  background: #111827;
  color: white;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
}

.copy-button:hover {
  opacity: 0.9;
}

.invitation-hint {
  margin: 10px 0 0;
  color: #6b7280;
  font-size: 12px;
  line-height: 1.6;
}

.copy-success {
  margin-top: 10px;
  color: #047857;
  font-size: 13px;
  font-weight: 600;
}

.add-member-button {
  width: 100%;
  border: none;
  border-radius: 12px;
  padding: 14px;
  background: #111827;
  color: white;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
}

.add-member-button:hover {
  opacity: 0.9;
}

.add-member-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.member-section {
  margin-bottom: 32px;
}

.section-header {
  margin-bottom: 14px;
}

.member-count {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 24px;
  height: 24px;
  margin-left: 5px;
  padding: 0 6px;
  border-radius: 12px;
  background: #e5e7eb;
  color: #374151;
  font-size: 13px;
  vertical-align: middle;
}

.member-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.member-card {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 15px;
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 14px;
}

.member-avatar {
  width: 44px;
  height: 44px;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  background: #eef2ff;
  color: #3730a3;
  font-size: 17px;
  font-weight: 600;
}

.member-info {
  min-width: 0;
  flex: 1;
}

.member-name {
  color: #111827;
  font-size: 16px;
  font-weight: 600;
}

.member-email {
  margin-top: 3px;
  color: #6b7280;
  font-size: 13px;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.member-status {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-top: 6px;
  flex-wrap: wrap;
}

.status,
.role {
  display: inline-flex;
  align-items: center;
  padding: 3px 7px;
  border-radius: 6px;
  font-size: 11px;
}

.status.registered {
  background: #ecfdf5;
  color: #047857;
}

.status.unregistered {
  background: #f3f4f6;
  color: #6b7280;
}

.role {
  background: #eff6ff;
  color: #2563eb;
}

.delete-button {
  flex-shrink: 0;
  border: none;
  background: transparent;
  color: #dc2626;
  font-size: 13px;
  cursor: pointer;
  padding: 8px;
}

.delete-button:hover {
  background: #fff0f0;
  border-radius: 8px;
}

.empty {
  padding: 40px 20px;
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
  margin: 12px 0 0;
}

.modal-overlay {
  position: fixed;
  inset: 0;
  z-index: 1000;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
  background: rgba(0, 0, 0, 0.45);
}

.modal {
  width: 100%;
  max-width: 400px;
  padding: 24px;
  box-sizing: border-box;
  background: white;
  border-radius: 16px;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.15);
  text-align: center;
}

.modal-icon {
  font-size: 36px;
  margin-bottom: 10px;
}

.modal h2 {
  margin: 0;
  color: #111827;
  font-size: 20px;
}

.modal p {
  margin: 12px 0 0;
  color: #6b7280;
  font-size: 14px;
  line-height: 1.6;
}

.modal-warning {
  color: #dc2626 !important;
  font-size: 13px !important;
}

.modal-actions {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  margin-top: 22px;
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
  opacity: 0.9;
}

.cancel-button:disabled,
.confirm-delete-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

@media (max-width: 600px) {

  .members-header {
    height: 60px;
  }

  .members-content {
    padding: 20px 16px;
  }

  .invitation-section,
  .add-member-section {
    padding: 18px;
  }

  .member-card {
    padding: 13px;
  }

  .member-avatar {
    width: 40px;
    height: 40px;
    font-size: 16px;
  }

  .delete-button {
    padding: 6px;
  }
}

@media (max-width: 360px) {

  .members-content {
    padding-left: 12px;
    padding-right: 12px;
  }

  .invitation-section,
  .add-member-section {
    padding: 16px;
  }

  .invitation-link-row {
    flex-direction: column;
  }

  .copy-button {
    padding: 11px;
  }

  .member-email {
    max-width: 150px;
  }
}

</style>
```
