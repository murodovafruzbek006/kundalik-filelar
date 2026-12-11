from django.db import models


class LoginAttempt(models.Model):
    """
    Kirish urinishlari jurnali.
    Brute-force hujumini aniqlash va audit uchun ishlatiladi.
    Parol HECH QACHON saqlanmaydi.
    """
    username = models.CharField(max_length=150, db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    successful = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        status = "OK" if self.successful else "FAIL"
        return f"{self.username} [{status}] {self.created_at:%Y-%m-%d %H:%M}"
