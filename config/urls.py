from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("apps.growth.urls")),
    path("", include("apps.pages.urls")),
]

handler404 = "apps.pages.views.not_found"
