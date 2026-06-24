from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from energysimulator.admin import energy_admin_site
from accounts import views as accounts_views

urlpatterns = [
    # Root redirect to accounts (login or dashboard)
    path("", RedirectView.as_view(url="/accounts/", permanent=False)),

    # Custom Admin
    path("admin/", energy_admin_site.urls),

    # Accounts / player-facing views
    path("accounts/", include("allauth.urls")),
    path("accounts/", accounts_views.index, name="accounts_index"),
    path("accounts/profile/<int:user_id>", accounts_views.profile_detail, name="profile_detail"),
    path("accounts/leaderboard/", accounts_views.leaderboard, name="leaderboard"),
    path("accounts/sessions/", accounts_views.session_history, name="session_history"),

    # Allauth (login/signup pages)

    # API
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui"
    ),
    path("api/auth/", include("rest_framework.urls")),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL, document_root=settings.MEDIA_ROOT
    )
