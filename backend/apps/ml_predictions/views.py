
import requests

from django.conf import settings

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from drf_spectacular.utils import extend_schema

from .serializers import (
    StudentPredictionSerializer,
    StudentPredictionHistorySerializer,
)
from rest_framework.generics import ListAPIView
from .models import StudentPredictionHistory


class StudentPredictionAPIView(APIView):

    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=StudentPredictionSerializer,
        responses={
            200: {
                "type": "object",
                "properties": {
                    "prediction": {"type": "integer"},
                    "result": {"type": "string"},
                    "needs_practice_probability": {"type": "number"},
                },
            }
        },
        description=(
            "Generate an ML prediction and save it "
            "to the authenticated student's history."
        ),
    )
    def post(self, request):

        serializer = StudentPredictionSerializer(
            data=request.data
        )

        if not serializer.is_valid():
            return Response(
                {
                    "error": "Invalid student data.",
                    "details": serializer.errors,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            ml_response = requests.post(
                f"{settings.ML_API_URL.rstrip('/')}/predict",
                json=serializer.validated_data,
                timeout=10,
            )

            ml_response.raise_for_status()

            prediction_data = ml_response.json()

            if not isinstance(prediction_data, dict):
                raise ValueError("Invalid ML response format.")

            prediction = int(prediction_data["prediction"])
            result = str(prediction_data["result"])
            probability = float(
                prediction_data["needs_practice_probability"]
            )

            if not 0 <= probability <= 1:
                raise ValueError("Invalid prediction probability.")

            # Save prediction in PostgreSQL.
            StudentPredictionHistory.objects.create(
                student=request.user,
                quiz_score=serializer.validated_data["quiz_score"],
                lesson_completion=serializer.validated_data[
                    "lesson_completion"
                ],
                skill_proficiency=serializer.validated_data[
                    "skill_proficiency"
                ],
                study_hours=serializer.validated_data["study_hours"],
                attempts=serializer.validated_data["attempts"],
                prediction=prediction,
                result=result,
                needs_practice_probability=probability,
            )

            return Response(
                prediction_data,
                status=status.HTTP_200_OK,
            )

        except requests.exceptions.Timeout:
            return Response(
                {"error": "ML prediction service timed out."},
                status=status.HTTP_504_GATEWAY_TIMEOUT,
            )

        except requests.exceptions.ConnectionError:
            return Response(
                {"error": "ML prediction service is unavailable."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        except requests.exceptions.HTTPError:
            return Response(
                {"error": "ML prediction service returned an error."},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        except (KeyError, TypeError, ValueError):
            return Response(
                {"error": "ML prediction service returned invalid data."},
                status=status.HTTP_502_BAD_GATEWAY,
            )


class StudentPredictionHistoryAPIView(ListAPIView):

    serializer_class = StudentPredictionHistorySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

    # Prevent AnonymousUser errors during Swagger generation.
      if getattr(self, "swagger_fake_view", False):
        return StudentPredictionHistory.objects.none()

      return StudentPredictionHistory.objects.filter(
        student=self.request.user
    ).order_by("-created_at")