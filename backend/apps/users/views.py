
from rest_framework import generics
from rest_framework.permissions import (
    AllowAny,
    IsAuthenticated,
)
from rest_framework.views import APIView
from rest_framework.response import Response

from drf_spectacular.utils import extend_schema, OpenApiTypes

from .models import (
    StudentLearningGoal,
    StudentSkill,
)

from .serializers import (
    UserRegistrationSerializer,
    UserProfileSerializer,
    StudentLearningGoalSerializer,
    StudentSkillSerializer,
)

from .permissions import IsInstructorOrAdmin

from .recommendation_service import (
    generate_learning_recommendations,
    generate_adaptive_learning_path,
)


# =====================================================
# 1. USER REGISTRATION API
# =====================================================

class UserRegistrationAPIView(generics.CreateAPIView):

    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]
    authentication_classes = []


# =====================================================
# 2. CURRENT USER PROFILE API
# =====================================================

class MyProfileAPIView(generics.RetrieveAPIView):

    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user.profile


# =====================================================
# 3. INSTRUCTOR ACCESS TEST API
# =====================================================

class InstructorAccessTestAPIView(APIView):

    permission_classes = [IsInstructorOrAdmin]

    @extend_schema(
        responses={
            200: OpenApiTypes.OBJECT
        },
        description=(
            "Checks whether the authenticated user has "
            "instructor or administrator access."
        ),
    )
    def get(self, request):
        return Response({
            "message": "Instructor access granted.",
            "username": request.user.username,
            "role": request.user.profile.role,
        })


# =====================================================
# 4. STUDENT LEARNING GOALS LIST AND CREATE API
# =====================================================

class StudentLearningGoalListCreateAPIView(
    generics.ListCreateAPIView
):

    serializer_class = StudentLearningGoalSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        # Prevent AnonymousUser errors during Swagger generation.
        if getattr(self, "swagger_fake_view", False):
            return StudentLearningGoal.objects.none()

        return StudentLearningGoal.objects.filter(
            user=self.request.user
        )

    def perform_create(self, serializer):
        serializer.save(
            user=self.request.user
        )


# =====================================================
# 5. STUDENT LEARNING GOAL DETAIL API
# =====================================================

class StudentLearningGoalDetailAPIView(
    generics.RetrieveUpdateDestroyAPIView
):

    serializer_class = StudentLearningGoalSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        if getattr(self, "swagger_fake_view", False):
            return StudentLearningGoal.objects.none()

        return StudentLearningGoal.objects.filter(
            user=self.request.user
        )


# =====================================================
# 6. STUDENT SKILLS LIST AND CREATE API
# =====================================================

class StudentSkillListCreateAPIView(
    generics.ListCreateAPIView
):

    serializer_class = StudentSkillSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        # Prevent AnonymousUser errors during Swagger generation.
        if getattr(self, "swagger_fake_view", False):
            return StudentSkill.objects.none()

        return StudentSkill.objects.filter(
            user=self.request.user
        )

    def perform_create(self, serializer):
        serializer.save(
            user=self.request.user
        )


# =====================================================
# 7. STUDENT SKILL DETAIL API
# =====================================================

class StudentSkillDetailAPIView(generics.RetrieveAPIView):

    serializer_class = StudentSkillSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        if getattr(self, "swagger_fake_view", False):
            return StudentSkill.objects.none()

        return StudentSkill.objects.filter(
            user=self.request.user
        )


# =====================================================
# 8. PERSONALIZED LEARNING RECOMMENDATIONS API
# =====================================================

class StudentLearningRecommendationAPIView(APIView):

    permission_classes = [IsAuthenticated]

    @extend_schema(
        responses={
            200: OpenApiTypes.OBJECT
        },
        description=(
            "Returns personalized learning recommendations "
            "for the authenticated student."
        ),
    )
    def get(self, request):

        recommendations = generate_learning_recommendations(
            request.user
        )

        return Response(
            recommendations,
            status=200
        )


# =====================================================
# 9. ADAPTIVE LEARNING PATH API
# =====================================================

class StudentAdaptiveLearningPathAPIView(APIView):

    permission_classes = [IsAuthenticated]

    @extend_schema(
        responses={
            200: OpenApiTypes.OBJECT
        },
        description=(
            "Returns an ordered adaptive learning path "
            "for the authenticated student."
        ),
    )
    def get(self, request):

        learning_path = generate_adaptive_learning_path(
            request.user
        )

        return Response(
            learning_path,
            status=200
        )
