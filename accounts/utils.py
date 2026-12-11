"""Brute-force hujumidan himoya yordamchi funksiyalari."""
from datetime import timedelta

from django.conf import settings
from django.utils import timezone

from .models import LoginAttempt


def get_client_ip(request):
    """
    Mijoz IP manzili. Eslatma: reverse-proxy ortida ishlaganda
    X-Forwarded-For faqat ishonchli proksi tomonidan o'rnatilganda ishlatilishi kerak.
    """
    return request.META.get("REMOTE_ADDR")


def failed_attempts(username):
    """Oxirgi LOGIN_LOCK_MINUTES daqiqadagi muvaffaqiyatsiz urinishlar soni."""
    since = timezone.now() - timedelta(minutes=settings.LOGIN_LOCK_MINUTES)
    return LoginAttempt.objects.filter(
        username=username, successful=False, created_at__gte=since
    ).count()


def is_locked(username):
    """Foydalanuvchi vaqtincha bloklanganmi?"""
    return failed_attempts(username) >= settings.LOGIN_MAX_ATTEMPTS


def record_attempt(request, username, successful):
    LoginAttempt.objects.create(
        username=username, ip_address=get_client_ip(request), successful=successful
    )
    if successful:
        # Muvaffaqiyatli kirishdan keyin xato urinishlar hisobi tozalanadi
        LoginAttempt.objects.filter(username=username, successful=False).delete()
