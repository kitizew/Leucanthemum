from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),

    # API: /api/...
    path("api/", include("auth_app.urls")),




    # Сайт: / та /account
    path("", include("auth_app.urls")),
]
