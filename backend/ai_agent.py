from ai_tools import (
    get_monthly_expense_summary,
    get_monthly_income_expense_summary,
    get_monthly_comparison,
    get_transaction_query,
    get_category_analysis
)


TOOLS = {
    "monthly_expense": get_monthly_expense_summary,

    "monthly_income_expense":
        get_monthly_income_expense_summary,

    "monthly_comparison":
        get_monthly_comparison,

    "transaction_query":
        get_transaction_query,

    "category_analysis":
        get_category_analysis
}


TOOL_DEFINITIONS = [
    {
        "type": "function",
        "name": "monthly_expense",
        "description": (
            "取得指定帳本當月份的支出分類統計，"
            "包含本月總支出以及各支出分類金額。"
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "year": {
                    "type": "integer",
                    "description": "要查詢的年份，例如 2026"
                },
                "month": {
                    "type": "integer",
                    "description": "要查詢的月份，1 到 12"
                }
            },
            "required": [],
            "additionalProperties": False
        }
    },
    {
        "type": "function",
        "name": "category_analysis",
        "description": (
            "分析指定月份的支出分類。"
            "可以取得總支出、各分類支出金額、"
            "各分類占比，以及支出最高的分類。"
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "year": {
                    "type": "integer",
                    "description": (
                        "分析年份。"
                        "例如 2026。"
                        "如果使用者沒有指定年份，"
                        "則不要提供此參數。"
                    )
                },
                "month": {
                    "type": "integer",
                    "description": (
                        "分析月份，範圍 1 到 12。"
                        "如果使用者沒有指定月份，"
                        "則不要提供此參數。"
                    )
                }
            },
            "required": [],
            "additionalProperties": False
        }
    },
    {
        "type": "function",
        "name": "monthly_income_expense",
        "description": (
            "取得指定帳本當月份的收入、支出與結餘。"
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "ledger_id": {
                    "type": "string",
                    "description": "要分析的帳本 ID"
                }
            },
            "required": [],
            "additionalProperties": False
        }
    },
    {
        "type": "function",
        "name": "monthly_comparison",
        "description": (
            "比較指定帳本本月與上個月的收入、支出與結餘，"
            "並提供收入、支出與結餘的變化金額。"
        ),
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False
        }
    },
    {
        "type": "function",
        "name": "transaction_query",
        "description": (
            "查詢指定帳本的交易紀錄。"
            "可以依日期範圍、金額範圍、"
            "分類或關鍵字篩選交易。"
        ),
        "parameters": {
            "type": "object",

            "properties": {

                "start_date": {
                    "type": "string",
                    "description": "查詢開始日期，格式為 YYYY-MM-DD。只有需要日期範圍查詢時才提供。"
                },

                "end_date": {
                    "type": "string",
                    "description": "查詢結束日期，格式為 YYYY-MM-DD。只有需要日期範圍查詢時才提供。"
                },

                "min_amount": {
                    "type": "number",
                    "description": "最低交易金額。只有使用者明確指定最低金額時才提供。"
                },

                "max_amount": {
                    "type": "number",
                    "description": "最高交易金額。只有使用者明確指定最高金額時才提供。不要使用 0 代表未指定。"
                },

                "transaction_type": {
                    "type": "string",
                    "enum": [
                        "expense",
                        "income"
                    ],
                    "description": (
                        "交易類型。"
                        "使用者詢問支出時使用 expense；"
                        "詢問收入時使用 income。"
                        "如果使用者沒有指定收入或支出，"
                        "則不要提供此參數。"
                    )
                },

                "category": {
                    "type": "string",
                    "description": "交易分類。只有使用者指定分類時才提供。不要使用空字串代表未指定。"
                },

                "keyword": {
                    "type": "string",
                    "description": "交易標題或備註中的關鍵字。只有使用者指定關鍵字時才提供。不要使用空字串代表未指定。"
                }


            },

            "required": [],

            "additionalProperties": False
        }
    },
]

def execute_tool(
    tool_name: str,
    arguments: dict,
    ledger_id: str
):
    """
    執行 AI 選擇的工具。

    ledger_id 永遠由 Backend 提供，
    AI 不負責決定帳本。
    """

    if tool_name not in TOOLS:
        raise ValueError(
            f"找不到 AI Tool：{tool_name}"
        )

    tool = TOOLS[tool_name]

    arguments = arguments or {}

    # 防止 AI 修改目前帳本
    arguments.pop("ledger_id", None)

    # 目前 Tool 不需要 AI 傳入其他參數
    # 移除 AI 沒有實際指定的空值
    arguments = {
        key: value
        for key, value in arguments.items()
        if value is not None
        and value != ""
    }

    # 直接由 Backend 傳入 ledger_id
    return tool(
        ledger_id=ledger_id,
        **arguments
    )