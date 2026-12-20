from .settings import *


# ======================================
# TEST MODE
# ======================================

TESTING = True

DEBUG = False

DEBUG_TOOLBAR_ENABLED = False


INSTALLED_APPS = [
    app for app in INSTALLED_APPS
    if app != "debug_toolbar"
]


MIDDLEWARE = [
    middleware for middleware in MIDDLEWARE
    if middleware != (
        "debug_toolbar.middleware.DebugToolbarMiddleware"
    )
]


# ======================================
# TEST DATABASE
# ======================================

DATABASES = {
    **DATABASES,
    "default": {
        **DATABASES["default"],
        "TEST": {
            "NAME": "test_bookstore_24",
        },
    },
}


if DATABASES["default"]["NAME"] == "test_bookstore_24":
    raise RuntimeError(
        "Робоча та тестова бази повинні бути різними."
    )


# ======================================
# TEST CACHE
# ======================================

CACHES = {
    "default": {
        "BACKEND": (
            "django.core.cache.backends.locmem.LocMemCache"
        ),
    },
}


# ======================================
# TEST WEBSOCKETS
# ======================================

CHANNEL_LAYERS = {
    "default": {
        "BACKEND": (
            "channels.layers.InMemoryChannelLayer"
        ),
    },
}


# ======================================
# TEST EMAIL
# ======================================

EMAIL_BACKEND = (
    "django.core.mail.backends.locmem.EmailBackend"
)


# ======================================
# TEST CELERY
# ======================================

CELERY_BROKER_URL = "memory://"

CELERY_RESULT_BACKEND = "cache+memory://"

CELERY_TASK_ALWAYS_EAGER = True

CELERY_TASK_EAGER_PROPAGATES = True


# ======================================
# TEST STRIPE
# ======================================

STRIPE_PUBLIC_KEY = ""

STRIPE_SECRET_KEY = ""

STRIPE_WEBHOOK_SECRET = ""