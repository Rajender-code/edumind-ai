from django.test import TestCase

# Create your tests here.
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status

from apps.courses.models import Course


User = get_user_model()


class CourseAPITests(APITestCase):

    def setUp(self):
        self.instructor = User.objects.create_user(
            username="test_instructor",
            password="TestPass123!"
        )

        self.course = Course.objects.create(
            title="Test Python Course",
            slug="test-python-course",
            description="Testing course API",
            instructor=self.instructor,
            category="Programming",
            difficulty="beginner",
            price=100,
            is_published=True
        )

    def test_public_course_list(self):
        response = self.client.get("/api/v1/courses/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_course_detail(self):
        response = self.client.get(
            f"/api/v1/courses/{self.course.slug}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )