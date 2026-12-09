import os

import dj_database_url

from .base import *
from .base import BASE_DIR, INSTALLED_APPS, MIDDLEWARE, REST_FRAMEWORK

DEBUG = False
SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
ALLOWED_HOSTS = [h for h in os.environ.get("DJANGO_ALLOWED_HOSTS", "").split(",") if h]

# Halaman /admin/ dimatikan di production (G6, T7.2). Vercel tidak punya
# shell, jadi superuser dan data admin dikelola dari komputer sendiri.
ADMIN_ENABLED = False

# Asal frontend yang boleh memanggil API, dipisah koma. Setiap asal memakai
# https dan tanpa garis miring di akhir, misalnya https://app.contoh.pages.dev.
# Kosong berarti tidak ada asal lain yang diizinkan.
CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get("DJANGO_CORS_ALLOWED_ORIGINS", "").split(",")
    if origin.strip()
]

# Alamat frontend untuk tautan di email (reset password). Wajib diisi di
# production: bila kosong, aplikasi gagal start supaya tautan tidak diam-diam
# mengarah ke localhost. Garis miring di akhir dibuang karena kode email
# menambahkan /reset-password.html sesudahnya.
FRONTEND_URL = os.environ["DJANGO_FRONTEND_URL"].rstrip("/")

# Database dari DATABASE_URL (PostgreSQL di Neon). Koneksi dicek sebelum dipakai
# karena Neon menidurkan komputenya setelah 5 menit tanpa aktivitas.
DATABASES = {
    "default": dj_database_url.parse(
        os.environ["DATABASE_URL"],
        conn_max_age=600,
        conn_health_checks=True,
    )
}

# Cache bersama untuk pembatas laju (throttling) DRF. Backend berjalan
# serverless di Vercel: tiap permintaan bisa dilayani proses berbeda, jadi cache
# di memori (bawaan Django) tidak mengumpulkan hitungan. Hitungan disimpan di
# tabel database. Tabelnya dibuat sekali dari komputer sendiri dengan
# `python manage.py createcachetable` (T7.8), sebelum kode ini dideploy.
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.db.DatabaseCache",
        "LOCATION": "throttle_cache",
        "OPTIONS": {"MAX_ENTRIES": 10000},
    }
}

# Vercel ada satu lapis di depan Django dan menimpa X-Forwarded-For dengan IP
# klien, jadi throttling membaca alamat terakhir di header itu (T7.8).
REST_FRAMEWORK = {**REST_FRAMEWORK, "NUM_PROXIES": 1}

# Email production dikirim lewat API Brevo (HTTPS), bukan SMTP, karena SMTP
# diblokir di banyak host. BREVO_API_KEY dan DJANGO_DEFAULT_FROM_EMAIL wajib
# diisi: bila kosong, aplikasi gagal start. Alamat pengirim harus sudah
# berstatus Verified di Brevo (T7.7).
INSTALLED_APPS = [*INSTALLED_APPS, "anymail"]
EMAIL_BACKEND = "anymail.backends.brevo.EmailBackend"
ANYMAIL = {"BREVO_API_KEY": os.environ["BREVO_API_KEY"]}
DEFAULT_FROM_EMAIL = f"Auth Service <{os.environ['DJANGO_DEFAULT_FROM_EMAIL']}>"

# File statis dilayani WhiteNoise, ditaruh tepat setelah SecurityMiddleware.
_SECURITY = "django.middleware.security.SecurityMiddleware"
_after_security = MIDDLEWARE.index(_SECURITY) + 1
MIDDLEWARE = [
    *MIDDLEWARE[:_after_security],
    "whitenoise.middleware.WhiteNoiseMiddleware",
    *MIDDLEWARE[_after_security:],
]

STATIC_ROOT = BASE_DIR / "staticfiles"

STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedStaticFilesStorage"},
}

# Vercel mengakhiri HTTPS di proxy dan meneruskan permintaan lewat HTTP biasa
# dengan header X-Forwarded-Proto. Pengalihan ke HTTPS bisa dimatikan lewat
# environment variable bila perlu (dicek di T7.5).
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = os.environ.get("DJANGO_SECURE_SSL_REDIRECT", "True") == "True"
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
