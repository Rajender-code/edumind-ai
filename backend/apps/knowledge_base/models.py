
from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.db import models
from pgvector.django import VectorField


def validate_document_size(file):
    """Limit uploaded documents to 20 MB."""

    max_size = 20 * 1024 * 1024

    if file.size > max_size:
        from django.core.exceptions import ValidationError

        raise ValidationError(
            "Document size cannot exceed 20 MB."
        )


class Document(models.Model):

    FILE_TYPE_CHOICES = [
        ("pdf", "PDF"),
        ("docx", "Word Document"),
        ("pptx", "PowerPoint"),
    ]

    STATUS_CHOICES = [
        ("uploaded", "Uploaded"),
        ("processing", "Processing"),
        ("processed", "Processed"),
        ("failed", "Failed"),
    ]

    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="knowledge_documents",
    )

    title = models.CharField(max_length=255)

    file = models.FileField(
        upload_to="knowledge_documents/%Y/%m/%d/",
        validators=[
            FileExtensionValidator(
                allowed_extensions=["pdf", "docx", "pptx"]
            ),
            validate_document_size,
        ],
    )

    original_filename = models.CharField(max_length=255)

    file_type = models.CharField(
        max_length=10,
        choices=FILE_TYPE_CHOICES,
    )

    file_size = models.PositiveBigIntegerField(default=0)

    extracted_text = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="uploaded",
    )

    uploaded_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-uploaded_at"]
        verbose_name = "Knowledge Document"
        verbose_name_plural = "Knowledge Documents"

    def __str__(self):
        return self.title


class DocumentChunk(models.Model):
    """
    Stores smaller text sections extracted from
    uploaded knowledge-base documents.
    """

    document = models.ForeignKey(
        Document,
        on_delete=models.CASCADE,
        related_name="chunks",
    )

    chunk_index = models.PositiveIntegerField()

    content = models.TextField()

    # Gemini embedding vector: 768 dimensions
    embedding = VectorField(
        dimensions=768,
        null=True,
        blank=True,
    )

    # Source location information
    page_number = models.PositiveIntegerField(
        null=True,
        blank=True,
    )

    slide_number = models.PositiveIntegerField(
        null=True,
        blank=True,
    )

    # Flexible metadata for future RAG features
    metadata = models.JSONField(
        default=dict,
        blank=True,
    )

    character_count = models.PositiveIntegerField(
        default=0,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ["document", "chunk_index"]

        constraints = [
            models.UniqueConstraint(
                fields=["document", "chunk_index"],
                name="unique_document_chunk_index",
            ),
        ]

        indexes = [
            models.Index(
                fields=["document", "chunk_index"],
                name="doc_chunk_order_idx",
            ),
        ]

        verbose_name = "Document Chunk"
        verbose_name_plural = "Document Chunks"

    def save(self, *args, **kwargs):
        self.character_count = len(self.content or "")
        super().save(*args, **kwargs)

    def __str__(self):
        return (
            f"{self.document.title} - "
            f"Chunk {self.chunk_index}"
        )





class KnowledgeConversation(models.Model):
    """
    Stores a student's RAG knowledge-chat conversations.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="knowledge_conversations",
    )

    title = models.CharField(
        max_length=255,
        default="New Knowledge Chat",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["-updated_at"]
        verbose_name = "Knowledge Conversation"
        verbose_name_plural = "Knowledge Conversations"

    def __str__(self):
        return f"{self.title} - {self.user}"


class KnowledgeMessage(models.Model):
    """
    Stores individual student and AI messages,
    including the sources used for AI answers.
    """

    ROLE_CHOICES = [
        ("user", "User"),
        ("assistant", "Assistant"),
    ]

    conversation = models.ForeignKey(
        KnowledgeConversation,
        on_delete=models.CASCADE,
        related_name="messages",
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
    )

    content = models.TextField()

    sources = models.JSONField(
        default=list,
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ["created_at"]
        verbose_name = "Knowledge Message"
        verbose_name_plural = "Knowledge Messages"

    def __str__(self):
        return (
            f"{self.role}: "
            f"{self.content[:50]}"
        )
