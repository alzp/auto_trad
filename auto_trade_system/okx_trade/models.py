from django.db import models


class Strategy(models.Model):
    class StrategyType(models.TextChoices):
        GRID = "grid", "网格交易"
        TREND = "trend", "趋势策略"
        RANGE = "range", "区间策略"

    class RiskLevel(models.TextChoices):
        CONSERVATIVE = "conservative", "保守"
        BALANCED = "balanced", "稳健"
        AGGRESSIVE = "aggressive", "激进"

    class Mode(models.TextChoices):
        SIMULATION = "simulation", "模拟盘"
        LIVE = "live", "实盘"

    symbol = models.CharField(max_length=50, help_text="例如: BTC-USDT")
    strategy_type = models.CharField(max_length=16, choices=StrategyType.choices)
    risk_level = models.CharField(max_length=16, choices=RiskLevel.choices)
    investment_amount = models.DecimalField(max_digits=18, decimal_places=8)
    mode = models.CharField(max_length=16, choices=Mode.choices, default=Mode.SIMULATION)
    is_active = models.BooleanField(default=True)
    parameters = models.JSONField(default=dict, blank=True)
    last_executed_at = models.DateTimeField(null=True, blank=True)
    ai_last_result = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"{self.symbol} - {self.strategy_type} ({self.mode})"


class Trade(models.Model):
    class Action(models.TextChoices):
        BUY = "buy", "买入"
        SELL = "sell", "卖出"

    class Status(models.TextChoices):
        PENDING = "pending", "待执行"
        FILLED = "filled", "已成交"
        FAILED = "failed", "失败"
        CANCELLED = "cancelled", "已取消"

    strategy = models.ForeignKey(Strategy, on_delete=models.CASCADE, related_name="trades")
    symbol = models.CharField(max_length=50)
    action = models.CharField(max_length=8, choices=Action.choices)
    price = models.DecimalField(max_digits=18, decimal_places=8)
    quantity = models.DecimalField(max_digits=28, decimal_places=12)
    amount = models.DecimalField(max_digits=28, decimal_places=12)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING)
    order_id = models.CharField(max_length=128, blank=True, default="")
    is_simulation = models.BooleanField(default=True)
    executed_at = models.DateTimeField(null=True, blank=True)
    ai_prompt = models.TextField(blank=True, default="")
    ai_response = models.JSONField(null=True, blank=True)
    error_message = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.symbol} {self.action} {self.quantity}@{self.price} ({self.status})"


class ExecutionLog(models.Model):
    strategy = models.ForeignKey(Strategy, on_delete=models.CASCADE, related_name="execution_logs")
    run_at = models.DateTimeField(auto_now_add=True)
    ai_prompt = models.TextField()
    ai_response = models.JSONField()
    action = models.CharField(max_length=8, choices=Trade.Action.choices)
    result_status = models.CharField(max_length=12, choices=Trade.Status.choices)
    error_message = models.TextField(blank=True, default="")

    def __str__(self) -> str:
        return f"ExecutionLog[{self.strategy_id}] {self.run_at} {self.result_status}"


class AccountBalance(models.Model):
    currency = models.CharField(max_length=16, default="USDT")
    available = models.DecimalField(max_digits=28, decimal_places=12, default=0)
    frozen = models.DecimalField(max_digits=28, decimal_places=12, default=0)
    is_simulation = models.BooleanField(default=True)
    obtained_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["currency", "is_simulation", "obtained_at"]),
        ]

    def __str__(self) -> str:
        return f"{self.currency} avail={self.available} frozen={self.frozen} sim={self.is_simulation}"


# Create your models here.
