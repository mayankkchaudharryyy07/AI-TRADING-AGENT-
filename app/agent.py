"""AI trading agent: OpenRouter + createPosition / closeAllPosition tools."""
import json
from typing import Any

from openai import OpenAI
from app.config import get_settings
from app.db import SessionLocal
from app.models import Invocations, Models, ToolCallType, ToolCalls
from app.prompt_text import PROMPT
from app.markets import MARKETS
from app.services.portfolio import get_portfolio
from app.services.positions import get_open_positions
from app.services.stock_data import get_indicators
from app.services.signer_bridge import create_position_via_bridge, close_all_via_bridge


def _account_dict(model: Models) -> dict[str, Any]:
    return {
        "id": model.id,
        "apiKey": model.lighterApiKey,
        "modelName": model.openRoutermodelName,
        "name": model.name,
        "invocationCount": model.invocationCount,
        "accountIndex": model.accountIndex,
    }


def _enrich_prompt(account: dict, all_indicator_data: str, portfolio: dict, open_positions: list | None) -> str:
    open_pos_str = ""
    if open_positions:
        open_pos_str = ", ".join(
            f"{p['symbol']} {p['position']} {p['sign']}" for p in open_positions
        )
    return (
        PROMPT.replace("{{INVOKATION_TIMES}}", str(account["invocationCount"]))
        .replace("{{OPEN_POSITIONS}}", open_pos_str)
        .replace("{{PORTFOLIO_VALUE}}", f"${portfolio['total']}")
        .replace("{{ALL_INDICATOR_DATA}}", all_indicator_data)
        .replace("{{AVAILABLE_CASH}}", f"${portfolio['available']}")
        .replace("{{CURRENT_ACCOUNT_VALUE}}", f"${portfolio['total']}")
        .replace("{{CURRENT_ACCOUNT_POSITIONS}}", str(open_positions or []))
    )


def invoke_agent(account: dict[str, Any]) -> str:
    """Run one agent invocation for the given account; return final text response."""
    from app.db import _init
    _init()
    settings = get_settings()
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=settings.openrouter_api_key,
    )

    all_indicator_data_parts = []
    for market_slug in MARKETS:
        market_id = MARKETS[market_slug]["marketId"]
        intraday = get_indicators("5m", market_id)
        long_term = get_indicators("4h", market_id)
        all_indicator_data_parts.append(
            f"""
    MARKET - {market_slug}
    Intraday (5m candles) (oldest → latest):
    Mid prices - [{','.join(map(str, intraday['midPrices']))}]
    EMA20 - [{','.join(map(str, intraday['ema20s']))}]
    MACD - [{','.join(map(str, intraday['macd']))}]

    Long Term (4h candles) (oldest → latest):
    Mid prices - [{','.join(map(str, long_term['midPrices']))}]
    EMA20 - [{','.join(map(str, long_term['ema20s']))}]
    MACD - [{','.join(map(str, long_term['macd']))}]
    """
        )
    all_indicator_data = "\n".join(all_indicator_data_parts)

    portfolio = get_portfolio(account["accountIndex"])
    open_positions = get_open_positions(account["apiKey"], account["accountIndex"])
    prompt = _enrich_prompt(account, all_indicator_data, portfolio, open_positions)

    db = SessionLocal()
    try:
        invocation = Invocations(modelId=account["id"], response="")
        db.add(invocation)
        db.commit()
        db.refresh(invocation)

        tools = [
            {
                "type": "function",
                "function": {
                    "name": "createPosition",
                    "description": "Open a position in the given market",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "symbol": {
                                "type": "string",
                                "enum": list(MARKETS.keys()),
                                "description": "The symbol to open the position at",
                            },
                            "side": {"type": "string", "enum": ["LONG", "SHORT"]},
                            "quantity": {"type": "number", "description": "The quantity of the position to open."},
                        },
                        "required": ["symbol", "side", "quantity"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "closeAllPosition",
                    "description": "Close all the currently open positions",
                    "parameters": {"type": "object", "properties": {}},
                },
            },
        ]

        messages = [{"role": "user", "content": prompt}]
        full_text = ""

        while True:
            response = client.chat.completions.create(
                model=account["modelName"],
                messages=messages,
                tools=tools,
                stream=False,
            )
            choice = response.choices[0]
            delta = choice.message
            if delta.content:
                full_text += delta.content or ""
            tool_calls = getattr(delta, "tool_calls") or []

            if not tool_calls:
                break

            messages.append(
                {
                    "role": "assistant",
                    "content": delta.content or "",
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                        }
                        for tc in tool_calls
                    ],
                }
            )

            for tc in tool_calls:
                name = tc.function.name
                args = json.loads(tc.function.arguments or "{}")
                result_text = ""
                if name == "createPosition":
                    symbol = args["symbol"]
                    side = args["side"]
                    quantity = float(args["quantity"])
                    # Do the opposite of what the AI infers (per original logic)
                    side = "SHORT" if side == "LONG" else "LONG"
                    create_position_via_bridge(
                        account["apiKey"],
                        account["accountIndex"],
                        symbol,
                        side,
                        quantity,
                    )
                    db.add(
                        ToolCalls(
                            invocationId=invocation.id,
                            toolCallType=ToolCallType.CREATE_POSITION,
                            metadata=json.dumps({"symbol": symbol, "side": side, "quantity": quantity}),
                        )
                    )
                    result_text = f"Position opened successfully for {quantity} {symbol}"
                elif name == "closeAllPosition":
                    close_all_via_bridge(account["apiKey"], account["accountIndex"])
                    db.add(
                        ToolCalls(
                            invocationId=invocation.id,
                            toolCallType=ToolCallType.CLOSE_POSITION,
                            metadata="",
                        )
                    )
                    result_text = "All positions closed successfully"
                db.commit()

                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": result_text,
                    }
                )

        invocation.response = full_text.strip()
        model = db.query(Models).filter(Models.id == account["id"]).first()
        if model:
            model.invocationCount = (model.invocationCount or 0) + 1
        db.commit()
        return full_text.strip()
    finally:
        db.close()


def run_agent_loop():
    """Load all models from DB and invoke agent for each (same as main() in index.ts)."""
    db = SessionLocal()
    try:
        models = db.query(Models).all()
        for model in models:
            invoke_agent(_account_dict(model))
    finally:
        db.close()
