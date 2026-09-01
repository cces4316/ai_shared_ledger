import { supabase } from './supabase'

export async function getOrCreatePersonalLedger() {
  // 取得目前登入使用者
  const {
    data: { user },
    error: userError,
  } = await supabase.auth.getUser()

  if (userError) {
    throw userError
  }

  if (!user) {
    throw new Error('目前沒有登入使用者')
  }

  // 先尋找目前使用者的個人帳本
  const { data: existingLedger, error: fetchError } = await supabase
    .from('ledgers')
    .select('*')
    .eq('owner_id', user.id)
    .eq('type', 'personal')
    .limit(1)
    .maybeSingle()

  if (fetchError) {
    throw fetchError
  }

  // 已經有個人帳本
  if (existingLedger) {
    return existingLedger
  }

  // 沒有個人帳本 → 建立
  const { data: newLedger, error: createError } = await supabase
    .from('ledgers')
    .insert({
      name: '我的帳本',
      type: 'personal',
      currency: 'TWD',
      owner_id: user.id,
    })
    .select()
    .single()

  if (createError) {
    throw createError
  }

  return newLedger
}