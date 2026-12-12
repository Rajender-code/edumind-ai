
from django.urls import path

from .views import (
    LessonListAPIView,
    LessonDetailAPIView,
    LessonCreateAPIView,
    LessonUpdateAPIView,
    LessonDeleteAPIView,
    StudentLessonProgressAPIView,
)


urlpatterns = [

    # List all published lessons
    path(
        "",
        LessonListAPIView.as_view(),
        name="lesson-list"
    ),

    # Create a lesson
    path(
        "create/",
        LessonCreateAPIView.as_view(),
        name="lesson-create"
    ),

    # Student lesson progress
    path(
        "progress/",
        StudentLessonProgressAPIView.as_view(),
        name="student-lesson-progress"
    ),

    # Update a lesson
    path(
        "<slug:slug>/update/",
        LessonUpdateAPIView.as_view(),
        name="lesson-update"
    ),

    # Delete a lesson
    path(
        "<slug:slug>/delete/",
        LessonDeleteAPIView.as_view(),
        name="lesson-delete"
    ),

    # Retrieve lesson details
    path(
        "<slug:slug>/",
        LessonDetailAPIView.as_view(),
        name="lesson-detail"
    ),

]
