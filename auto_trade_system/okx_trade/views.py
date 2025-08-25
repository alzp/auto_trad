from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpRequest, HttpResponse
from django.views.decorators.http import require_http_methods
from django.db.models import Sum

from .models import Strategy, Trade, AccountBalance
from .services import OkxClient, AIClient, build_analysis_prompt, MarketSnapshot


def dashboard(request: HttpRequest) -> HttpResponse:
    strategies = Strategy.objects.all().order_by("-created_at")[:20]
    recent_trades = Trade.objects.all().order_by("-created_at")[:20]
    balances = (
        AccountBalance.objects.order_by("-obtained_at")
        .values("currency", "is_simulation")
        .annotate(available=Sum("available"))
    )
    # 市场行情：默认拉取 BTC-USDT，若存在策略则拉取第一个策略的交易对
    symbol = strategies[0].symbol if strategies else "BTC-USDT"
    try:
        ticker = OkxClient().get_ticker(symbol)
    except Exception:
        ticker = MarketSnapshot(symbol=symbol, current_price=0, high24h=0, low24h=0, vol24h=0)
    return render(
        request,
        "okx_trade/dashboard.html",
        {
            "strategies": strategies,
            "trades": recent_trades,
            "balances": list(balances),
            "market": ticker,
        },
    )


@require_http_methods(["POST"]) 
def create_strategy(request: HttpRequest) -> HttpResponse:
    symbol = request.POST.get("symbol", "").strip()
    strategy_type = request.POST.get("strategy_type", Strategy.StrategyType.GRID)
    risk_level = request.POST.get("risk_level", Strategy.RiskLevel.BALANCED)
    investment_amount = request.POST.get("investment_amount", "0").strip()
    mode = request.POST.get("mode", Strategy.Mode.SIMULATION)
    if symbol and investment_amount:
        Strategy.objects.create(
            symbol=symbol,
            strategy_type=strategy_type,
            risk_level=risk_level,
            investment_amount=investment_amount,
            mode=mode,
        )
    return redirect("dashboard")


@require_http_methods(["POST"]) 
def execute_strategy(request: HttpRequest, strategy_id: int) -> JsonResponse:
    import json
    from django.utils import timezone

    strategy = Strategy.objects.get(pk=strategy_id)
    okx = OkxClient()
    ai = AIClient()

    snapshot = okx.get_ticker(strategy.symbol)
    # Simplified timeframe data placeholders
    tf = {"avg_price": snapshot.current_price, "min_price": snapshot.low24h, "max_price": snapshot.high24h, "price_change": 0, "volume_trend": "increasing"}
    prompt = build_analysis_prompt(strategy.symbol, snapshot, tf, tf, tf)
    ai_result = ai.analyze(prompt)

    action = ai_result.get("action", "hold")
    volume_pct = float(ai_result.get("volume_percentage", 0))
    if volume_pct < 0:
        volume_pct = 0
    if volume_pct > 100:
        volume_pct = 100

    trade = None
    result = {"status": "skipped", "reason": "hold"}
    if action in ("buy", "sell") and volume_pct > 0:
        amount = float(strategy.investment_amount) * volume_pct / 100.0
        if snapshot.current_price > 0:
            size = amount / snapshot.current_price
        else:
            size = 0
        # Place a market order placeholder
        api_resp = okx.place_order(strategy.symbol, action, size)
        trade = Trade.objects.create(
            strategy=strategy,
            symbol=strategy.symbol,
            action=action,
            price=snapshot.current_price,
            quantity=size,
            amount=amount,
            status=Trade.Status.FILLED if api_resp.get("simulated") else Trade.Status.PENDING,
            order_id=str(api_resp.get("orderId") or api_resp),
            is_simulation=(strategy.mode == Strategy.Mode.SIMULATION),
            ai_prompt=prompt,
            ai_response=ai_result,
        )
        result = {"status": "placed", "order": api_resp}

    strategy.last_executed_at = timezone.now()
    strategy.ai_last_result = ai_result
    strategy.save(update_fields=["last_executed_at", "ai_last_result"])

    return JsonResponse({"strategy_id": strategy.id, "action": action, "ai_result": ai_result, "result": result})


# Create your views here.
