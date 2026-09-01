-- =========================================================
-- Shared Ledger PWA
-- Supabase Database Schema
-- MVP v1.0
--
-- 支援：
-- 1. 個人帳本
-- 2. 多人共同帳本
-- 3. 家庭帳本
-- 4. 旅遊帳本
-- 5. 收入 / 支出
-- 6. 分類
-- 7. 付款人（非必填）
-- 8. 支付方式（非必填）
-- 9. 單一帳本單一幣別
--
-- 預留：
-- 10. 多人分帳
-- 11. 結算
-- 12. AI Assistant
-- 13. 多幣別
-- =========================================================


-- =========================================================
-- 0. Extensions
-- =========================================================

create extension if not exists pgcrypto;


-- =========================================================
-- 1. Profiles
-- 對應 Supabase Auth 使用者
-- =========================================================

create table if not exists public.profiles (
    id uuid primary key
        references auth.users(id)
        on delete cascade,

    display_name text,

    avatar_url text,

    created_at timestamptz
        not null
        default now(),

    updated_at timestamptz
        not null
        default now()
);


-- =========================================================
-- 2. Ledgers
-- 帳本
--
-- personal : 個人
-- shared   : 共同
-- family   : 家庭
-- travel   : 旅遊
-- =========================================================

create table if not exists public.ledgers (
    id uuid primary key
        default gen_random_uuid(),

    name text not null,

    type text not null
        default 'personal'
        check (
            type in (
                'personal',
                'shared',
                'family',
                'travel'
            )
        ),

    -- MVP：一個帳本只使用一種幣別
    -- 預設 TWD
    currency char(3) not null
        default 'TWD',

    owner_id uuid not null
        references auth.users(id)
        on delete cascade,

    created_at timestamptz
        not null
        default now(),

    updated_at timestamptz
        not null
        default now()
);


-- =========================================================
-- 3. Ledger Members
-- 帳本成員
--
-- 個人帳本：
-- owner 一個人
--
-- 多人帳本：
-- 多個 member
-- =========================================================

create table if not exists public.ledger_members (
    ledger_id uuid not null
        references public.ledgers(id)
        on delete cascade,

    user_id uuid not null
        references auth.users(id)
        on delete cascade,

    role text not null
        default 'member'
        check (
            role in (
                'owner',
                'editor',
                'viewer',
                'member'
            )
        ),

    joined_at timestamptz
        not null
        default now(),

    primary key (
        ledger_id,
        user_id
    )
);


-- =========================================================
-- 4. Categories
-- 收入 / 支出分類
-- =========================================================

create table if not exists public.categories (
    id uuid primary key
        default gen_random_uuid(),

    type text not null
        check (
            type in (
                'expense',
                'income'
            )
        ),

    name text not null,

    icon text,

    sort_order integer
        not null
        default 0,

    is_active boolean
        not null
        default true,

    created_at timestamptz
        not null
        default now()
);


-- =========================================================
-- 5. Payment Methods
-- 支付方式
--
-- 注意：
-- transactions.payment_method_id
-- 不設 NOT NULL
--
-- 因此使用者可以不選支付方式
-- =========================================================

create table if not exists public.payment_methods (
    id uuid primary key
        default gen_random_uuid(),

    name text not null,

    icon text,

    is_active boolean
        not null
        default true,

    sort_order integer
        not null
        default 0,

    created_at timestamptz
        not null
        default now()
);


-- =========================================================
-- 6. Transactions
-- 核心交易資料
--
-- type:
-- expense = 支出
-- income  = 收入
-- =========================================================

create table if not exists public.transactions (
    id uuid primary key
        default gen_random_uuid(),

    ledger_id uuid not null
        references public.ledgers(id)
        on delete cascade,

    type text not null
        check (
            type in (
                'expense',
                'income'
            )
        ),

    amount numeric(12,2) not null
        check (amount > 0),

    category_id uuid not null
        references public.categories(id),

    title text not null,

    transaction_date date not null
        default current_date,

    -- 誰付款 / 誰收到
    -- MVP 非必填
    payer_id uuid
        references auth.users(id)
        on delete set null,

    -- 支付方式
    -- MVP 非必填
    payment_method_id uuid
        references public.payment_methods(id)
        on delete set null,

    note text,

    created_by uuid not null
        references auth.users(id)
        on delete cascade,

    created_at timestamptz
        not null
        default now(),

    updated_at timestamptz
        not null
        default now()
);


-- =========================================================
-- 7. Transaction Participants
-- 預留未來「多人分帳」
--
-- MVP 暫時不使用
--
-- 例如：
--
-- 一筆 $900 火鍋
--
-- A 應付 300
-- B 應付 300
-- C 應付 300
--
-- 未來可以在這裡紀錄
-- =========================================================

create table if not exists public.transaction_participants (
    transaction_id uuid not null
        references public.transactions(id)
        on delete cascade,

    user_id uuid not null
        references auth.users(id)
        on delete cascade,

    share_amount numeric(12,2),

    share_ratio numeric(8,5),

    created_at timestamptz
        not null
        default now(),

    primary key (
        transaction_id,
        user_id
    ),

    check (
        share_amount is not null
        or share_ratio is not null
    ),

    check (
        share_amount is null
        or share_amount >= 0
    ),

    check (
        share_ratio is null
        or (
            share_ratio >= 0
            and share_ratio <= 1
        )
    )
);


-- =========================================================
-- 8. AI Messages
-- 預留 AI Assistant
-- =========================================================

create table if not exists public.ai_messages (
    id uuid primary key
        default gen_random_uuid(),

    ledger_id uuid not null
        references public.ledgers(id)
        on delete cascade,

    user_id uuid
        references auth.users(id)
        on delete set null,

    role text not null
        check (
            role in (
                'user',
                'assistant',
                'system'
            )
        ),

    content text not null,

    created_at timestamptz
        not null
        default now()
);


-- =========================================================
-- 9. Indexes
-- =========================================================

create index if not exists idx_ledgers_owner
on public.ledgers(owner_id);


create index if not exists idx_ledger_members_user
on public.ledger_members(user_id);


create index if not exists idx_transactions_ledger
on public.transactions(ledger_id);


create index if not exists idx_transactions_date
on public.transactions(transaction_date);


create index if not exists idx_transactions_category
on public.transactions(category_id);


create index if not exists idx_transactions_payer
on public.transactions(payer_id);


create index if not exists idx_ai_messages_ledger
on public.ai_messages(ledger_id);


-- =========================================================
-- 10. Default Categories
-- =========================================================

insert into public.categories
    (type, name, icon, sort_order)
values

-- Expense
('expense', '餐飲', '🍜', 1),
('expense', '交通', '🚗', 2),
('expense', '住宿', '🏠', 3),
('expense', '購物', '🛒', 4),
('expense', '娛樂', '🎬', 5),
('expense', '醫療', '💊', 6),
('expense', '寵物', '🐱', 7),
('expense', '帳單', '🧾', 8),
('expense', '其他', '📦', 99),

-- Income
('income', '薪資', '💰', 1),
('income', '獎金', '🎁', 2),
('income', '退款', '↩️', 3),
('income', '收款', '🤝', 4),
('income', '利息', '🏦', 5),
('income', '投資', '📈', 6),
('income', '其他', '📦', 99)

on conflict do nothing;


-- =========================================================
-- 11. Default Payment Methods
-- =========================================================

insert into public.payment_methods
    (name, icon, sort_order)
values

('現金', '💵', 1),
('信用卡', '💳', 2),
('簽帳金融卡', '💳', 3),
('LINE Pay', '📱', 4),
('Apple Pay', '', 5),
('街口支付', '📱', 6),
('銀行轉帳', '🏦', 7),
('其他', '💰', 99)

on conflict do nothing;


-- =========================================================
-- 12. Enable Row Level Security
-- =========================================================

alter table public.profiles
enable row level security;

alter table public.ledgers
enable row level security;

alter table public.ledger_members
enable row level security;

alter table public.categories
enable row level security;

alter table public.payment_methods
enable row level security;

alter table public.transactions
enable row level security;

alter table public.transaction_participants
enable row level security;

alter table public.ai_messages
enable row level security;


-- =========================================================
-- 13. Helper Function
-- 判斷目前登入者是否為帳本成員
-- =========================================================

create or replace function public.is_ledger_member(
    p_ledger_id uuid
)
returns boolean
language sql
security definer
set search_path = public
stable
as $$
    select exists (
        select 1
        from public.ledger_members
        where ledger_id = p_ledger_id
          and user_id = auth.uid()
    );
$$;


-- =========================================================
-- 14. Profiles RLS
-- =========================================================

drop policy if exists "Users can view own profile"
on public.profiles;

create policy "Users can view own profile"
on public.profiles
for select
using (
    id = auth.uid()
);


drop policy if exists "Users can update own profile"
on public.profiles;

create policy "Users can update own profile"
on public.profiles
for update
using (
    id = auth.uid()
);


-- =========================================================
-- 15. Ledgers RLS
-- =========================================================

drop policy if exists "Members can view ledgers"
on public.ledgers;

create policy "Members can view ledgers"
on public.ledgers
for select
using (
    owner_id = auth.uid()
    or public.is_ledger_member(id)
);


drop policy if exists "Users can create ledgers"
on public.ledgers;

create policy "Users can create ledgers"
on public.ledgers
for insert
with check (
    owner_id = auth.uid()
);


drop policy if exists "Owners can update ledgers"
on public.ledgers;

create policy "Owners can update ledgers"
on public.ledgers
for update
using (
    owner_id = auth.uid()
);


drop policy if exists "Owners can delete ledgers"
on public.ledgers;

create policy "Owners can delete ledgers"
on public.ledgers
for delete
using (
    owner_id = auth.uid()
);


-- =========================================================
-- 16. Ledger Members RLS
-- =========================================================

drop policy if exists "Members can view ledger members"
on public.ledger_members;

create policy "Members can view ledger members"
on public.ledger_members
for select
using (
    public.is_ledger_member(ledger_id)
    or exists (
        select 1
        from public.ledgers
        where id = ledger_id
          and owner_id = auth.uid()
    )
);


drop policy if exists "Owners can add ledger members"
on public.ledger_members;

create policy "Owners can add ledger members"
on public.ledger_members
for insert
with check (
    exists (
        select 1
        from public.ledgers
        where id = ledger_id
          and owner_id = auth.uid()
    )
);


drop policy if exists "Owners can remove ledger members"
on public.ledger_members;

create policy "Owners can remove ledger members"
on public.ledger_members
for delete
using (
    exists (
        select 1
        from public.ledgers
        where id = ledger_id
          and owner_id = auth.uid()
    )
);


-- =========================================================
-- 17. Categories RLS
-- =========================================================
--
-- MVP 分類為系統共用
-- 所有人可以讀取
-- 不允許前端任意修改
-- =========================================================

drop policy if exists "Authenticated users can view categories"
on public.categories;

create policy "Authenticated users can view categories"
on public.categories
for select
to authenticated
using (
    true
);


-- =========================================================
-- 18. Payment Methods RLS
-- =========================================================

drop policy if exists "Authenticated users can view payment methods"
on public.payment_methods;

create policy "Authenticated users can view payment methods"
on public.payment_methods
for select
to authenticated
using (
    true
);


-- =========================================================
-- 19. Transactions RLS
-- =========================================================

drop policy if exists "Members can view transactions"
on public.transactions;

create policy "Members can view transactions"
on public.transactions
for select
using (
    public.is_ledger_member(ledger_id)
);


drop policy if exists "Members can create transactions"
on public.transactions;

create policy "Members can create transactions"
on public.transactions
for insert
with check (
    public.is_ledger_member(ledger_id)
    and created_by = auth.uid()
);


drop policy if exists "Creators can update transactions"
on public.transactions;

create policy "Creators can update transactions"
on public.transactions
for update
using (
    created_by = auth.uid()
)
with check (
    created_by = auth.uid()
);


drop policy if exists "Creators can delete transactions"
on public.transactions;

create policy "Creators can delete transactions"
on public.transactions
for delete
using (
    created_by = auth.uid()
);


-- =========================================================
-- 20. Transaction Participants RLS
-- 預留未來分帳功能
-- =========================================================

drop policy if exists "Members can view participants"
on public.transaction_participants;

create policy "Members can view participants"
on public.transaction_participants
for select
using (
    exists (
        select 1
        from public.transactions t
        where t.id = transaction_id
          and public.is_ledger_member(t.ledger_id)
    )
);


-- =========================================================
-- 21. AI Messages RLS
-- 預留 AI Assistant
-- =========================================================

drop policy if exists "Members can view AI messages"
on public.ai_messages;

create policy "Members can view AI messages"
on public.ai_messages
for select
using (
    public.is_ledger_member(ledger_id)
);


drop policy if exists "Members can create AI messages"
on public.ai_messages;

create policy "Members can create AI messages"
on public.ai_messages
for insert
with check (
    public.is_ledger_member(ledger_id)
    and user_id = auth.uid()
);


-- =========================================================
-- 22. Create Profile Automatically
-- 使用者註冊時自動建立 profiles
-- =========================================================

create or replace function public.handle_new_user()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin

    insert into public.profiles (
        id,
        display_name
    )
    values (
        new.id,
        coalesce(
            new.raw_user_meta_data->>'display_name',
            new.raw_user_meta_data->>'name',
            split_part(new.email, '@', 1)
        )
    );

    return new;

end;
$$;


drop trigger if exists on_auth_user_created
on auth.users;


create trigger on_auth_user_created
after insert on auth.users
for each row
execute procedure public.handle_new_user();


-- =========================================================
-- 23. Automatically Add Owner as Ledger Member
-- 建立帳本後自動加入 owner
-- =========================================================

create or replace function public.handle_new_ledger()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin

    insert into public.ledger_members (
        ledger_id,
        user_id,
        role
    )
    values (
        new.id,
        new.owner_id,
        'owner'
    )
    on conflict (
        ledger_id,
        user_id
    )
    do nothing;

    return new;

end;
$$;


drop trigger if exists on_ledger_created
on public.ledgers;


create trigger on_ledger_created
after insert on public.ledgers
for each row
execute procedure public.handle_new_ledger();


-- =========================================================
-- 24. Updated At Function
-- =========================================================

create or replace function public.update_updated_at()
returns trigger
language plpgsql
as $$
begin
    new.updated_at = now();
    return new;
end;
$$;


drop trigger if exists profiles_updated_at
on public.profiles;

create trigger profiles_updated_at
before update on public.profiles
for each row
execute procedure public.update_updated_at();


drop trigger if exists ledgers_updated_at
on public.ledgers;

create trigger ledgers_updated_at
before update on public.ledgers
for each row
execute procedure public.update_updated_at();


drop trigger if exists transactions_updated_at
on public.transactions;

create trigger transactions_updated_at
before update on public.transactions
for each row
execute procedure public.update_updated_at();