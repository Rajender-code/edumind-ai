from django.urls import path

from .views import (
    CourseListAPIView,
    CourseDetailAPIView,
    CourseCreateAPIView,
    CourseUpdateAPIView,
    CourseDeleteAPIView,
    InstructorCourseDashboardAPIView,
)

urlpatterns = [
    path("", CourseListAPIView.as_view(), name="course-list"),

    # Keep this before the dynamic slug routes
    path(
        "instructor-dashboard/",
        InstructorCourseDashboardAPIView.as_view(),
        name="instructor-course-dashboard",
    ),

    path("create/", CourseCreateAPIView.as_view(), name="course-create"),

    path(
        "<slug:slug>/update/",
        CourseUpdateAPIView.as_view(),
        name="course-update",
    ),

    path(
        "<slug:slug>/delete/",
        CourseDeleteAPIView.as_view(),
        name="course-delete",
    ),

    path("<slug:slug>/", CourseDetailAPIView.as_view(), name="course-detail"),
]