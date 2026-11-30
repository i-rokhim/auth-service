import os

from .base import *

DEBUG = False
SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
ALLOWED_HOSTS = [h for h in os.environ.get("DJANGO_ALLOWED_HOSTS", "").split(",") if h]

# Asal frontend yang boleh memanggil API, dipisah koma. Setiap asal memakai
# https dan tanpa garis miring di akhir, misalnya https://app.contoh.pages.dev.
# Kosong berarti tidak ada asal lain yang diizinkan.
CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get("DJANGO_CORS_ALLOWED_ORIGINS", "").split(",")
    if origin.strip()
]
