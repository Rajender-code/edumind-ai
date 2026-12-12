
from django.urls import path

from .views import (
    StudentPredictionAPIView,
    StudentPredictionHistoryAPIView,
)

urlpatterns = [
    path(
        "predict/",
        StudentPredictionAPIView.as_view(),
        name="student-ml-prediction",
    ),
    path(
        "history/",
        StudentPredictionHistoryAPIView.as_view(),
        name="student-ml-prediction-history",
    ),
]
