from django.db import models


class ChatMessage(models.Model):
    room_name = models.CharField(max_length=120, db_index=True)
    username = models.CharField(max_length=60)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ("created_at",)

    def __str__(self) -> str:
        return f"[{self.room_name}] {self.username}: {self.message[:25]}"
