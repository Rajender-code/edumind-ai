
from django.urls import path

from .views import (
    AssessmentListAPIView,
    AssessmentCreateAPIView,
    AssessmentDetailAPIView,
    AssessmentUpdateAPIView,
    AssessmentDeleteAPIView,
    QuestionListAPIView,
    QuestionDetailAPIView,
    QuestionCreateAPIView,
    AssessmentAttemptStartAPIView,
    MyAssessmentAttemptsAPIView,
    AssessmentAttemptDetailAPIView,
    AnswerSubmitAPIView,
    AssessmentAttemptSubmitAPIView,
    AssessmentAutoGradeAPIView,
    AssessmentManualGradeAPIView,
)


urlpatterns = [

    # Assessment endpoints
    path(
        "",
        AssessmentListAPIView.as_view(),
        name="assessment-list",
    ),

    path(
        "create/",
        AssessmentCreateAPIView.as_view(),
        name="assessment-create",
    ),

    path(
        "<int:pk>/",
        AssessmentDetailAPIView.as_view(),
        name="assessment-detail",
    ),

    path(
        "<int:pk>/update/",
        AssessmentUpdateAPIView.as_view(),
        name="assessment-update",
    ),

    path(
        "<int:pk>/delete/",
        AssessmentDeleteAPIView.as_view(),
        name="assessment-delete",
    ),

    # Question endpoints
    path(
        "questions/",
        QuestionListAPIView.as_view(),
        name="question-list",
    ),

    path(
        "questions/create/",
        QuestionCreateAPIView.as_view(),
        name="question-create",
    ),

    path(
        "questions/<int:pk>/",
        QuestionDetailAPIView.as_view(),
        name="question-detail",
    ),

    # Student assessment attempts
    path(
        "attempts/",
        MyAssessmentAttemptsAPIView.as_view(),
        name="my-assessment-attempts",
    ),

    path(
        "attempts/<int:pk>/",
        AssessmentAttemptDetailAPIView.as_view(),
        name="assessment-attempt-detail",
    ),

    path(
        "<int:assessment_id>/attempts/start/",
        AssessmentAttemptStartAPIView.as_view(),
        name="assessment-attempt-start",
    ),

    # Answer submission
    path(
        "attempts/<int:attempt_id>/answers/",
        AnswerSubmitAPIView.as_view(),
        name="answer-submit",
    ),

    # Assessment submission
    path(
        "attempts/<int:attempt_id>/submit/",
        AssessmentAttemptSubmitAPIView.as_view(),
        name="assessment-attempt-submit",
    ),

    # Automatic grading
    path(
        "attempts/<int:attempt_id>/grade/",
        AssessmentAutoGradeAPIView.as_view(),
        name="assessment-auto-grade",
    ),
        # Instructor manual grading
    path(
        "attempts/<int:attempt_id>/manual-grade/",
        AssessmentManualGradeAPIView.as_view(),
        name="assessment-manual-grade",
    ),

]
