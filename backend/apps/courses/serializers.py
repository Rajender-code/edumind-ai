
from rest_framework import serializers

from .models import Course


class CourseSerializer(serializers.ModelSerializer):

    instructor = serializers.CharField(
        source="instructor.username",
        read_only=True
    )

    class Meta:
        model = Course

        fields = [
            "id",
            "title",
            "slug",
            "description",
            "instructor",
            "category",
            "difficulty",
            "price",
            "is_published",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "instructor",
            "created_at",
            "updated_at",
        ]
