
from drf_spectacular.utils import extend_schema
from django.utils import timezone

from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.enrollments.models import Enrollment
from apps.users.permissions import IsInstructorOrAdmin, IsStudent

from .models import Lesson, LessonProgress
from .serializers import LessonSerializer, LessonProgressSerializer
from .permissions import IsLessonInstructorOrAdmin


class LessonListAPIView(generics.ListAPIView):

    serializer_class = LessonSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):

        queryset = Lesson.objects.filter(
            is_published=True,
            course__is_published=True
        ).select_related("course")

        course_slug = self.request.query_params.get("course")

        if course_slug:
            queryset = queryset.filter(
                course__slug=course_slug
            )

        return queryset


class LessonDetailAPIView(generics.RetrieveAPIView):

    serializer_class = LessonSerializer
    permission_classes = [AllowAny]
    lookup_field = "slug"

    def get_queryset(self):

        return Lesson.objects.filter(
            is_published=True,
            course__is_published=True
        ).select_related("course")


class LessonCreateAPIView(generics.CreateAPIView):

    serializer_class = LessonSerializer
    permission_classes = [
        IsAuthenticated,
        IsInstructorOrAdmin,
    ]

    def get_queryset(self):
        return Lesson.objects.all()

    def perform_create(self, serializer):

        course = serializer.validated_data["course"]

        if (
            not self.request.user.is_superuser
            and self.request.user.profile.role != "admin"
            and course.instructor_id != self.request.user.id
        ):
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied(
                "You can only add lessons to your own courses."
            )

        serializer.save()


class LessonUpdateAPIView(generics.UpdateAPIView):

    queryset = Lesson.objects.select_related(
        "course",
        "course__instructor"
    )

    serializer_class = LessonSerializer
    lookup_field = "slug"

    permission_classes = [
        IsAuthenticated,
        IsLessonInstructorOrAdmin,
    ]


class LessonDeleteAPIView(generics.DestroyAPIView):

    queryset = Lesson.objects.select_related(
        "course",
        "course__instructor"
    )

    serializer_class = LessonSerializer
    lookup_field = "slug"

    permission_classes = [
        IsAuthenticated,
        IsLessonInstructorOrAdmin,
    ]


class StudentLessonProgressAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsStudent,
    ]

    @extend_schema(
        responses=LessonProgressSerializer(many=True)
    )
    def get(self, request):

        progress = LessonProgress.objects.filter(
            student=request.user
        ).select_related(
            "lesson",
            "lesson__course"
        )

        serializer = LessonProgressSerializer(
            progress,
            many=True
        )

        return Response(serializer.data)

    @extend_schema(
        request=LessonProgressSerializer,
        responses={
            201: LessonProgressSerializer,
            200: LessonProgressSerializer,
            403: None,
        }
    )
    def post(self, request):

        serializer = LessonProgressSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        lesson = serializer.validated_data["lesson"]

        is_completed = serializer.validated_data.get(
            "is_completed",
            False
        )

        enrollment_exists = Enrollment.objects.filter(
            student=request.user,
            course=lesson.course,
            status__in=["active", "completed"]
        ).exists()

        if not enrollment_exists:
            return Response(
                {
                    "detail": (
                        "You must be enrolled in this course "
                        "to update lesson progress."
                    )
                },
                status=status.HTTP_403_FORBIDDEN
            )

        progress, created = LessonProgress.objects.get_or_create(
            student=request.user,
            lesson=lesson,
            defaults={
                "is_completed": is_completed,
                "completed_at": (
                    timezone.now() if is_completed else None
                ),
            }
        )

        if not created:

            progress.is_completed = is_completed

            if is_completed:
                if progress.completed_at is None:
                    progress.completed_at = timezone.now()
            else:
                progress.completed_at = None

            progress.save(
                update_fields=[
                    "is_completed",
                    "completed_at",
                    "last_accessed_at",
                ]
            )

        response_serializer = LessonProgressSerializer(progress)

        return Response(
            response_serializer.data,
            status=(
                status.HTTP_201_CREATED
                if created
                else status.HTTP_200_OK
            )
        )
