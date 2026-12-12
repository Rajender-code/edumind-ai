
from rest_framework import serializers

from .models import Conversation, ChatMessage


class AITutorMessageSerializer(serializers.Serializer):

    role = serializers.ChoiceField(
        choices=["user", "assistant"]
    )

    content = serializers.CharField(
        required=True,
        max_length=4000,
        allow_blank=False,
    )


class AITutorQuestionSerializer(serializers.Serializer):

    question = serializers.CharField(
        required=True,
        min_length=3,
        max_length=4000,
        trim_whitespace=True,
    )

    history = serializers.ListField(
        child=AITutorMessageSerializer(),
        required=False,
        max_length=10,
    )


class AITutorAnswerSerializer(serializers.Serializer):

    question = serializers.CharField()
    answer = serializers.CharField()


class ChatMessageSerializer(serializers.ModelSerializer):

    class Meta:
        model = ChatMessage

        fields = [
            "id",
            "role",
            "content",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
        ]


class ConversationSerializer(serializers.ModelSerializer):

    messages = ChatMessageSerializer(
        many=True,
        read_only=True,
    )

    class Meta:
        model = Conversation

        fields = [
            "id",
            "title",
            "messages",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]


class ConversationCreateSerializer(serializers.ModelSerializer):

    class Meta:
        model = Conversation

        fields = [
            "id",
            "title",
        ]

        read_only_fields = [
            "id",
        ]


class AIQuizGenerateSerializer(serializers.Serializer):

    topic = serializers.CharField(
        required=True,
        min_length=2,
        max_length=200,
        trim_whitespace=True,
    )

    difficulty = serializers.ChoiceField(
        choices=[
            "beginner",
            "intermediate",
            "advanced",
        ],
        required=False,
        default="beginner",
    )

    question_count = serializers.IntegerField(
        required=False,
        default=5,
        min_value=1,
        max_value=10,
    )

    personalized = serializers.BooleanField(
        required=False,
        default=True,
    )


class AIQuizScoreSerializer(serializers.Serializer):

    quiz_id = serializers.IntegerField(
        min_value=1,
    )

    answers = serializers.DictField(
        child=serializers.IntegerField(
            min_value=0,
            max_value=3,
        ),
        allow_empty=False,
    )
