from django.urls import path

from .views import (
    AdminDashboardAPIView,
    InstructorDashboardAPIView,
    StudentDashboardAPIView,
    StudentLearningInsightsAPIView,

)

urlpatterns = [
    path(
        "admin/",
        AdminDashboardAPIView.as_view(),
        name="admin-dashboard",
    ),

    path(
        "instructor/",
        InstructorDashboardAPIView.as_view(),
        name="instructor-dashboard",
    ),

    path(
        "student/",
        StudentDashboardAPIView.as_view(),
        name="student-dashboard",
    ),

    path(
        "student/insights/",
        StudentLearningInsightsAPIView.as_view(),
        name="student-learning-insights",
    ),
]