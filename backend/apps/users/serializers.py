
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.db import transaction

from rest_framework import serializers

from apps.courses.models import Course
from apps.lessons.models import Lesson, LessonProgress

from .models import (
    UserProfile,
    StudentLearningGoal,
    StudentSkill,
)


class UserRegistrationSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password]
    )

    password2 = serializers.CharField(
        write_only=True,
        required=True
    )

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "password",
            "password2",
        ]

    def validate_email(self, value):
        value = value.lower().strip()

        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                "An account with this email already exists."
            )

        return value

    def validate(self, attrs):
        if attrs["password"] != attrs["password2"]:
            raise serializers.ValidationError({
                "password2": "Passwords do not match."
            })

        return attrs

    @transaction.atomic
    def create(self, validated_data):
        validated_data.pop("password2")

        password = validated_data.pop("password")

        user = User.objects.create_user(
            password=password,
            **validated_data
        )

        UserProfile.objects.create(
            user=user,
            role="student"
        )

        return user


class UserProfileSerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        source="user.username",
        read_only=True
    )

    email = serializers.EmailField(
        source="user.email",
        read_only=True
    )

    class Meta:
        model = UserProfile
        fields = [
            "id",
            "username",
            "email",
            "role",
            "phone",
            "bio",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "username",
            "email",
            "role",
            "created_at",
            "updated_at",
        ]


class StudentLearningGoalSerializer(serializers.ModelSerializer):

    progress_percentage = serializers.SerializerMethodField()

    completed_lessons = serializers.SerializerMethodField()

    total_lessons = serializers.SerializerMethodField()

    def get_progress_data(self, obj):

        # Cache the calculation for this serializer instance.
        if hasattr(obj, "_learning_goal_progress_cache"):
            return obj._learning_goal_progress_cache

        result = {
            "progress_percentage": 0,
            "completed_lessons": 0,
            "total_lessons": 0,
        }

        # Match the goal's target skill to an exact course title.
        course = Course.objects.filter(
            title__iexact=obj.target_skill.strip(),
            is_published=True
        ).first() if obj.target_skill.strip() else None

        if course is None:
            obj._learning_goal_progress_cache = result
            return result

        total_lessons = Lesson.objects.filter(
            course=course,
            is_published=True
        ).count()

        completed_lessons = LessonProgress.objects.filter(
            student=obj.user,
            lesson__course=course,
            lesson__is_published=True,
            is_completed=True
        ).count()

        progress_percentage = (
            round(
                (completed_lessons / total_lessons) * 100,
                1
            )
            if total_lessons > 0
            else 0
        )

        result = {
            "progress_percentage": progress_percentage,
            "completed_lessons": completed_lessons,
            "total_lessons": total_lessons,
        }

        obj._learning_goal_progress_cache = result

        return result

    def get_progress_percentage(self, obj):
        return self.get_progress_data(obj)["progress_percentage"]

    def get_completed_lessons(self, obj):
        return self.get_progress_data(obj)["completed_lessons"]

    def get_total_lessons(self, obj):
        return self.get_progress_data(obj)["total_lessons"]

    class Meta:
        model = StudentLearningGoal

        fields = [
            "id",
            "title",
            "description",
            "target_skill",
            "target_date",
            "weekly_study_hours",
            "priority",
            "status",
            "progress_percentage",
            "completed_lessons",
            "total_lessons",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "progress_percentage",
            "completed_lessons",
            "total_lessons",
            "created_at",
            "updated_at",
        ]


class StudentSkillSerializer(serializers.ModelSerializer):

    class Meta:
        model = StudentSkill

        fields = [
            "id",
            "skill_name",
            "proficiency_score",
            "questions_attempted",
            "correct_answers",
            "status",
            "last_assessed_at",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "proficiency_score",
            "questions_attempted",
            "correct_answers",
            "status",
            "last_assessed_at",
            "created_at",
            "updated_at",
        ]
