
from unittest.mock import Mock, patch

import requests

from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase, APIClient

from .models import StudentPredictionHistory


User = get_user_model()


class MLPredictionAPITests(APITestCase):

    def setUp(self):
        self.student = User.objects.create_user(
            username="ml_test_student",
            password="TestPassword123!"
        )

        self.other_student = User.objects.create_user(
            username="ml_other_student",
            password="TestPassword123!"
        )

        self.client.force_authenticate(user=self.student)

        self.predict_url = "/api/v1/ml-predictions/predict/"
        self.history_url = "/api/v1/ml-predictions/history/"

        self.valid_data = {
            "quiz_score": 50,
            "lesson_completion": 60,
            "skill_proficiency": 55,
            "study_hours": 2.5,
            "attempts": 3,
        }

        self.ml_result = {
            "prediction": 1,
            "result": "Needs Practice",
            "needs_practice_probability": 0.7142,
        }

    def create_ml_response(self, data=None):
        response = Mock()
        response.raise_for_status.return_value = None
        response.json.return_value = data or self.ml_result
        return response

    def create_history(self, student, **overrides):
        data = {
            "student": student,
            "quiz_score": 50,
            "lesson_completion": 60,
            "skill_proficiency": 55,
            "study_hours": 2.5,
            "attempts": 3,
            "prediction": 1,
            "result": "Needs Practice",
            "needs_practice_probability": 0.7142,
        }

        data.update(overrides)

        return StudentPredictionHistory.objects.create(**data)

    @patch("apps.ml_predictions.views.requests.post")
    def test_successful_prediction(self, mock_post):
        mock_post.return_value = self.create_ml_response()

        response = self.client.post(
            self.predict_url,
            self.valid_data,
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["result"], "Needs Practice")
        self.assertEqual(
            response.data["needs_practice_probability"],
            0.7142
        )

    @patch("apps.ml_predictions.views.requests.post")
    def test_prediction_is_saved_in_database(self, mock_post):
        mock_post.return_value = self.create_ml_response()

        response = self.client.post(
            self.predict_url,
            self.valid_data,
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        history = StudentPredictionHistory.objects.get(
            student=self.student
        )

        self.assertEqual(history.quiz_score, 50)
        self.assertEqual(history.result, "Needs Practice")
        self.assertEqual(
            history.needs_practice_probability,
            0.7142
        )

    def test_invalid_quiz_score_is_rejected(self):
        invalid_data = self.valid_data.copy()
        invalid_data["quiz_score"] = 101

        response = self.client.post(
            self.predict_url,
            invalid_data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertEqual(
            StudentPredictionHistory.objects.count(),
            0
        )

    def test_invalid_study_hours_are_rejected(self):
        invalid_data = self.valid_data.copy()
        invalid_data["study_hours"] = 25

        response = self.client.post(
            self.predict_url,
            invalid_data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_missing_input_is_rejected(self):
        invalid_data = self.valid_data.copy()
        del invalid_data["attempts"]

        response = self.client.post(
            self.predict_url,
            invalid_data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_prediction_history_returns_only_logged_in_student_records(self):
        own_record = self.create_history(self.student)

        self.create_history(self.other_student)

        response = self.client.get(self.history_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

        returned_ids = [
            item["id"] for item in response.data["results"]
        ]

        self.assertEqual(returned_ids, [own_record.id])

    def test_prediction_history_is_empty_for_new_student(self):
        response = self.client.get(self.history_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 0)
        self.assertEqual(response.data["results"], [])

    def test_prediction_requires_authentication(self):
        unauthenticated_client = APIClient()

        response = unauthenticated_client.post(
            self.predict_url,
            self.valid_data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_history_requires_authentication(self):
        unauthenticated_client = APIClient()

        response = unauthenticated_client.get(self.history_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    @patch("apps.ml_predictions.views.requests.post")
    def test_ml_service_timeout(self, mock_post):
        mock_post.side_effect = requests.exceptions.Timeout

        response = self.client.post(
            self.predict_url,
            self.valid_data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_504_GATEWAY_TIMEOUT
        )

        self.assertEqual(
            StudentPredictionHistory.objects.count(),
            0
        )

    @patch("apps.ml_predictions.views.requests.post")
    def test_ml_service_connection_error(self, mock_post):
        mock_post.side_effect = requests.exceptions.ConnectionError

        response = self.client.post(
            self.predict_url,
            self.valid_data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_503_SERVICE_UNAVAILABLE
        )

    @patch("apps.ml_predictions.views.requests.post")
    def test_ml_service_http_error(self, mock_post):
        mock_response = Mock()
        mock_response.raise_for_status.side_effect = (
            requests.exceptions.HTTPError
        )

        mock_post.return_value = mock_response

        response = self.client.post(
            self.predict_url,
            self.valid_data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_502_BAD_GATEWAY
        )

    @patch("apps.ml_predictions.views.requests.post")
    def test_invalid_ml_response_is_rejected(self, mock_post):
        mock_post.return_value = self.create_ml_response({
            "prediction": 1,
            "result": "Needs Practice"
        })

        response = self.client.post(
            self.predict_url,
            self.valid_data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_502_BAD_GATEWAY
        )

        self.assertEqual(
            StudentPredictionHistory.objects.count(),
            0
        )

    @patch("apps.ml_predictions.views.requests.post")
    def test_probability_outside_valid_range_is_rejected(self, mock_post):
        invalid_result = {
            "prediction": 1,
            "result": "Needs Practice",
            "needs_practice_probability": 1.5,
        }

        mock_post.return_value = self.create_ml_response(
            invalid_result
        )

        response = self.client.post(
            self.predict_url,
            self.valid_data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_502_BAD_GATEWAY
        )

        self.assertEqual(
            StudentPredictionHistory.objects.count(),
            0
        )
