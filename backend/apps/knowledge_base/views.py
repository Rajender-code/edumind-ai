
import logging

from django.shortcuts import get_object_or_404

from drf_spectacular.utils import extend_schema, OpenApiResponse

from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import (
    Document,
    KnowledgeConversation,
    KnowledgeMessage,
)

from .serializers import (
    DocumentSerializer,
    RAGQuestionSerializer,
    SemanticSearchRequestSerializer,
    KnowledgeConversationSerializer,
    KnowledgeConversationCreateSerializer,
    KnowledgeMessageSerializer,
)

from .services import (
    extract_document_text,
    save_document_chunks,
    generate_document_embeddings,
    semantic_search,
)

from .rag_service import generate_rag_answer


logger = logging.getLogger(__name__)


# =====================================================
# HELPER: VALIDATE DOCUMENT OWNERSHIP AND STATUS
# =====================================================

def get_selected_document(request, document_id):
    """
    Return a document only if it belongs to the
    authenticated user and has completed processing.

    Returns None when no document was selected.
    """

    if document_id is None:
        return None

    document = get_object_or_404(
        Document,
        pk=document_id,
        uploaded_by=request.user
    )

    if document.status != "processed":
        from rest_framework.exceptions import ValidationError

        raise ValidationError({
            "document_id": (
                "This document has not completed processing. "
                "Please select a processed document."
            )
        })

    return document


# =====================================================
# 1. DOCUMENT LIST AND UPLOAD API
# =====================================================

class DocumentListCreateAPIView(generics.ListCreateAPIView):

    serializer_class = DocumentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):

        if getattr(self, "swagger_fake_view", False):
            return Document.objects.none()

        return Document.objects.filter(
            uploaded_by=self.request.user
        ).order_by("-uploaded_at")

    def perform_create(self, serializer):
        serializer.save(
            uploaded_by=self.request.user
        )


# =====================================================
# 2. DOCUMENT EXTRACTION, CHUNKING AND EMBEDDING API
# =====================================================

class DocumentExtractAPIView(generics.GenericAPIView):

    serializer_class = DocumentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):

        document = get_object_or_404(
            Document,
            pk=pk,
            uploaded_by=request.user
        )

        try:
            document.status = "processing"

            document.save(
                update_fields=["status", "updated_at"]
            )

            extracted_text = extract_document_text(document)

            document.extracted_text = extracted_text
            document.status = "processed"

            document.save(
                update_fields=[
                    "extracted_text",
                    "status",
                    "updated_at"
                ]
            )

            total_chunks = save_document_chunks(document)

            embedding_result = generate_document_embeddings(
                document.id,
                batch_size=10
            )

            return Response(
                {
                    "message": (
                        "Document extraction and indexing completed."
                    ),
                    "document": DocumentSerializer(document).data,
                    "indexing": {
                        "total_chunks": total_chunks,
                        "embeddings_processed": (
                            embedding_result["processed"]
                        ),
                        "embeddings_failed": (
                            embedding_result["failed"]
                        ),
                        "embeddings_remaining": (
                            embedding_result["remaining"]
                        ),
                    }
                },
                status=status.HTTP_200_OK
            )

        except Exception:

            logger.exception(
                "Document extraction and indexing failed "
                "for document %s",
                pk
            )

            document.status = "failed"

            document.save(
                update_fields=["status", "updated_at"]
            )

            return Response(
                {
                    "error": (
                        "Document extraction or indexing failed. "
                        "Check the backend terminal for details."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )


# =====================================================
# 3. SEMANTIC SEARCH API
# =====================================================

class SemanticSearchAPIView(APIView):

    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        request=SemanticSearchRequestSerializer,
        responses={
            200: OpenApiResponse(
                description=(
                    "Semantic search results containing document "
                    "chunks and similarity scores."
                )
            ),
            503: OpenApiResponse(
                description="Semantic search service unavailable."
            ),
        },
        description=(
            "Search all uploaded documents or optionally "
            "search one selected document using Gemini "
            "embeddings and PostgreSQL pgvector."
        ),
    )
    def post(self, request):

        serializer = SemanticSearchRequestSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        query = serializer.validated_data["query"]
        limit = serializer.validated_data["limit"]
        document_id = serializer.validated_data.get("document_id")

        selected_document = get_selected_document(
            request,
            document_id
        )

        try:

            search_arguments = {
                "query": query,
                "user": request.user,
                "limit": limit,
            }

            if selected_document is not None:
                search_arguments["document_id"] = selected_document.id

            results = semantic_search(**search_arguments)

            response_data = []

            for result in results:

                response_data.append({
                    "chunk_id": result.id,
                    "document_id": result.document_id,
                    "document_title": result.document.title,
                    "original_filename": (
                        result.document.original_filename
                    ),
                    "chunk_index": result.chunk_index,
                    "page_number": result.page_number,
                    "slide_number": result.slide_number,
                    "content": result.content,
                    "similarity": round(
                        1 - result.distance, 4
                    ),
                })

            return Response(
                {
                    "query": query,
                    "selected_document": (
                        DocumentSerializer(selected_document).data
                        if selected_document else None
                    ),
                    "total_results": len(response_data),
                    "results": response_data,
                },
                status=status.HTTP_200_OK
            )

        except Exception:

            logger.exception("Semantic search failed")

            return Response(
                {
                    "error": (
                        "Semantic search could not be completed. "
                        "Please try again."
                    )
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )


# =====================================================
# 4. RAG QUESTION ANSWERING API
# =====================================================

class RAGQuestionAPIView(APIView):

    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        request=RAGQuestionSerializer,
        responses={
            200: OpenApiResponse(
                description=(
                    "AI-generated answer and relevant document sources."
                )
            ),
            503: OpenApiResponse(
                description="RAG answer generation service unavailable."
            ),
        },
        description=(
            "Generate an AI answer using relevant passages "
            "from all uploaded documents or one selected document."
        ),
    )
    def post(self, request):

        serializer = RAGQuestionSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        question = serializer.validated_data["question"]
        limit = serializer.validated_data["limit"]
        document_id = serializer.validated_data.get("document_id")

        selected_document = get_selected_document(
            request,
            document_id
        )

        try:

            rag_arguments = {
                "query": question,
                "user": request.user,
                "limit": limit,
            }

            if selected_document is not None:
                rag_arguments["document_id"] = selected_document.id

            result = generate_rag_answer(**rag_arguments)

            return Response(
                {
                    "question": question,
                    "selected_document": (
                        DocumentSerializer(selected_document).data
                        if selected_document else None
                    ),
                    "answer": result["answer"],
                    "sources": result["sources"],
                    "documents_used": result.get(
                        "documents_used", []
                    ),
                },
                status=status.HTTP_200_OK
            )

        except Exception:

            logger.exception("RAG answer generation failed")

            return Response(
                {
                    "error": (
                        "Unable to generate an answer. "
                        "Please try again."
                    )
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )


# =====================================================
# 5. KNOWLEDGE CONVERSATION LIST AND CREATE API
# =====================================================

class KnowledgeConversationListCreateAPIView(
    generics.ListCreateAPIView
):

    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):

        if getattr(self, "swagger_fake_view", False):
            return KnowledgeConversation.objects.none()

        return KnowledgeConversation.objects.filter(
            user=self.request.user
        ).order_by("-updated_at")

    def get_serializer_class(self):

        if self.request.method == "POST":
            return KnowledgeConversationCreateSerializer

        return KnowledgeConversationSerializer

    def perform_create(self, serializer):
        serializer.save(
            user=self.request.user
        )


# =====================================================
# 6. KNOWLEDGE CONVERSATION DETAIL API
# =====================================================

class KnowledgeConversationDetailAPIView(
    generics.RetrieveAPIView
):

    serializer_class = KnowledgeConversationSerializer

    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):

        if getattr(self, "swagger_fake_view", False):
            return KnowledgeConversation.objects.none()

        return KnowledgeConversation.objects.filter(
            user=self.request.user
        ).prefetch_related("messages")


# =====================================================
# 7. KNOWLEDGE CONVERSATION MESSAGE API
# =====================================================

class KnowledgeConversationMessageAPIView(APIView):

    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        request=RAGQuestionSerializer,
        responses={
            200: OpenApiResponse(
                description=(
                    "Conversation response containing the AI answer, "
                    "sources, and saved assistant message."
                )
            ),
            503: OpenApiResponse(
                description="AI conversation response unavailable."
            ),
        },
        description=(
            "Send a question in an existing Knowledge Chat "
            "conversation. Previous messages are supplied "
            "to the RAG service as conversational context. "
            "An optional document ID restricts retrieval."
        ),
    )
    def post(self, request, pk):

        conversation = get_object_or_404(
            KnowledgeConversation,
            pk=pk,
            user=request.user
        )

        serializer = RAGQuestionSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        question = serializer.validated_data["question"]
        limit = serializer.validated_data["limit"]
        document_id = serializer.validated_data.get("document_id")

        selected_document = get_selected_document(
            request,
            document_id
        )

        user_message = KnowledgeMessage.objects.create(
            conversation=conversation,
            role="user",
            content=question
        )

        try:

            previous_messages = list(
                KnowledgeMessage.objects.filter(
                    conversation=conversation
                )
                .exclude(pk=user_message.pk)
                .order_by("-created_at", "-pk")[:10]
            )

            previous_messages.reverse()

            conversation_history = [
                {
                    "role": message.role,
                    "content": message.content,
                }
                for message in previous_messages
            ]

            rag_arguments = {
                "query": question,
                "user": request.user,
                "limit": limit,
                "conversation_history": conversation_history,
            }

            if selected_document is not None:
                rag_arguments["document_id"] = selected_document.id

            result = generate_rag_answer(**rag_arguments)

            answer = result["answer"]
            sources = result["sources"]

            assistant_message = KnowledgeMessage.objects.create(
                conversation=conversation,
                role="assistant",
                content=answer,
                sources=sources
            )

            if conversation.title == "New Knowledge Chat":
                conversation.title = question[:80]

            conversation.save()

            return Response(
                {
                    "conversation_id": conversation.id,
                    "question": question,
                    "selected_document": (
                        DocumentSerializer(selected_document).data
                        if selected_document else None
                    ),
                    "answer": answer,
                    "sources": sources,
                    "documents_used": result.get(
                        "documents_used", []
                    ),
                    "message": KnowledgeMessageSerializer(
                        assistant_message
                    ).data,
                },
                status=status.HTTP_200_OK
            )

        except Exception:

            logger.exception(
                "Knowledge conversation message generation failed "
                "for conversation %s",
                pk
            )

            return Response(
                {
                    "error": (
                        "Unable to generate an answer. "
                        "Your question was saved, but the "
                        "AI response could not be generated."
                    )
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )
