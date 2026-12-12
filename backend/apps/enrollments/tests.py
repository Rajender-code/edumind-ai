from django.test import TestCase

# Create your tests here.
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status

from apps.users.models import UserProfile
from apps.courses.models import Course
from apps.enrollments.models import Enrollment


User = get_user_model()


class EnrollmentAPITests(APITestCase):

    def setUp(self):
        self.student = User.objects.create_user(
            username="test_student",
            password="TestPass123!"
        )

        UserProfile.objects.create(
            user=self.student,
            role="student"
        )

        self.instructor = User.objects.create_user(
            username="test_course_instructor",
            password="TestPass123!"
        )

        self.course = Course.objects.create(
            title="Enrollment Test Course",
            slug="enrollment-test-course",
            description="Testing enrollment API",
            instructor=self.instructor,
            category="Programming",
            difficulty="beginner",
            price=0,
            is_published=True
        )

    def test_student_can_enroll(self):
        self.client.force_authenticate(user=self.student)

        response = self.client.post(
            "/api/v1/enrollments/",
            {"course": self.course.id},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertTrue(
            Enrollment.objects.filter(
                student=self.student,
                course=self.course
            ).exists()
        )

    def test_student_cannot_enroll_twice(self):
        Enrollment.objects.create(
            student=self.student,
            course=self.course
        )

        self.client.force_authenticate(user=self.student)

        response = self.client.post(
            "/api/v1/enrollments/",
            {"course": self.course.id},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )