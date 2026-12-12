
from django.urls import path

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from .views import (
    UserRegistrationAPIView,
    MyProfileAPIView,
    InstructorAccessTestAPIView,
    StudentLearningGoalListCreateAPIView,
    StudentLearningGoalDetailAPIView,
    StudentSkillListCreateAPIView,
    StudentSkillDetailAPIView,
    StudentLearningRecommendationAPIView,
    StudentAdaptiveLearningPathAPIView,
)


urlpatterns = [
    path(
        "register/",
        UserRegistrationAPIView.as_view(),
        name="user-register"
    ),

    path(
        "token/",
        TokenObtainPairView.as_view(),
        name="token-obtain-pair"
    ),

    path(
        "token/refresh/",
        TokenRefreshView.as_view(),
        name="token-refresh"
    ),

    path(
        "me/",
        MyProfileAPIView.as_view(),
        name="my-profile"
    ),

    path(
        "instructor-access-test/",
        InstructorAccessTestAPIView.as_view(),
        name="instructor-access-test"
    ),

    path(
        "learning-goals/",
        StudentLearningGoalListCreateAPIView.as_view(),
        name="learning-goal-list-create"
    ),

    path(
        "learning-goals/<int:pk>/",
        StudentLearningGoalDetailAPIView.as_view(),
        name="learning-goal-detail"
    ),

    path(
        "skills/",
        StudentSkillListCreateAPIView.as_view(),
        name="student-skill-list"
    ),

    path(
        "skills/<int:pk>/",
        StudentSkillDetailAPIView.as_view(),
        name="student-skill-detail"
    ),

    path(
        "recommendations/",
        StudentLearningRecommendationAPIView.as_view(),
        name="student-learning-recommendations"
    ),

    path(
        "adaptive-learning-path/",
        StudentAdaptiveLearningPathAPIView.as_view(),
        name="student-adaptive-learning-path"
    ),
]
