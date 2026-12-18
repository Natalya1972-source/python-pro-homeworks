import os
import sys

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent


# ======================================
# SECURITY
# ======================================

SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]

DEBUG = os.getenv(
    "DJANGO_DEBUG", "True"
).lower() == "true"

ALLOWED_HOSTS = [
    "localhost",
    "127.0.0.1",
]


# ======================================
# APPLICATIONS
# ======================================

INSTALLED_APPS = [
    "daphne",
    "channels",

    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    "debug_toolbar",

    "books",
    "accounts",
    "cart",
    "orders",
    "payments",
]


# ======================================
# MIDDLEWARE
# ======================================

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "debug_toolbar.middleware.DebugToolbarMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "books.middleware.RequestLoggingMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "book_store.urls"


# ======================================
# TEMPLATES
# ======================================

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",

        "DIRS": [
            BASE_DIR / "templates",
        ],

        "APP_DIRS": True,

        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]


# ======================================
# WSGI AND ASGI
# ======================================

WSGI_APPLICATION = "book_store.wsgi.application"

ASGI_APPLICATION = "book_store.asgi.application"


# ======================================
# POSTGRESQL
# ======================================

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",

        "NAME": os.environ["POSTGRES_DB"],
        "USER": os.environ["POSTGRES_USER"],
        "PASSWORD": os.environ["POSTGRES_PASSWORD"],

        "HOST": os.getenv(
            "POSTGRES_HOST", "db"
        ),

        "PORT": os.getenv(
            "POSTGRES_PORT", "5432"
        ),
    }
}


# ======================================
# REDIS
# ======================================

REDIS_HOST = os.getenv(
    "REDIS_HOST", "redis"
)

REDIS_PORT = os.getenv(
    "REDIS_PORT", "6379"
)


# ======================================
# CACHE
# ======================================

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",

        "LOCATION": (
            f"redis://{REDIS_HOST}:{REDIS_PORT}/1"
        ),
    }
}


# ======================================
# DJANGO CHANNELS — WEBSOCKETS
# ======================================

CHANNEL_LAYERS = {
    "default": {
        "BACKEND": (
            "channels_redis.core.RedisChannelLayer"
        ),

        "CONFIG": {
            "hosts": [
                {
                    "address": (
                        f"redis://{REDIS_HOST}:{REDIS_PORT}/4"
                    ),

                    # Тайм-аут читання Redis

                    "socket_timeout": 15,

                    # Тайм-аут підключення Redis

                    "socket_connect_timeout": 5,
                },
            ],
        },
    },
}


# ======================================
# AUTHENTICATION
# ======================================

AUTH_USER_MODEL = "accounts.CustomUser"

LOGIN_URL = "login"

LOGIN_REDIRECT_URL = "/"

LOGOUT_REDIRECT_URL = "/"


AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]


# ======================================
# LANGUAGE AND TIME ZONE
# ======================================

LANGUAGE_CODE = "uk"

LANGUAGES = [
    ("uk", "Українська"),
    ("en", "English"),
]

TIME_ZONE = "Europe/Kyiv"

USE_I18N = True

USE_TZ = True

LOCALE_PATHS = [
    BASE_DIR / "locale",
]


# ======================================
# STATIC FILES
# ======================================

STATIC_URL = "/static/"

STATIC_ROOT = BASE_DIR / "staticfiles"


# ======================================
# MEDIA FILES — ОБКЛАДИНКИ КНИГ
# ======================================

MEDIA_URL = "/media/"

MEDIA_ROOT = BASE_DIR / "media"


# ======================================
# EMAIL
# ======================================

EMAIL_BACKEND = (
    "django.core.mail.backends.console.EmailBackend"
)

DEFAULT_FROM_EMAIL = "bookstore@example.com"


# ======================================
# DEBUG TOOLBAR
# ======================================

INTERNAL_IPS = [
    "127.0.0.1",
]


# ======================================
# LOGGING
# ======================================

LOGGING = {
    "version": 1,

    "disable_existing_loggers": False,

    "formatters": {
        "verbose": {
            "format": (
                "{levelname} {asctime} "
                "{name} {message}"
            ),
            "style": "{",
        },
    },

    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "verbose",
        },
    },

    "loggers": {
        "books": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": False,
        },

        "orders": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": False,
        },

        "payments": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": False,
        },
    },
}


# ======================================
# STRIPE — ПЛАТІЖНА СИСТЕМА
# ======================================

STRIPE_PUBLIC_KEY = os.getenv(
    "STRIPE_PUBLIC_KEY", ""
)

STRIPE_SECRET_KEY = os.getenv(
    "STRIPE_SECRET_KEY", ""
)

STRIPE_WEBHOOK_SECRET = os.getenv(
    "STRIPE_WEBHOOK_SECRET", ""
)

STRIPE_CURRENCY = os.getenv(
    "STRIPE_CURRENCY", "uah"
).lower()


# ======================================
# DEMO PAYMENT
# ======================================

PAYMENT_DEMO_ENABLED = os.getenv(
    "PAYMENT_DEMO_ENABLED", "False"
).lower() == "true"


# ======================================
# DEFAULT PRIMARY KEY
# ======================================

DEFAULT_AUTO_FIELD = (
    "django.db.models.BigAutoField"
)


# ======================================
# DEBUG TOOLBAR CONFIGURATION
# ======================================

TESTING = "test" in sys.argv

DEBUG_TOOLBAR_ENABLED = DEBUG and not TESTING

if not DEBUG_TOOLBAR_ENABLED:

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
# CELERY CONFIGURATION
# ======================================

CELERY_BROKER_URL = (
    os.getenv("CELERY_BROKER_URL")
    or f"redis://{REDIS_HOST}:{REDIS_PORT}/2"
)

CELERY_RESULT_BACKEND = (
    os.getenv("CELERY_RESULT_BACKEND")
    or f"redis://{REDIS_HOST}:{REDIS_PORT}/3"
)

CELERY_ACCEPT_CONTENT = ["json"]

CELERY_TASK_SERIALIZER = "json"

CELERY_RESULT_SERIALIZER = "json"

CELERY_TIMEZONE = TIME_ZONE

CELERY_ENABLE_UTC = True

CELERY_TASK_TRACK_STARTED = True

CELERY_RESULT_EXPIRES = 3600


# ======================================
# CHANNELS — TEST CONFIGURATION
# ======================================

if TESTING:

    CHANNEL_LAYERS = {
        "default": {
            "BACKEND": (
                "channels.layers.InMemoryChannelLayer"
            ),
        },
    }
