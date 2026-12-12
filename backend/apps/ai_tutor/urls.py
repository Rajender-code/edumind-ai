
from django.urls import path

from .views import (
    AITutorAPIView,
    ConversationListCreateAPIView,
    ConversationDetailAPIView,
    ConversationMessageAPIView,
    AIQuizGenerateAPIView,
    AIQuizScoreAPIView,
)


urlpatterns = [

    # Existing AI Tutor endpoint
    path(
        "ask/",
        AITutorAPIView.as_view(),
        name="ai-tutor-ask",
    ),

    # List and create conversations
    path(
        "conversations/",
        ConversationListCreateAPIView.as_view(),
        name="conversation-list-create",
    ),

    # Retrieve or delete a conversation
    path(
        "conversations/<int:pk>/",
        ConversationDetailAPIView.as_view(),
        name="conversation-detail",
    ),

    # Send a question and save messages
    path(
        "conversations/<int:pk>/messages/",
        ConversationMessageAPIView.as_view(),
        name="conversation-messages",
    ),

    path(
    "generate-quiz/",
    AIQuizGenerateAPIView.as_view(),
    name="ai-quiz-generate",
),
path(
    "score-quiz/",
    AIQuizScoreAPIView.as_view(),
    name="ai-quiz-score",
),

]
