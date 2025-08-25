"""
ASGI config for auto_trade_system project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/asgi/
"""

import os

from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "auto_trade_system.settings")

# HTTP handled by Django ASGI application
dj_asgi_app = get_asgi_application()

# WebSocket routing placeholder; to be populated by okx_trade.routing
try:
    from okx_trade.routing import websocket_urlpatterns  # type: ignore
except Exception:
    websocket_urlpatterns = []

application = ProtocolTypeRouter({
    "http": dj_asgi_app,
    "websocket": AuthMiddlewareStack(URLRouter(websocket_urlpatterns)),
})
