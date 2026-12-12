
from pathlib import Path

from rest_framework import serializers

from .models import (
    Document,
    KnowledgeConversation,
    KnowledgeMessage,
)


class DocumentSerializer(serializers.ModelSerializer):

    uploaded_by = serializers.ReadOnlyField(
        source="uploaded_by.username"
    )

    class Meta:
        model = Document

        fields = [
            "id",
            "uploaded_by",
            "title",
            "file",
            "original_filename",
            "file_type",
            "file_size",
            "extracted_text",
            "status",
            "uploaded_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "uploaded_by",
            "original_filename",
            "file_type",
            "file_size",
            "extracted_text",
            "status",
            "uploaded_at",
            "updated_at",
        ]

    def validate_file(self, uploaded_file):

        allowed_extensions = ["pdf", "docx", "pptx"]

        extension = (
            Path(uploaded_file.name)
            .suffix.lower()
            .lstrip(".")
        )

        if extension not in allowed_extensions:
            raise serializers.ValidationError(
                "Only PDF, DOCX and PPTX files are allowed."
            )

        max_size = 20 * 1024 * 1024

        if uploaded_file.size > max_size:
            raise serializers.ValidationError(
                "File size cannot exceed 20 MB."
            )

        if uploaded_file.size == 0:
            raise serializers.ValidationError(
                "Empty files are not allowed."
            )

        return uploaded_file

    def create(self, validated_data):

        uploaded_file = validated_data["file"]

        extension = (
            Path(uploaded_file.name)
            .suffix.lower()
            .lstrip(".")
        )

        validated_data["original_filename"] = Path(
            uploaded_file.name
        ).name

        validated_data["file_type"] = extension

        validated_data["file_size"] = uploaded_file.size

        return super().create(validated_data)


class SemanticSearchRequestSerializer(serializers.Serializer):

    query = serializers.CharField(
        required=True,
        allow_blank=False,
        help_text="Enter your semantic search question.",
    )

    limit = serializers.IntegerField(
        required=False,
        default=5,
        min_value=1,
        max_value=20,
    )

    document_id = serializers.IntegerField(
        required=False,
        allow_null=True,
        min_value=1,
        help_text="Optional ID of the uploaded document to search.",
    )


class RAGQuestionSerializer(serializers.Serializer):

    question = serializers.CharField(
        required=True,
        allow_blank=False,
        help_text="Ask a question about your uploaded documents.",
    )

    limit = serializers.IntegerField(
        required=False,
        default=5,
        min_value=1,
        max_value=20,
    )

    document_id = serializers.IntegerField(
        required=False,
        allow_null=True,
        min_value=1,
        help_text="Optional ID of the uploaded document to use.",
    )


class KnowledgeMessageSerializer(serializers.ModelSerializer):

    class Meta:
        model = KnowledgeMessage

        fields = [
            "id",
            "role",
            "content",
            "sources",
            "created_at",
        ]

        read_only_fields = fields


class KnowledgeConversationSerializer(serializers.ModelSerializer):

    messages = KnowledgeMessageSerializer(
        many=True,
        read_only=True,
    )

    class Meta:
        model = KnowledgeConversation

        fields = [
            "id",
            "title",
            "created_at",
            "updated_at",
            "messages",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
            "messages",
        ]


class KnowledgeConversationCreateSerializer(serializers.ModelSerializer):

    class Meta:
        model = KnowledgeConversation

        fields = [
            "id",
            "title",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]
