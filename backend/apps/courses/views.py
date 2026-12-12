
from rest_framework import generics, filters
from rest_framework.generics import UpdateAPIView, DestroyAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated

from django_filters.rest_framework import DjangoFilterBackend

from .models import Course
from .serializers import CourseSerializer
from .permissions import IsCourseInstructorOrAdmin

from apps.users.permissions import IsInstructorOrAdmin


# ============================================================
# COURSE LIST
# ============================================================

class CourseListAPIView(generics.ListAPIView):
    serializer_class = CourseSerializer
    permission_classes = [AllowAny]

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = [
        "category",
        "difficulty",
        "is_published",
    ]

    search_fields = [
        "title",
        "description",
        "category",
        "instructor__username",
    ]

    ordering_fields = [
        "title",
        "price",
        "created_at",
    ]

    ordering = ["-created_at"]

    def get_queryset(self):
        return Course.objects.filter(
            is_published=True
        ).select_related("instructor")


# ============================================================
# COURSE DETAIL
# ============================================================

class CourseDetailAPIView(generics.RetrieveAPIView):
    serializer_class = CourseSerializer
    permission_classes = [AllowAny]
    lookup_field = "slug"

    def get_queryset(self):
        return Course.objects.filter(
            is_published=True
        ).select_related("instructor")


# ============================================================
# COURSE CREATE
# ============================================================

class CourseCreateAPIView(generics.CreateAPIView):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer

    permission_classes = [
        IsAuthenticated,
        IsInstructorOrAdmin,
    ]

    def perform_create(self, serializer):
        serializer.save(
            instructor=self.request.user
        )


# ============================================================
# COURSE UPDATE
# ============================================================

class CourseUpdateAPIView(UpdateAPIView):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    lookup_field = "slug"

    permission_classes = [
        IsAuthenticated,
        IsCourseInstructorOrAdmin,
    ]


# ============================================================
# COURSE DELETE
# ============================================================

class CourseDeleteAPIView(DestroyAPIView):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    lookup_field = "slug"

    permission_classes = [
        IsAuthenticated,
        IsCourseInstructorOrAdmin,
    ]


# ============================================================
# INSTRUCTOR COURSE DASHBOARD
# ============================================================

class InstructorCourseDashboardAPIView(generics.ListAPIView):
    serializer_class = CourseSerializer

    permission_classes = [
        IsAuthenticated,
        IsInstructorOrAdmin,
    ]

    def get_queryset(self):

        # Prevent AnonymousUser errors during Swagger schema generation.
        if getattr(self, "swagger_fake_view", False):
            return Course.objects.none()

        user = self.request.user

        if user.is_superuser:
            return Course.objects.all().select_related("instructor")

        if user.profile.role == "admin":
            return Course.objects.all().select_related("instructor")

        return Course.objects.filter(
            instructor=user
        ).select_related("instructor")
