from django.contrib import admin

from .models import ChatMessage


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ("room_name", "username", "message", "created_at")
    list_filter = ("room_name", "created_at")
    search_fields = ("room_name", "username", "message")
