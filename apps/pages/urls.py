from django.urls import path

from . import site, views

app_name = "pages"

urlpatterns = [
    path(address.lstrip("/"), views.page, {"key": key, "lang": code}, name=f"{key}_{code}")
    for key, paths in site.PATHS.items() for code, address in paths.items()
] + [
    path("websites/start/", views.plan_checkout, name="plan_checkout"),
    path("thanks/", views.done, name="done"),
    path("sitemap.xml", views.sitemap, name="sitemap"),
    path("robots.txt", views.robots, name="robots"),
]
