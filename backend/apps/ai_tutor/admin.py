from django.contrib import admin

# Register your models here.

from django.contrib import admin

from .models import Conversation, ChatMessage


class ChatMessageInline(admin.TabularInline):
    model = ChatMessage
    extra = 0
    readonly_fields = ["created_at"]


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):

    list_display = [
        "id",
        "title",
        "user",
        "created_at",
        "updated_at",
    ]

    search_fields = [
        "title",
        "user__username",
    ]

    list_filter = [
        "created_at",
        "updated_at",
    ]

    inlines = [ChatMessageInline]


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):

    list_display = [
        "id",
        "conversation",
        "role",
        "created_at",
    ]

    list_filter = [
        "role",
        "created_at",
    ]

    search_fields = [
        "content",
        "conversation__title",
        "conversation__user__username",
    ]
