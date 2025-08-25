from django.apps import AppConfig
from threading import Thread
import time


def _scheduler_loop():
    from django.utils import timezone
    from .models import Strategy
    from .services import OkxClient, AIClient, build_analysis_prompt

    okx = OkxClient()
    ai = AIClient()
    while True:
        try:
            for s in Strategy.objects.filter(is_active=True):
                snapshot = okx.get_ticker(s.symbol)
                tf = {"avg_price": snapshot.current_price, "min_price": snapshot.low24h, "max_price": snapshot.high24h, "price_change": 0, "volume_trend": "increasing"}
                prompt = build_analysis_prompt(s.symbol, snapshot, tf, tf, tf)
                ai_result = ai.analyze(prompt)
                s.ai_last_result = ai_result
                s.last_executed_at = timezone.now()
                s.save(update_fields=["ai_last_result", "last_executed_at"])
        except Exception:
            pass
        time.sleep(30)


class OkxTradeConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "okx_trade"

    def ready(self):
        # Start lightweight scheduler thread
        t = Thread(target=_scheduler_loop, daemon=True)
        t.start()
