
from rest_framework import serializers

from .models import Lesson, LessonProgress


class LessonSerializer(serializers.ModelSerializer):

    course_title = serializers.CharField(
        source="course.title",
        read_only=True
    )

    class Meta:
        model = Lesson

        fields = [
            "id",
            "course",
            "course_title",
            "title",
            "slug",
            "content",
            "video_url",
            "position",
            "duration_minutes",
            "is_preview",
            "is_published",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "course_title",
            "created_at",
            "updated_at",
        ]


from rest_framework import serializers
from .models import LessonProgress


class LessonProgressSerializer(serializers.ModelSerializer):

    lesson_title = serializers.CharField(
        source="lesson.title",
        read_only=True
    )

    course_title = serializers.CharField(
        source="lesson.course.title",
        read_only=True
    )

    class Meta:
        model = LessonProgress

        fields = [
            "id",
            "lesson",
            "lesson_title",
            "course_title",
            "is_completed",
            "completed_at",
            "last_accessed_at",
        ]

        read_only_fields = [
            "id",
            "lesson_title",
            "course_title",
            "completed_at",
            "last_accessed_at",
        ]