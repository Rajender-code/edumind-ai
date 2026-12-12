
from django.urls import path

from .views import DocumentListCreateAPIView, DocumentExtractAPIView,SemanticSearchAPIView,RAGQuestionAPIView



from .views import (
    KnowledgeConversationListCreateAPIView,
    KnowledgeConversationDetailAPIView,
    KnowledgeConversationMessageAPIView,
)

urlpatterns = [
    path(
        "documents/",
        DocumentListCreateAPIView.as_view(),
        name="document-list-create",
    ),


    path(
    "documents/<int:pk>/extract/",
    DocumentExtractAPIView.as_view(),
    name="document-extract",
),

path(
    "search/",
    SemanticSearchAPIView.as_view(),
    name="semantic-search",
),

path(
    "ask/",
    RAGQuestionAPIView.as_view(),
    name="rag-question",
),

path(
    "conversations/",
    KnowledgeConversationListCreateAPIView.as_view(),
    name="knowledge-conversation-list",
),

path(
    "conversations/<int:pk>/",
    KnowledgeConversationDetailAPIView.as_view(),
    name="knowledge-conversation-detail",
),

path(
    "conversations/<int:pk>/messages/",
    KnowledgeConversationMessageAPIView.as_view(),
    name="knowledge-conversation-message",
),
]
