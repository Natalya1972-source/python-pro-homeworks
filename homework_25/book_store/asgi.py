import os

from channels.auth import AuthMiddlewareStack
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.security.websocket import AllowedHostsOriginValidator
from django.core.asgi import get_asgi_application


os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "book_store.settings",
)


django_asgi_app = get_asgi_application()


from orders.routing import websocket_urlpatterns


application = ProtocolTypeRouter(
    {

        # Звичайні HTTP-запити.

        "http": django_asgi_app,

        # WebSocket-з'єднання.

        "websocket": AllowedHostsOriginValidator(
            AuthMiddlewareStack(
                URLRouter(
                    websocket_urlpatterns
                )
            )
        ),

    }
)
