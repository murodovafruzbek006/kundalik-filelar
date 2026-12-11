from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse

from .models import LoginAttempt


class PasswordHashingTests(TestCase):
    def test_password_is_hashed_with_argon2(self):
        user = User.objects.create_user("ali", "ali@example.com", "Kuchli-Parol-2026")
        self.assertTrue(user.password.startswith("argon2"))
        self.assertNotIn("Kuchli-Parol-2026", user.password)


class RegistrationTests(TestCase):
    def test_weak_password_rejected(self):
        resp = self.client.post(reverse("accounts:register"), {
            "username": "vali", "email": "vali@example.com",
            "password1": "12345678", "password2": "12345678",
        })
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(User.objects.filter(username="vali").exists())

    def test_successful_registration(self):
        resp = self.client.post(reverse("accounts:register"), {
            "username": "vali", "email": "vali@example.com",
            "password1": "Murakkab-Parol-77", "password2": "Murakkab-Parol-77",
        })
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(User.objects.filter(username="vali").exists())


class BruteForceTests(TestCase):
    def setUp(self):
        User.objects.create_user("ali", "ali@example.com", "Kuchli-Parol-2026")

    def test_lockout_after_five_failures(self):
        url = reverse("accounts:login")
        for _ in range(5):
            self.client.post(url, {"username": "ali", "password": "notogri"})
        self.assertEqual(LoginAttempt.objects.filter(username="ali", successful=False).count(), 5)
        # To'g'ri parol bilan ham kirib bo'lmaydi (bloklangan)
        resp = self.client.post(url, {"username": "ali", "password": "Kuchli-Parol-2026"})
        self.assertEqual(resp.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)


class CsrfTests(TestCase):
    def test_post_without_csrf_token_is_forbidden(self):
        strict = Client(enforce_csrf_checks=True)
        resp = strict.post(reverse("accounts:login"), {"username": "a", "password": "b"})
        self.assertEqual(resp.status_code, 403)


class OpenRedirectTests(TestCase):
    def test_external_next_url_is_ignored(self):
        User.objects.create_user("ali", "ali@example.com", "Kuchli-Parol-2026")
        resp = self.client.post(
            reverse("accounts:login") + "?next=https://evil.example.com/",
            {"username": "ali", "password": "Kuchli-Parol-2026"},
        )
        self.assertEqual(resp.status_code, 302)
        self.assertNotIn("evil.example.com", resp["Location"])


class SecurityHeadersTests(TestCase):
    def test_csp_header_present(self):
        resp = self.client.get(reverse("accounts:login"))
        self.assertIn("default-src 'self'", resp["Content-Security-Policy"])
        self.assertEqual(resp["X-Frame-Options"], "DENY")
