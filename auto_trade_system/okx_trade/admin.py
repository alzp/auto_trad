from django.contrib import admin

from .models import Strategy, Trade, ExecutionLog, AccountBalance


@admin.register(Strategy)
class StrategyAdmin(admin.ModelAdmin):
    list_display = ("id", "symbol", "strategy_type", "risk_level", "investment_amount", "mode", "is_active", "last_executed_at")
    list_filter = ("strategy_type", "risk_level", "mode", "is_active")
    search_fields = ("symbol",)
    readonly_fields = ("created_at", "updated_at", "ai_last_result")


@admin.register(Trade)
class TradeAdmin(admin.ModelAdmin):
    list_display = ("id", "strategy", "symbol", "action", "price", "quantity", "status", "order_id", "is_simulation", "executed_at")
    list_filter = ("action", "status", "is_simulation")
    search_fields = ("symbol", "order_id")
    readonly_fields = ("created_at",)


@admin.register(ExecutionLog)
class ExecutionLogAdmin(admin.ModelAdmin):
    list_display = ("id", "strategy", "run_at", "action", "result_status")
    list_filter = ("result_status",)
    search_fields = ("strategy__symbol",)


@admin.register(AccountBalance)
class AccountBalanceAdmin(admin.ModelAdmin):
    list_display = ("id", "currency", "available", "frozen", "is_simulation", "obtained_at")
    list_filter = ("currency", "is_simulation")
    search_fields = ("currency",)

# Register your models here.
