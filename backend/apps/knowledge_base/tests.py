
import tempfile
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings

from rest_framework.test import APIClient

from .models import (
    Document,
    DocumentChunk,
    KnowledgeConversation,
    KnowledgeMessage,
)

User = get_user_model()


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class KnowledgeBaseAPITests(TestCase):

    def setUp(self):
        self.client = APIClient()

        self.user = User.objects.create_user(
            username="knowledge_student",
            email="student@example.com",
            password="TestPassword123!",
        )

        self.other_user = User.objects.create_user(
            username="other_student",
            email="other@example.com",
            password="TestPassword123!",
        )

        self.client.force_authenticate(user=self.user)

        self.documents_url = "/api/v1/knowledge/documents/"
        self.conversations_url = "/api/v1/knowledge/conversations/"
        self.search_url = "/api/v1/knowledge/search/"
        self.ask_url = "/api/v1/knowledge/ask/"

    # ---------------------------------------------------------
    # HELPERS
    # ---------------------------------------------------------

    def create_document(self, user, title):
        uploaded_file = SimpleUploadedFile(
            "python_notes.pdf",
            b"%PDF-1.4 test document content",
            content_type="application/pdf",
        )

        return Document.objects.create(
            uploaded_by=user,
            title=title,
            file=uploaded_file,
            original_filename="python_notes.pdf",
            file_type="pdf",
            file_size=uploaded_file.size,
        )

    def create_chunk(self, document, content="Python functions are reusable blocks of code."):
        return DocumentChunk.objects.create(
            document=document,
            chunk_index=0,
            content=content,
            page_number=1,
            metadata={"file_type": "pdf"},
        )

    # ---------------------------------------------------------
    # 1. DOCUMENT LIST AND USER ISOLATION
    # ---------------------------------------------------------

    def test_document_list_only_returns_current_users_documents(self):
        self.create_document(self.user, "My Python Notes")
        self.create_document(self.other_user, "Other Student Notes")

        response = self.client.get(self.documents_url)

        self.assertEqual(response.status_code, 200)

        documents = (
            response.data.get("results", [])
            if isinstance(response.data, dict)
            else response.data
        )

        self.assertEqual(len(documents), 1)
        self.assertEqual(documents[0]["title"], "My Python Notes")

    # ---------------------------------------------------------
    # 2. DOCUMENT UPLOAD
    # ---------------------------------------------------------

    def test_document_upload_saves_file_metadata(self):
        uploaded_file = SimpleUploadedFile(
            "python_notes.pdf",
            b"%PDF-1.4 sample content",
            content_type="application/pdf",
        )

        response = self.client.post(
            self.documents_url,
            {
                "title": "Uploaded Python Notes",
                "file": uploaded_file,
            },
            format="multipart",
        )

        self.assertEqual(response.status_code, 201)

        document = Document.objects.get(
            pk=response.data["id"]
        )

        self.assertEqual(document.uploaded_by, self.user)
        self.assertEqual(document.original_filename, "python_notes.pdf")
        self.assertEqual(document.file_type, "pdf")
        self.assertGreater(document.file_size, 0)
        self.assertEqual(document.status, "uploaded")

    def test_document_upload_rejects_unsupported_extension(self):
        uploaded_file = SimpleUploadedFile(
            "malicious.exe",
            b"test content",
            content_type="application/octet-stream",
        )

        response = self.client.post(
            self.documents_url,
            {
                "title": "Unsupported File",
                "file": uploaded_file,
            },
            format="multipart",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Document.objects.count(), 0)

    def test_document_upload_rejects_empty_file(self):
        uploaded_file = SimpleUploadedFile(
            "empty.pdf",
            b"",
            content_type="application/pdf",
        )

        response = self.client.post(
            self.documents_url,
            {
                "title": "Empty File",
                "file": uploaded_file,
            },
            format="multipart",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Document.objects.count(), 0)

    # ---------------------------------------------------------
    # 3. DOCUMENT EXTRACTION AND INDEXING
    # ---------------------------------------------------------

    @patch("apps.knowledge_base.views.generate_document_embeddings")
    @patch("apps.knowledge_base.views.save_document_chunks")
    @patch("apps.knowledge_base.views.extract_document_text")
    def test_document_extraction_and_indexing(
        self,
        mock_extract,
        mock_chunks,
        mock_embeddings,
    ):
        document = self.create_document(
            self.user,
            "Python Extraction Test",
        )

        mock_extract.return_value = (
            "--- Page 1 ---\nPython functions are reusable blocks."
        )

        mock_chunks.return_value = 3

        mock_embeddings.return_value = {
            "processed": 3,
            "failed": 0,
            "remaining": 0,
        }

        response = self.client.post(
            f"{self.documents_url}{document.id}/extract/"
        )

        self.assertEqual(response.status_code, 200)

        document.refresh_from_db()

        self.assertEqual(document.status, "processed")
        self.assertIn("Python functions", document.extracted_text)

        mock_extract.assert_called_once_with(document)
        mock_chunks.assert_called_once_with(document)

        mock_embeddings.assert_called_once_with(
            document.id,
            batch_size=10,
        )

        self.assertEqual(response.data["indexing"]["total_chunks"], 3)
        self.assertEqual(response.data["indexing"]["embeddings_processed"], 3)
        self.assertEqual(response.data["indexing"]["embeddings_failed"], 0)
        self.assertEqual(response.data["indexing"]["embeddings_remaining"], 0)

    @patch("apps.knowledge_base.views.extract_document_text")
    def test_document_extraction_failure_marks_document_failed(
        self,
        mock_extract,
    ):
        document = self.create_document(
            self.user,
            "Failed Extraction Test",
        )

        mock_extract.side_effect = ValueError("Invalid document")

        response = self.client.post(
            f"{self.documents_url}{document.id}/extract/"
        )

        self.assertEqual(response.status_code, 400)

        document.refresh_from_db()

        self.assertEqual(document.status, "failed")

    def test_user_cannot_extract_another_users_document(self):
        document = self.create_document(
            self.other_user,
            "Private Document",
        )

        response = self.client.post(
            f"{self.documents_url}{document.id}/extract/"
        )

        self.assertEqual(response.status_code, 404)

    # ---------------------------------------------------------
    # 4. SEMANTIC SEARCH
    # ---------------------------------------------------------

    @patch("apps.knowledge_base.views.semantic_search")
    def test_semantic_search_returns_results(
        self,
        mock_search,
    ):
        document = self.create_document(
            self.user,
            "Python Search Notes",
        )

        chunk = self.create_chunk(document)

        chunk.distance = 0.15
        mock_search.return_value = [chunk]

        response = self.client.post(
            self.search_url,
            {
                "query": "Explain Python functions",
                "limit": 5,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["total_results"], 1)

        result = response.data["results"][0]

        self.assertEqual(result["document_title"], "Python Search Notes")
        self.assertEqual(result["chunk_id"], chunk.id)
        self.assertEqual(result["similarity"], 0.85)

        mock_search.assert_called_once_with(
            query="Explain Python functions",
            user=self.user,
            limit=5,
        )

    @patch("apps.knowledge_base.views.semantic_search")
    def test_semantic_search_handles_service_failure(
        self,
        mock_search,
    ):
        mock_search.side_effect = Exception("Embedding service unavailable")

        response = self.client.post(
            self.search_url,
            {
                "query": "Explain Python",
                "limit": 5,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 503)

    def test_semantic_search_rejects_invalid_limit(self):
        response = self.client.post(
            self.search_url,
            {
                "query": "Explain Python",
                "limit": 25,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    # ---------------------------------------------------------
    # 5. RAG QUESTION ANSWERING
    # ---------------------------------------------------------

    @patch("apps.knowledge_base.views.generate_rag_answer")
    def test_rag_question_returns_answer_and_sources(
        self,
        mock_generate,
    ):
        mock_generate.return_value = {
            "answer": "A Python function is reusable code.",
            "sources": [
                {
                    "source": "Source 1",
                    "document_title": "Python Notes",
                    "chunk_id": 1,
                    "chunk_index": 0,
                    "page_number": 1,
                    "slide_number": None,
                    "similarity": 0.95,
                }
            ],
        }

        response = self.client.post(
            self.ask_url,
            {
                "question": "What is a Python function?",
                "limit": 5,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data["answer"],
            "A Python function is reusable code.",
        )

        self.assertEqual(len(response.data["sources"]), 1)

        mock_generate.assert_called_once_with(
            query="What is a Python function?",
            user=self.user,
            limit=5,
        )

    @patch("apps.knowledge_base.views.generate_rag_answer")
    def test_rag_question_handles_ai_service_failure(
        self,
        mock_generate,
    ):
        mock_generate.side_effect = Exception("Gemini unavailable")

        response = self.client.post(
            self.ask_url,
            {
                "question": "Explain Python functions",
                "limit": 5,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 503)

    def test_rag_question_rejects_empty_question(self):
        response = self.client.post(
            self.ask_url,
            {
                "question": "",
                "limit": 5,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    # ---------------------------------------------------------
    # 6. CONVERSATION CREATION AND ACCESS
    # ---------------------------------------------------------

    def test_create_knowledge_conversation(self):
        response = self.client.post(
            self.conversations_url,
            {
                "title": "Python Learning Discussion",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)

        conversation = KnowledgeConversation.objects.get(
            pk=response.data["id"]
        )

        self.assertEqual(conversation.user, self.user)
        self.assertEqual(
            conversation.title,
            "Python Learning Discussion",
        )

    def test_user_cannot_retrieve_another_users_conversation(self):
        conversation = KnowledgeConversation.objects.create(
            user=self.other_user,
            title="Private Conversation",
        )

        response = self.client.get(
            f"{self.conversations_url}{conversation.id}/"
        )

        self.assertEqual(response.status_code, 404)

    # ---------------------------------------------------------
    # 7. CONVERSATION MESSAGE AND RAG ANSWER
    # ---------------------------------------------------------

    @patch("apps.knowledge_base.views.generate_rag_answer")
    def test_send_message_and_save_ai_answer(
        self,
        mock_generate_answer,
    ):
        conversation = KnowledgeConversation.objects.create(
            user=self.user,
            title="New Knowledge Chat",
        )

        mock_generate_answer.return_value = {
            "answer": "A Python function is a reusable block of code.",
            "sources": [
                {
                    "source": "Source 1",
                    "document_title": "Python Notes",
                    "chunk_id": 1,
                    "chunk_index": 0,
                    "page_number": 2,
                    "slide_number": None,
                    "similarity": 0.95,
                },
            ],
        }

        response = self.client.post(
            f"{self.conversations_url}{conversation.id}/messages/",
            {
                "question": "What is a Python function?",
                "limit": 5,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data["answer"],
            "A Python function is a reusable block of code.",
        )

        self.assertEqual(len(response.data["sources"]), 1)
        self.assertEqual(conversation.messages.count(), 2)
        self.assertEqual(
            conversation.messages.filter(role="user").count(),
            1,
        )
        self.assertEqual(
            conversation.messages.filter(role="assistant").count(),
            1,
        )

        mock_generate_answer.assert_called_once()

        self.assertEqual(
            mock_generate_answer.call_args.kwargs["conversation_history"],
            [],
        )

    # ---------------------------------------------------------
    # 8. CONVERSATIONAL MEMORY
    # ---------------------------------------------------------

    @patch("apps.knowledge_base.views.generate_rag_answer")
    def test_previous_messages_are_passed_to_rag(
        self,
        mock_generate_answer,
    ):
        conversation = KnowledgeConversation.objects.create(
            user=self.user,
            title="Python Learning Discussion",
        )

        mock_generate_answer.return_value = {
            "answer": "Here is another Python function example.",
            "sources": [],
        }

        messages_url = (
            f"{self.conversations_url}{conversation.id}/messages/"
        )

        first_response = self.client.post(
            messages_url,
            {
                "question": "Explain Python functions.",
                "limit": 5,
            },
            format="json",
        )

        self.assertEqual(first_response.status_code, 200)

        second_response = self.client.post(
            messages_url,
            {
                "question": "Give me another example of that.",
                "limit": 5,
            },
            format="json",
        )

        self.assertEqual(second_response.status_code, 200)
        self.assertEqual(mock_generate_answer.call_count, 2)

        history = (
            mock_generate_answer.call_args_list[1]
            .kwargs["conversation_history"]
        )

        self.assertEqual(len(history), 2)

        self.assertEqual(history[0]["role"], "user")
        self.assertEqual(
            history[0]["content"],
            "Explain Python functions.",
        )

        self.assertEqual(history[1]["role"], "assistant")
        self.assertEqual(
            history[1]["content"],
            "Here is another Python function example.",
        )

    # ---------------------------------------------------------
    # 9. CONVERSATION MESSAGE PERSISTENCE
    # ---------------------------------------------------------

    def test_conversation_messages_are_saved(self):
        conversation = KnowledgeConversation.objects.create(
            user=self.user,
            title="Python Discussion",
        )

        KnowledgeMessage.objects.create(
            conversation=conversation,
            role="user",
            content="Explain Python functions.",
        )

        KnowledgeMessage.objects.create(
            conversation=conversation,
            role="assistant",
            content="Functions are reusable blocks of code.",
            sources=[],
        )

        response = self.client.get(
            f"{self.conversations_url}{conversation.id}/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["messages"]), 2)

        self.assertEqual(
            response.data["messages"][0]["role"],
            "user",
        )

        self.assertEqual(
            response.data["messages"][1]["role"],
            "assistant",
        )
