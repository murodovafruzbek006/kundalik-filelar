import os
import uuid

from django.conf import settings
from django.db import models


def upload_path(instance, filename):
    """
    XAVFSIZLIK: diskdagi fayl nomi foydalanuvchi bergan nomdan EMAS,
    tasodifiy UUID dan olinadi (path traversal va nomlar to'qnashuvining oldini oladi).
    Asl nom alohida maydonda (original_name) saqlanadi.
    """
    ext = os.path.splitext(filename)[1].lower()
    return f"uploads/user_{instance.owner_id}/{uuid.uuid4().hex}{ext}"


class UserFile(models.Model):
    """Foydalanuvchining yuklagan fayli (PDF yoki DOCX). Har bir fayl bitta egaga tegishli."""
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="files")
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to=upload_path)
    original_name = models.CharField(max_length=255)
    size = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
