
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny

from drf_spectacular.utils import extend_schema, OpenApiResponse

from .responses import success_response, error_response


class APIResponseTestAPIView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        responses={
            200: OpenApiResponse(
                description="Standardized successful API response."
            )
        },
        description="Demonstrates the standardized success response format.",
    )
    def get(self, request):
        return success_response(
            data={
                "project": "EduMind AI",
                "module": "Standardized API Responses",
                "status": "working",
            },
            message="API response format is working.",
        )


class APIErrorTestAPIView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        responses={
            400: OpenApiResponse(
                description="Standardized API error response."
            )
        },
        description="Demonstrates the standardized error response format.",
    )
    def get(self, request):
        return error_response(
            message="This is a sample API error.",
            errors={
                "example": "This endpoint demonstrates error responses."
            },
            status_code=400,
        )
