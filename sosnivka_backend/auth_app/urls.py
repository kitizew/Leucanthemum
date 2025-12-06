from django.urls import path
from . import views
urlpatterns = [

    # ---------- HTML сторінки ----------
    path("", views.login_page),              # Головна — авторизація
    path("account/", views.account_page),      # Альяс
    path("server/", views.server_page),
    path("candle/", views.candle_page),

    # ---------- Телефон + Telegram авторизація ----------
    path("register/phone", views.register_phone),
    path("telegram/finish", views.telegram_finish),
    path("check_session", views.check_session),

    # ---------- Email авторизація ----------
    path("register/", views.register_user),
    path("login/", views.login_user),
    path("login/phone", views.login_phone),

    path("api/profile", views.get_profile),

    path("candles/boost", views.candle_boost),
    path("candles", views.candle_list),
    path("candles/create", views.candle_create),

    # ---------- Ping ----------
    path("ping/", views.ping),
]

