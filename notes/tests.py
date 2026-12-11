import io
import tempfile
import zipfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import UserFile

MEDIA = tempfile.mkdtemp()


def make_docx():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("[Content_Types].xml", "<Types/>")
        z.writestr("word/document.xml", "<document/>")
    return buf.getvalue()


def pdf(name="a.pdf"):
    return SimpleUploadedFile(name, b"%PDF-1.4 test", content_type="application/pdf")


@override_settings(MEDIA_ROOT=MEDIA)
class UploadTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("ali", "a@a.uz", "Kuchli-Parol-2026")
        self.client.force_login(self.user)
        self.url = reverse("notes:upload")

    def test_valid_pdf_and_docx_accepted(self):
        self.client.post(self.url, {"title": "PDF", "file": pdf()})
        self.client.post(self.url, {"title": "DOCX", "file": SimpleUploadedFile("b.docx", make_docx())})
        self.assertEqual(UserFile.objects.count(), 2)

    def test_disallowed_extension_rejected(self):
        self.client.post(self.url, {"title": "x", "file": SimpleUploadedFile("virus.exe", b"MZ...")})
        self.client.post(self.url, {"title": "x", "file": SimpleUploadedFile("sahifa.html", b"<script>alert(1)</script>")})
        self.assertEqual(UserFile.objects.count(), 0)

    def test_fake_pdf_rejected_by_magic_bytes(self):
        self.client.post(self.url, {"title": "x", "file": SimpleUploadedFile("fake.pdf", b"MZ\x90\x00 exe")})
        self.assertEqual(UserFile.objects.count(), 0)

    def test_fake_docx_rejected(self):
        self.client.post(self.url, {"title": "x", "file": SimpleUploadedFile("fake.docx", b"oddiy matn")})
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("boshqa.txt", "word/document.xml yo'q")
        self.client.post(self.url, {"title": "x", "file": SimpleUploadedFile("zip.docx", buf.getvalue())})
        self.assertEqual(UserFile.objects.count(), 0)

    def test_too_large_rejected(self):
        big = SimpleUploadedFile("big.pdf", b"%PDF-" + b"0" * (5 * 1024 * 1024 + 1))
        self.client.post(self.url, {"title": "x", "file": big})
        self.assertEqual(UserFile.objects.count(), 0)

    def test_stored_name_is_random_and_title_sanitized(self):
        self.client.post(self.url, {"title": "<script>alert(1)</script>Hisobot", "file": pdf("../../evil.pdf")})
        obj = UserFile.objects.get()
        self.assertNotIn("<script", obj.title)
        self.assertNotIn("evil", obj.file.name)       # diskdagi nom tasodifiy
        self.assertNotIn("..", obj.file.name)


@override_settings(MEDIA_ROOT=MEDIA)
class SearchAndAccessTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user("ali", "a@a.uz", "Kuchli-Parol-2026")
        self.other = User.objects.create_user("vali", "v@a.uz", "Kuchli-Parol-2026")
        self.client.force_login(self.owner)
        self.client.post(reverse("notes:upload"), {"title": "Maxfiy hisobot", "file": pdf()})
        self.obj = UserFile.objects.get()

    def test_search_finds_by_title(self):
        resp = self.client.get(reverse("notes:list"), {"q": "hisobot"})
        self.assertEqual(len(resp.context["files"]), 1)

    def test_sql_injection_payload_is_plain_text(self):
        for payload in ["' OR '1'='1", "'; DROP TABLE notes_userfile;--"]:
            resp = self.client.get(reverse("notes:list"), {"q": payload})
            self.assertEqual(resp.status_code, 200)
            self.assertEqual(len(resp.context["files"]), 0)
        self.assertEqual(UserFile.objects.count(), 1)

    def test_download_is_attachment_for_owner(self):
        resp = self.client.get(reverse("notes:download", args=[self.obj.pk]))
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp["Content-Disposition"].startswith("attachment"))
        self.assertEqual(resp["X-Content-Type-Options"], "nosniff")
        resp.close()

    def test_other_user_cannot_download_or_delete(self):
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(reverse("notes:download", args=[self.obj.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("notes:delete", args=[self.obj.pk])).status_code, 404)
        self.assertTrue(UserFile.objects.filter(pk=self.obj.pk).exists())

    def test_anonymous_redirected_to_login(self):
        self.client.logout()
        resp = self.client.get(reverse("notes:list"))
        self.assertEqual(resp.status_code, 302)
        self.assertIn("/accounts/login/", resp["Location"])
        resp = self.client.get(reverse("notes:download", args=[self.obj.pk]))
        self.assertEqual(resp.status_code, 302)

    def test_delete_removes_file_from_disk(self):
        import os
        path = self.obj.file.path
        self.assertTrue(os.path.exists(path))
        self.client.post(reverse("notes:delete", args=[self.obj.pk]))
        self.assertFalse(os.path.exists(path))
