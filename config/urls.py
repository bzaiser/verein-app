from django.conf import settings
from django.contrib import admin
from django.urls import include, path

from apps.core.views import dashboard_view

urlpatterns = [
    path(getattr(settings, "ADMIN_URL", "admin/"), admin.site.urls),
    path("design-studio/", include("design_studio.urls")),
    path("ops/", include("ops_kit.urls")),
    path("app/", dashboard_view, name="home"),
]

try:
    from ops_kit.runtime import get_runtime_urlpatterns, optional_kit_path
    urlpatterns += optional_kit_path("domain_kit", "domain/", "domain_kit.urls")
    urlpatterns += optional_kit_path("auth_kit", "accounts/", "auth_kit.urls")
    urlpatterns += optional_kit_path("notify_kit", "notifications/", "notify_kit.urls")
    urlpatterns += optional_kit_path("cal_kit", "calendar/", "cal_kit.urls")
    urlpatterns += optional_kit_path("list_kit", "lists/", "list_kit.urls")
    urlpatterns += get_runtime_urlpatterns(settings.BASE_DIR, urlpatterns)
    urlpatterns += optional_kit_path("site_kit", "", "site_kit.urls")
except ImportError:
    urlpatterns += [
        path("domain/", include("domain_kit.urls")),
        path("accounts/", include("auth_kit.urls")),
        path("notifications/", include("notify_kit.urls")),
        path("calendar/", include("cal_kit.urls")),
        path("lists/", include("list_kit.urls")),
        path("", include("site_kit.urls")),
    ]
