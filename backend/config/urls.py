
from django.contrib import admin
from django.urls import path, include

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)


from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),

    path("api/v1/users/", include("apps.users.urls")),

    path("api/v1/courses/", include("apps.courses.urls")),

    path("api/v1/lessons/", include("apps.lessons.urls")),

    path("api/v1/enrollments/", include("apps.enrollments.urls")),

    path("api/v1/assessments/", include("apps.assessments.urls")),

    path("api/v1/core/", include("apps.core.urls")),

    path("api/v1/analytics/", include("apps.analytics.urls")),

    # AI Tutor API
    path("api/v1/ai-tutor/", include("apps.ai_tutor.urls")),

    # API Schema
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),

    # Swagger
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),

    # ReDoc
    path(
        "api/redoc/",
        SpectacularRedocView.as_view(url_name="schema"),
        name="redoc",
    ),

    path(
    "api/v1/knowledge/",
    include("apps.knowledge_base.urls"),
),

path(
    "api/v1/ml-predictions/",
    include("apps.ml_predictions.urls"),
),
]


if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )