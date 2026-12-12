
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from apps.users.permissions import IsStudent
from .models import Enrollment
from .serializers import EnrollmentSerializer


class EnrollmentListCreateAPIView(generics.ListCreateAPIView):

    serializer_class = EnrollmentSerializer

    permission_classes = [
        IsAuthenticated,
        IsStudent,
    ]

    def get_queryset(self):

        # Prevent AnonymousUser errors during Swagger generation.
        if getattr(self, "swagger_fake_view", False):
            return Enrollment.objects.none()

        return Enrollment.objects.filter(
            student=self.request.user
        ).select_related(
            "student",
            "course"
        )

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)
