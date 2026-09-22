import { createApp } from 'vue'
import { createPinia } from 'pinia'
import { createRouter, createWebHistory } from 'vue-router'
import { supabase } from './lib/supabase'

import App from './App.vue'
import RegisterView from './views/RegisterView.vue'
import JoinLedgerView from './views/JoinLedgerView.vue'
import LoginView from './views/LoginView.vue'
import HomeView from './views/HomeView.vue'
import AddTransactionView from './views/AddTransactionView.vue'
import TransactionsView from './views/TransactionsView.vue'
import CreateLedgerView from './views/CreateLedgerView.vue'
import LedgersView from './views/LedgersView.vue'
import LedgerMembersView from './views/LedgerMembersView.vue'
import SettlementView from './views/SettlementView.vue'
import ReportView from './views/ReportView.vue'
import AIAssistantView from './views/AIAssistantView.vue'
import './assets/main.css'



import './style.css'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
    {
      path: '/login',
      name: 'login',
      component: LoginView,
    },
    {
      path: '/register',
      name: 'register',
      component: RegisterView,
    },
    {
      path: '/add',
      name: 'add',
      component: AddTransactionView,
    },
    {
      path: '/edit/:id',
      name: 'edit',
      component: AddTransactionView,
    },
    {
      path: '/transactions',
      name: 'transactions',
      component: TransactionsView,
    },
    {
      path: '/ledger/create',
      name: 'create-ledger',
      component: CreateLedgerView,
    },
    {
      path: '/ledgers',
      name: 'ledgers',
      component: LedgersView,
    },
    {
      path: '/ledger-members',
      name: 'ledger-members',
      component: LedgerMembersView,
    },
    {
      path: '/settlement',
      name: 'settlement',
      component: SettlementView
    },
    {
      path: '/report',
      name: 'report',
      component: ReportView
    },
    {
      path: '/ai-assistant',
      name: 'ai-assistant',
      component: AIAssistantView
    },
    {
      path: '/join/:token',
      name: 'join-ledger',
      component: JoinLedgerView,
      meta: {
        public: true
      }
    },
  ],
})

router.beforeEach(async (to) => {

  const {
    data: { user },
  } = await supabase.auth.getUser()


  /*
   * 不需要登入的頁面
   */
  /*const publicRoutes = [
    '/login',
    '/register'
  ]*/


  /*
   * 邀請加入帳本
   */
  /*const isJoinRoute =
    to.name === 'join-ledger'*/


  /*
   * 未登入
   */
  if (
    !user &&
    to.path !== '/login' &&
    to.path !== '/register' &&
    !to.path.startsWith('/join/')
  ) {
    return '/login'
  }


  /*
   * 已登入使用者
   * 不需要再看登入 / 註冊頁
   */
  if (
    user &&
    (
      to.path === '/login' ||
      to.path === '/register'
    )
  ) {

    return '/'

  }

})

const app = createApp(App)

app.use(createPinia())
app.use(router)

app.mount('#app')