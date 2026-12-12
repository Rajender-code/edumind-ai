from rest_framework import serializers

from apps.courses.models import Course
from .models import Enrollment


class EnrollmentSerializer(serializers.ModelSerializer):
    student_username = serializers.CharField(
        source="student.username",
        read_only=True
    )

    course_title = serializers.CharField(
        source="course.title",
        read_only=True
    )

    course = serializers.PrimaryKeyRelatedField(
        queryset=Course.objects.all()
    )

    class Meta:
        model = Enrollment
        fields = [
            "id",
            "student_username",
            "course",
            "course_title",
            "status",
            "enrolled_at",
            "completed_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "student_username",
            "course_title",
            "status",
            "enrolled_at",
            "completed_at",
            "updated_at",
        ]

    def validate_course(self, course):
        request = self.context.get("request")

        if not course.is_published:
            raise serializers.ValidationError(
                "You can only enroll in published courses."
            )

        if request and Enrollment.objects.filter(
            student=request.user,
            course=course
        ).exists():
            raise serializers.ValidationError(
                "You are already enrolled in this course."
            )

        return course