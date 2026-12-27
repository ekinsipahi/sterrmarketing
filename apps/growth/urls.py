from django.urls import path

from . import accounts, api, views

app_name = "growth"

urlpatterns = [
    path("start/", views.start, {"lang": "en"}, name="start_en"),
    path("tr/basla/", views.start, {"lang": "tr"}, name="start_tr"),
    path("order/", views.order, name="order"),
    path("order/done/", views.success, name="success"),
    path("growth/stripe/webhook/", views.webhook, name="webhook"),
    path("growth/api/stripe-event/", api.passed_on, name="passed_on"),
    # The delivery network reads the paid packages here and sends nothing back (see api.py).
    path("growth/api/subscriptions/", api.subscriptions, name="api_subscriptions"),
    path("growth/api/stats/", api.stats, name="api_stats"),
    path("account/", accounts.account, name="account"),
    path("account/signup/", accounts.signup, name="signup"),
    path("account/signup/code/", accounts.signup_code, name="signup_code"),
    path("account/login/", accounts.login_view, name="login"),
    path("account/logout/", accounts.logout_view, name="logout"),
    path("account/google/", accounts.google_start, name="google"),
    path("account/google/complete/", accounts.google_complete, name="google_complete"),
    path("account/subscriptions/<int:sub_id>/start/", accounts.pay, name="pay"),
    path("account/subscriptions/<int:sub_id>/username/", accounts.handle, name="handle"),
    path("account/subscriptions/<int:sub_id>/cancel/", accounts.cancel, name="cancel"),
    path("account/subscriptions/<int:sub_id>/resume/", accounts.resume, name="resume"),
    path("account/view/<int:user_id>/", accounts.view_as, name="view_as"),
    path("account/billing/", accounts.billing_portal, name="billing"),
    path("account/password/", accounts.reset_request, name="reset"),
    path("account/password/new/", accounts.set_password, name="set_password"),
    path("account/password/<str:uidb64>/<str:token>/", accounts.reset_confirm, name="reset_confirm"),
]
