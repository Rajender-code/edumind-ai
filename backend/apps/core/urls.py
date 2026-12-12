
from django.urls import path

from .views import (
    APIResponseTestAPIView,
    APIErrorTestAPIView,
)

urlpatterns = [
    path(
        "response-test/",
        APIResponseTestAPIView.as_view(),
        name="api-response-test",
    ),
    path(
        "error-test/",
        APIErrorTestAPIView.as_view(),
        name="api-error-test",
    ),
]
