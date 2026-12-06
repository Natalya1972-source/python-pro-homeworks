from django.urls import path

from . import views
from . import webhooks
from . import demo


app_name = "payments"


urlpatterns = [

    path(
        "checkout/<int:order_id>/",
        views.checkout_view,
        name="checkout",
    ),

    path(
        "webhook/",
        webhooks.stripe_webhook,
        name="webhook",
    ),

    path(
        "demo/<int:order_id>/",
        demo.demo_checkout,
        name="demo",
    ),

]
