"""
SecureNotes loyihasi sozlamalari.
Xavfsizlikka oid sozlamalar "XAVFSIZLIK" belgisi bilan izohlangan.
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# XAVFSIZLIK: maxfiy kalit kodda emas, muhit o'zgaruvchisida saqlanadi.
# Ishlab chiqarishda DJANGO_SECRET_KEY ni albatta o'zgartiring!
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "dev-only-insecure-key-change-me")

# XAVFSIZLIK: DEBUG rejimi faqat rivojlantirishda yoqiladi.
# Ishlab chiqarishda: DJANGO_DEBUG=0
DEBUG = os.environ.get("DJANGO_DEBUG", "1") == "1"

ALLOWED_HOSTS = os.environ.get("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "accounts",
    "notes",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",       # HSTS, SSL redirect, nosniff
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",            # XAVFSIZLIK: CSRF himoyasi
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",  # Clickjacking himoyasi
    "config.middleware.SecurityHeadersMiddleware",          # CSP va boshqa sarlavhalar
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            # XAVFSIZLIK: autoescape standart holda yoqilgan (XSS dan himoya).
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# Ma'lumotlar bazasi. PostgreSQL ga o'tish uchun pastdagi izohni oching.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
    # "default": {
    #     "ENGINE": "django.db.backends.postgresql",
    #     "NAME": "securenotes", "USER": "postgres",
    #     "PASSWORD": os.environ.get("DB_PASSWORD", ""), "HOST": "localhost", "PORT": "5432",
    # }
}

# XAVFSIZLIK: parollarni Argon2 bilan xeshlash (birinchi - asosiy algoritm).
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",  # eski xeshlar uchun zaxira
]

# XAVFSIZLIK: parol murakkabligi talablari.
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
     "OPTIONS": {"min_length": 10}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "uz"
TIME_ZONE = "Asia/Tashkent"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]

# XAVFSIZLIK: yuklangan fayllar saytdan ochiq URL bilan berilmaydi (MEDIA_URL yo'q),
# faqat avtorizatsiyadan o'tgan egasiga notes.views.file_download orqali beriladi.
MEDIA_ROOT = BASE_DIR / "private_media"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "accounts:login"
LOGIN_REDIRECT_URL = "notes:list"
LOGOUT_REDIRECT_URL = "accounts:login"

# ---------------- XAVFSIZLIK: sessiya va cookie sozlamalari ----------------
SESSION_COOKIE_HTTPONLY = True          # JavaScript sessiya cookie'sini o'qiy olmaydi
SESSION_COOKIE_SAMESITE = "Lax"         # CSRF ga qarshi qo'shimcha himoya
CSRF_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_AGE = 30 * 60            # 30 daqiqa faolsizlikdan keyin sessiya tugaydi
SESSION_SAVE_EVERY_REQUEST = True       # har so'rovda muddat yangilanadi
SESSION_EXPIRE_AT_BROWSER_CLOSE = True  # brauzer yopilganda sessiya tugaydi

SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
SECURE_REFERRER_POLICY = "same-origin"

# HTTPS yoqilgan (ishlab chiqarish) muhitida qo'shimcha sozlamalar
if not DEBUG:
    SESSION_COOKIE_SECURE = True         # cookie faqat HTTPS orqali yuboriladi
    CSRF_COOKIE_SECURE = True
    SECURE_SSL_REDIRECT = True           # HTTP -> HTTPS yo'naltirish
    SECURE_HSTS_SECONDS = 31536000       # 1 yil HSTS
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True

# Brute-force himoyasi parametrlari (accounts/utils.py da ishlatiladi)
LOGIN_MAX_ATTEMPTS = 5          # ketma-ket xato urinishlar soni
LOGIN_LOCK_MINUTES = 15         # bloklash muddati (daqiqa)
