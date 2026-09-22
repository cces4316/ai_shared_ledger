from supabase_client import supabase

#取得指定帳本當月份的支出分類統計
def get_monthly_expense_summary(
    ledger_id: str,
    year: int | None = None,
    month: int | None = None
):
    """
    取得指定帳本當月份的支出分類統計
    """

    response = (
        supabase
        .table("transactions")
        .select("""
            amount,
            transaction_date,
            category:categories(
                id,
                name
            )
        """)
        .eq("ledger_id", ledger_id)
        .eq("type", "expense")
        .execute()
    )

    transactions = response.data or []

    # 取得目前月份
    from datetime import date

    today = date.today()

    if year is None:
        year = today.year

    if month is None:
        month = today.month

    current_month = f"{year:04d}-{month:02d}"

    # 只保留本月資料
    monthly_transactions = [
        transaction
        for transaction in transactions
        if transaction.get("transaction_date", "").startswith(
            current_month
        )
    ]

    # 分類統計
    category_totals = {}

    for transaction in monthly_transactions:
        category = transaction.get("category") or {}
        category_name = category.get("name") or "其他"

        amount = float(transaction.get("amount") or 0)

        category_totals[category_name] = (
            category_totals.get(category_name, 0)
            + amount
        )

    # 依金額由大到小排序
    sorted_categories = sorted(
        category_totals.items(),
        key=lambda item: item[1],
        reverse=True
    )

    total_expense = sum(
        category_totals.values()
    )

    return {
        "month": current_month,
        "total_expense": total_expense,
        "categories": [
            {
                "category": category,
                "amount": amount
            }
            for category, amount in sorted_categories
        ]
    }

def get_category_analysis(
    ledger_id: str,
    year: int | None = None,
    month: int | None = None
):
    """
    分析指定月份的支出分類。

    回傳：
    - 該月份總支出
    - 各分類支出金額
    - 各分類占比
    - 最高支出分類
    """

    from datetime import date

    # =========================
    # 1. 決定查詢月份
    # =========================

    today = date.today()

    if year is None:
        year = today.year

    if month is None:
        month = today.month

    current_month = f"{year:04d}-{month:02d}"

    # =========================
    # 2. 從 Supabase 取得支出
    # =========================

    response = (
        supabase
        .table("transactions")
        .select("""
            amount,
            transaction_date,
            category:categories(
                id,
                name
            )
        """)
        .eq("ledger_id", ledger_id)
        .eq("type", "expense")
        .execute()
    )

    transactions = response.data or []

    # =========================
    # 3. 篩選指定月份
    # =========================

    monthly_transactions = [
        transaction
        for transaction in transactions
        if transaction.get("transaction_date", "").startswith(
            current_month
        )
    ]

    # =========================
    # 4. 計算分類金額
    # =========================

    category_totals = {}

    for transaction in monthly_transactions:

        category_data = transaction.get("category") or {}

        category_name = (
            category_data.get("name")
            or "其他"
        )

        amount = float(
            transaction.get("amount") or 0
        )

        category_totals[category_name] = (
            category_totals.get(category_name, 0)
            + amount
        )

    # =========================
    # 5. 計算總支出
    # =========================

    total_expense = sum(
        category_totals.values()
    )

    # =========================
    # 6. 整理分類分析
    # =========================

    categories = []

    for category, amount in sorted(
        category_totals.items(),
        key=lambda item: item[1],
        reverse=True
    ):

        if total_expense > 0:
            percentage = (
                amount / total_expense * 100
            )
        else:
            percentage = 0

        categories.append(
            {
                "category": category,
                "amount": round(amount, 2),
                "percentage": round(
                    percentage,
                    2
                )
            }
        )

    # =========================
    # 7. 找出最高支出分類
    # =========================

    if categories:

        top_category = categories[0]

    else:

        top_category = None

    # =========================
    # 8. 回傳結果
    # =========================

    return {
        "month": current_month,
        "total_expense": round(
            total_expense,
            2
        ),
        "category_count": len(
            categories
        ),
        "top_category": top_category,
        "categories": categories
    }

#取得指定帳本當月份的收入、支出與結餘
def get_monthly_income_expense_summary(ledger_id: str):
    """
    取得指定帳本當月份的收入、支出與結餘
    """

    response = (
        supabase
        .table("transactions")
        .select("""
            amount,
            type,
            transaction_date
        """)
        .eq("ledger_id", ledger_id)
        .execute()
    )

    transactions = response.data or []

    from datetime import date

    current_month = date.today().strftime("%Y-%m")

    monthly_transactions = [
        transaction
        for transaction in transactions
        if transaction.get("transaction_date", "").startswith(
            current_month
        )
    ]

    total_income = sum(
        float(transaction.get("amount") or 0)
        for transaction in monthly_transactions
        if transaction.get("type") == "income"
    )

    total_expense = sum(
        float(transaction.get("amount") or 0)
        for transaction in monthly_transactions
        if transaction.get("type") == "expense"
    )

    balance = total_income - total_expense

    return {
        "month": current_month,
        "total_income": total_income,
        "total_expense": total_expense,
        "balance": balance
    }

def get_monthly_comparison(
    ledger_id: str,
    current_year: int | None = None,
    current_month: int | None = None,
    compare_year: int | None = None,
    compare_month: int | None = None
):
    """
    比較本月與上個月的收入、支出與結餘
    """

    from datetime import date
    from calendar import monthrange

    today = date.today()

    if current_year is None:
        current_year = today.year

    if current_month is None:
        current_month = today.month

    # ==============================
    # 上個月
    # ==============================

    if compare_year is None or compare_month is None:

        if current_month == 1:
            compare_year = current_year - 1
            compare_month = 12
        else:
            compare_year = current_year
            compare_month = current_month - 1

    current_start = date(
        current_year,
        current_month,
        1
    )

    current_end = date(
        current_year,
        current_month,
        monthrange(
            current_year,
            current_month
        )[1]
    )

    compare_start = date(
        compare_year,
        compare_month,
        1
    )

    compare_end = date(
        compare_year,
        compare_month,
        monthrange(
            compare_year,
            compare_month
        )[1]
    )

    # ==============================
    # 從 Supabase 取得交易
    # ==============================

    response = (
        supabase
        .table("transactions")
        .select("""
            amount,
            type,
            transaction_date
        """)
        .eq("ledger_id", ledger_id)
        .gte(
            "transaction_date",
            str(compare_start)
        )
        .lte(
            "transaction_date",
            str(current_end)
        )
        .execute()
    )

    transactions = response.data or []

    # ==============================
    # 計算本月
    # ==============================

    current_income = 0
    current_expense = 0

    # ==============================
    # 計算上個月
    # ==============================

    compare_income = 0
    compare_expense = 0

    for transaction in transactions:

        amount = float(
            transaction.get("amount") or 0
        )

        transaction_type = transaction.get(
            "type"
        )

        transaction_date = transaction.get(
            "transaction_date"
        )

        if not transaction_date:
            continue

        transaction_date = date.fromisoformat(
            transaction_date
        )

        # 本月
        if current_start <= transaction_date <= current_end:

            if transaction_type == "income":
                current_income += amount

            elif transaction_type == "expense":
                current_expense += amount

        # 上個月
        elif compare_start <= transaction_date <= compare_end:

            if transaction_type == "income":
                compare_income += amount

            elif transaction_type == "expense":
                compare_expense += amount

    # ==============================
    # 計算結餘
    # ==============================

    current_balance = (
        current_income - current_expense
    )

    compare_balance = (
        compare_income - compare_expense
    )

    # ==============================
    # 計算變化
    # ==============================

    expense_change = (
        current_expense - compare_expense
    )

    income_change = (
        current_income - compare_income
    )

    balance_change = (
        current_balance - compare_balance
    )

    return {
        "current_month": f"{current_year}-{current_month:02d}",
        "compare_month": f"{compare_year}-{compare_month:02d}",

        "current": {
            "income": current_income,
            "expense": current_expense,
            "balance": current_balance
        },

        "compare": {
            "income": compare_income,
            "expense": compare_expense,
            "balance": compare_balance
        },

        "change": {
            "income": income_change,
            "expense": expense_change,
            "balance": balance_change
        }
    }


def get_transaction_query(
    ledger_id: str,
    start_date: str | None = None,
    end_date: str | None = None,
    min_amount: float | None = None,
    max_amount: float | None = None,
    category: str | None = None,
    keyword: str | None = None,
    transaction_type: str | None = None
):
    """
    查詢指定帳本的交易紀錄。

    支援條件：
    - 日期範圍
    - 最低金額
    - 最高金額
    - 分類
    - 關鍵字
    """

    query = (
        supabase
        .table("transactions")
        .select("""
            id,
            type,
            amount,
            title,
            transaction_date,
            note,
            category:categories(
                id,
                name
            )
        """)
        .eq("ledger_id", ledger_id)
    )

    # ========================================
    # 日期條件
    # ========================================

    if start_date:
        query = query.gte(
            "transaction_date",
            start_date
        )

    if end_date:
        query = query.lte(
            "transaction_date",
            end_date
        )

    # ========================================
    # 金額條件
    # ========================================

    if min_amount is not None:
        query = query.gte(
            "amount",
            min_amount
        )

    if max_amount is not None and max_amount > 0:
        query = query.lte("amount", max_amount)

    if transaction_type:
        query = query.eq("type", transaction_type)

    # ========================================
    # 查詢資料
    # ========================================

    response = query.execute()

    transactions = response.data or []

    # ========================================
    # 分類與關鍵字
    # ========================================

    filtered_transactions = []

    for transaction in transactions:

        # ------------------------------
        # 分類
        # ------------------------------

        transaction_category = (
            transaction.get("category")
            or {}
        )

        category_name = (
            transaction_category.get("name")
            or "其他"
        )

        if category:

            if category.lower() not in category_name.lower():
                continue

        # ------------------------------
        # 關鍵字
        # ------------------------------

        if keyword:

            title = (
                transaction.get("title")
                or ""
            )

            note = (
                transaction.get("note")
                or ""
            )

            keyword_lower = keyword.lower()

            if (
                keyword_lower not in title.lower()
                and keyword_lower not in note.lower()
            ):
                continue

        filtered_transactions.append(
            transaction
        )

    # ========================================
    # 排序
    # 金額由高到低
    # ========================================

    filtered_transactions.sort(
        key=lambda transaction:
            float(
                transaction.get("amount") or 0
            ),
        reverse=True
    )

    # ========================================
    # 整理輸出
    # ========================================

    results = []

    for transaction in filtered_transactions:

        category_data = (
            transaction.get("category")
            or {}
        )

        results.append(
            {
                "id": transaction.get("id"),

                "type": transaction.get(
                    "type"
                ),

                "amount": float(
                    transaction.get("amount") or 0
                ),

                "title": transaction.get(
                    "title"
                ),

                "transaction_date":
                    transaction.get(
                        "transaction_date"
                    ),

                "category":
                    category_data.get(
                        "name"
                    ) or "其他",

                "note":
                    transaction.get(
                        "note"
                    )
            }
        )

    return {
        "count": len(results),

        "transactions": results
    }