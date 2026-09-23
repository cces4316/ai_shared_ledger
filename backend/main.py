from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from openai import OpenAI
from datetime import date
import os
import json
from supabase_client import supabase
from ai_agent import (
    TOOL_DEFINITIONS,
    execute_tool
)

from ai_tools import (
    get_monthly_comparison,
    get_transaction_query,
    get_category_analysis
)


# =========================
# 讀取環境變數
# =========================
load_dotenv()


# =========================
# FastAPI
# =========================
app = FastAPI(
    title="Shared Ledger AI Backend",
    description="AI 記帳助手 Python Backend",
    version="1.0.0"
)


# =========================
# CORS
# =========================
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://ai-shared-ledger-eta.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================
# OpenAI Client
# =========================
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)


# =========================
# Request 格式
# =========================
class AIQuestion(BaseModel):
    question: str
    ledger_id: str


# =========================
# 首頁
# =========================
@app.get("/")
def root():
    return {
        "message": "Shared Ledger AI Backend is running!"
    }


# =========================
# Health Check
# =========================
@app.get("/api/health")
def health_check():
    return {
        "status": "ok"
    }


# =========================
# API Key 設定確認
# =========================
@app.get("/api/config-check")
def config_check():

    api_key = os.getenv("OPENAI_API_KEY")

    return {
        "openai_api_key_configured": bool(api_key)
    }

# =========================
# transaction-query
# =========================
@app.get("/api/ai/transaction-query")
def transaction_query(
    ledger_id: str,
    start_date: str | None = None,
    end_date: str | None = None,
    min_amount: float | None = None,
    max_amount: float | None = None,
    category: str | None = None,
    keyword: str | None = None,
    transaction_type: str | None = None
):

    try:

        result = get_transaction_query(
            ledger_id=ledger_id,
            start_date=start_date,
            end_date=end_date,
            min_amount=min_amount,
            max_amount=max_amount,
            category=category,
            keyword=keyword,
            transaction_type=transaction_type
        )

        return {
            "success": True,
            "data": result
        }

    except Exception as e:

        import traceback

        print(
            traceback.format_exc()
        )

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )



# =========================
# AI 問答
# =========================
@app.post("/api/ai/ask")
def ask_ai(data: AIQuestion):

    try:
        question = data.question.strip()
        today = date.today().isoformat()

        print("\n========== AI REQUEST ==========")
        print("使用者問題：", question)
        print("目前帳本：", data.ledger_id)

        # ========================================
        # 第一階段：讓 AI 判斷是否需要使用 Tool
        # ========================================

        response = client.responses.create(
            model="gpt-5.6-luna",

            input=question,

        instructions=f"""
        你是 AI 記帳助手。

        使用者目前正在查看的帳本 ID 是：
        {data.ledger_id}

        這個帳本 ID 是系統提供的內部資訊。
        不要要求使用者提供帳本 ID。

        ========================================
        工具使用規則
        ========================================

        1. 月份支出

        如果使用者只詢問某月份的：
        - 總支出
        - 一共花多少錢
        - 這個月花了多少

        請使用 monthly_expense 工具。

        如果使用者詢問：
        - 各分類花多少
        - 哪個分類花最多
        - 支出分類分布
        - 各分類占比
        - 支出主要集中在哪些分類

        不要使用 monthly_expense，
        請使用 category_analysis 工具。

        2. 月收入支出
        如果使用者詢問：
        - 本月收入
        - 本月支出
        - 本月結餘
        - 收入和支出

        請使用 monthly_income_expense 工具。


        3. 月份比較
        如果使用者詢問：
        - 兩個月份的差異
        - 本月比上月多花多少
        - 某月比另一個月多花多少
        - 兩個月份的收入、支出或結餘比較

        請優先使用 monthly_comparison 工具。

        如果使用者明確指定兩個月份，
        請將：
        current_year
        current_month
        compare_year
        compare_month

        傳給 monthly_comparison。


        4. 交易查詢
        如果使用者詢問：
        - 最近有哪些交易
        - 某日期花了什麼
        - 某段期間有哪些支出
        - 超過某金額的支出
        - 低於某金額的支出
        - 某分類有哪些交易
        - 某筆交易
        - 找出特定關鍵字的交易

        請使用 transaction_query 工具。

        今天日期是：
        {today}

        請以這個日期作為所有相對日期判斷的基準。
        ========================================
        日期語意規則
        ========================================

        1. 「最近」或「近期」
        如果使用者沒有指定期間，
        預設查詢最近 30 天，包含今天。

        例如今天是 2026-09-22：

        「我最近有哪些超過 1000 元的支出？」

        應查詢：

        start_date = 2026-08-24
        end_date = 2026-09-22

        2. 「最近 7 天」
        查詢今天起往前 6 天至今天，包含今天。

        例如今天是 2026-09-22：

        start_date = 2026-09-16
        end_date = 2026-09-22

        3. 「最近 30 天」
        查詢今天起往前 29 天至今天，包含今天。

        例如今天是 2026-09-22：

        start_date = 2026-08-24
        end_date = 2026-09-22

        4. 「這週」
        查詢本週。

        5. 「上週」
        查詢上週。

        6. 「這個月」
        查詢本月。

        7. 「上個月」
        查詢上個月。

        8. 如果使用者明確指定日期範圍，
        以使用者指定的日期為準。



        ========================================
        交易類型
        ========================================

        如果使用者明確詢問「支出」，
        transaction_query 應只查詢 type = expense。

        如果使用者明確詢問「收入」，
        應只查詢 type = income。

        如果使用者沒有指定收入或支出，
        可以查詢所有交易。

        ========================================
        交易類型規則
        ========================================

        如果使用者詢問「支出」：

        transaction_type = "expense"

        例如：

        「最近有哪些超過 1000 元的支出？」

        應使用：

        transaction_query

        並包含：

        transaction_type = "expense"


        如果使用者詢問「收入」：

        transaction_type = "income"

        例如：

        「最近有哪些收入？」

        應使用：

        transaction_query

        並包含：

        transaction_type = "income"


        如果使用者沒有指定收入或支出：

        不要提供 transaction_type。

        5. 分類分析

        如果使用者詢問：
        - 各分類花多少
        - 哪個分類花最多
        - 支出分類分布
        - 各分類占比
        - 支出主要集中在哪些分類
        - 幫我分析支出分類

        請使用 category_analysis 工具。

        如果使用者指定年份與月份，
        請將 year 和 month 傳給工具。

        如果使用者沒有指定月份，
        則分析目前月份。

        ========================================
        回答方式
        ========================================

        使用繁體中文回答。

        Tool 執行完成後，
        請根據 Tool 回傳的實際資料回答。

        不要自行捏造交易資料。

        如果查不到符合條件的交易，
        請明確告知使用者沒有找到符合條件的交易。
        """

            ,tools=TOOL_DEFINITIONS
        )

        print("\n========== OPENAI RESPONSE ==========")

        for item in response.output:

            print(
                "TYPE:",
                item.type
            )

            if item.type == "function_call":

                print(
                    "TOOL NAME:",
                    item.name
                )

                print(
                    "TOOL ARGUMENTS:",
                    item.arguments
                )

        print("====================================")

        # ========================================
        # 找出 AI 要執行的所有 Tool
        # ========================================

        tool_calls = [
            item
            for item in response.output
            if item.type == "function_call"
        ]


        # ========================================
        # AI 沒有使用 Tool
        # ========================================

        if not tool_calls:

            print("⚠️ AI 沒有呼叫任何 Tool")

            return {
                "success": True,
                "answer": response.output_text
            }


        # ========================================
        # 執行所有 Tool
        # ========================================

        tool_outputs = []

        for tool_call in tool_calls:

            tool_name = tool_call.name

            arguments = json.loads(
                tool_call.arguments
            )

            print("\n========== TOOL EXECUTION ==========")

            print(
                "Tool：",
                tool_name
            )

            print(
                "Arguments：",
                arguments
            )

            print(
                "Ledger ID：",
                data.ledger_id
            )

            # 執行 Tool
            tool_result = execute_tool(
                tool_name,
                arguments,
                data.ledger_id
            )

            print(
                "Tool Result："
            )

            print(
                tool_result
            )

            print(
                "===================================="
            )

            # 將每一個 Tool 的結果
            # 對應回自己的 call_id
            tool_outputs.append(
                {
                    "type": "function_call_output",

                    "call_id": tool_call.call_id,

                    "output": json.dumps(
                        tool_result,
                        ensure_ascii=False
                    )
                }
            )


        # ========================================
        # 第二階段：
        # 將原本的 response.output
        # + 所有 Tool 結果
        # 一起交給 AI
        # ========================================

        final_response = client.responses.create(

            model="gpt-5.6-luna",

            input=[
                {
                    "role": "user",
                    "content": question
                },

                # 保留第一輪 AI 的所有 output
                *response.output,

                # 加入每一個 function call 的結果
                *tool_outputs
            ],

            tools=TOOL_DEFINITIONS
        )


        # ========================================
        # 最終回答
        # ========================================

        print(
            "\n========== FINAL AI RESPONSE =========="
        )

        print(
            final_response.output_text
        )

        print(
            "======================================="
        )

        return {
            "success": True,
            "answer": final_response.output_text
        }

    except Exception as e:

        import traceback

        print(
            "\n========== AI ERROR =========="
        )

        print(
            traceback.format_exc()
        )

        print(
            "=============================="
        )

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@app.get("/api/ai/monthly-income-expense")
def monthly_income_expense(ledger_id: str):
    try:
        result = get_monthly_income_expense_summary(
            ledger_id
        )

        return {
            "success": True,
            "data": result
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@app.get("/api/ai/monthly-comparison")
def monthly_comparison(ledger_id: str):

    try:

        result = get_monthly_comparison(
            ledger_id
        )

        return {
            "success": True,
            "data": result
        }

    except Exception as e:

        import traceback

        print(
            traceback.format_exc()
        )

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

@app.get("/api/ai/category-analysis")
def category_analysis(
    ledger_id: str,
    year: int | None = None,
    month: int | None = None
):
    try:
        result = get_category_analysis(
            ledger_id=ledger_id,
            year=year,
            month=month
        )

        return {
            "success": True,
            "data": result
        }

    except Exception as e:
        import traceback

        print(traceback.format_exc())

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )