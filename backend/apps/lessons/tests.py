from django.test import TestCase

# Create your tests here.
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status

from apps.courses.models import Course
from apps.lessons.models import Lesson


User = get_user_model()


class LessonAPITests(APITestCase):

    def setUp(self):
        self.instructor = User.objects.create_user(
            username="lesson_instructor",
            password="TestPass123!"
        )

        self.course = Course.objects.create(
            title="Lesson Test Course",
            slug="lesson-test-course",
            description="Testing lesson API",
            instructor=self.instructor,
            category="Programming",
            difficulty="beginner",
            price=0,
            is_published=True
        )

        self.lesson = Lesson.objects.create(
            course=self.course,
            title="Introduction to Python",
            slug="test-introduction",
            content="Learn Python basics.",
            position=1,
            duration_minutes=20,
            is_preview=True,
            is_published=True
        )

    def test_public_lesson_list(self):
        response = self.client.get("/api/v1/lessons/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_lesson_detail(self):
        response = self.client.get(
            f"/api/v1/lessons/{self.lesson.slug}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )