Project structure

auto_trade_system/
- auto_trade_system/
  - __init__.py (PyMySQL installs as MySQLdb)
  - asgi.py (Channels router: HTTP + WebSocket)
  - settings.py (env-driven, MySQL, Channels, OKX/OpenAI settings)
  - urls.py (routes include okx_trade)
  - wsgi.py
- okx_trade/
  - __init__.py (default_app_config)
  - admin.py (register Strategy, Trade, ExecutionLog, AccountBalance)
  - apps.py (lightweight scheduler loop)
  - migrations/ (0001_initial.py)
  - models.py (Strategy, Trade, ExecutionLog, AccountBalance)
  - services.py (OkxClient, AIClient, build_analysis_prompt)
  - views.py (dashboard, create_strategy, execute_strategy)
  - urls.py
  - routing.py (websocket_urlpatterns)
  - ws.py (DashboardConsumer)
  - templates/okx_trade/dashboard.html (ECharts, tables, quick create)
- static/.keep
- requirements.txt
- manage.py

Notes
- .env expected at workspace root with DB, OKX, OPENAI keys and flags
- Websocket endpoint: ws://host/ws/dashboard/
- Dashboard: /
- Execution endpoint: /execute/<strategy_id>/ (POST)

