# Auth Service

Layanan login berbentuk API yang bisa dipakai ulang oleh banyak aplikasi. Dibangun dengan Python (Django dan Django REST Framework) dan JavaScript biasa untuk frontend.

## Status

Versi 1 sudah online dan teruji di server:

- Backend: https://auth-service-auth21.vercel.app (dokumentasi API di `/api/docs/`)
- Frontend: https://auth-service-afl.pages.dev

## Fitur

- Daftar akun, masuk, dan keluar.
- Profil pengguna dan ubah nama.
- Ganti password, dan reset password lewat tautan di email.
- Token JWT: access token berlaku 15 menit, refresh token berlaku 7 hari. Logout, ganti password, dan reset password mencabut refresh token.
- Pembatas laju per alamat IP: masuk 5 per menit, daftar 10 per jam, minta reset password 5 per jam.
- Dokumentasi API otomatis (OpenAPI dan Swagger).

## Teknologi

| Bagian | Yang dipakai |
|---|---|
| Backend | Python 3.14, Django 6.1, Django REST Framework 3.18, simplejwt, drf-spectacular |
| Database | Pengembangan: SQLite (`backend/db.sqlite3`). Production: PostgreSQL di Neon |
| Email | Pengembangan: dicetak di terminal. Production: API Brevo lewat django-anymail |
| Frontend | HTML dan JavaScript biasa di folder `frontend` |
| Hosting | Backend di Vercel, frontend di Cloudflare Pages |
| Kualitas | Tes bawaan Django (199 tes), coverage, ruff |

## Susunan folder

```
auth-service/
  backend/          proyek Django
    authentication/ daftar, masuk, logout, token, password
    users/          model pengguna dan profil
    config/         pengaturan (development dan production) dan URL
  frontend/         halaman HTML, folder js dan css, dan file _headers (CSP)
  docs/             dokumen desain, rencana, checklist keamanan, dan catatan
  .github/          pemeriksaan otomatis di GitHub
```

## Menjalankan di komputer sendiri (Windows, PowerShell)

Butuh Python 3.14 dan Git.

1. Ambil kode dan buat virtual environment:

```powershell
git clone https://github.com/i-rokhim/auth-service.git
cd auth-service
python -m venv backend\.venv
backend\.venv\Scripts\Activate.ps1
```

2. Pasang paket dan siapkan pengaturan:

```powershell
cd backend
python -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Buka `backend\.env`, lalu isi `DJANGO_SECRET_KEY` dengan kunci acak yang dicetak perintah terakhir. File `.env` tidak boleh di-commit.

3. Siapkan database dan jalankan backend (Terminal 1):

```powershell
python manage.py migrate
python manage.py runserver
```

Backend berjalan di http://localhost:8000. Dokumentasi API ada di http://localhost:8000/api/docs/.

4. Jalankan frontend (Terminal 2, folder `frontend`):

```powershell
cd frontend
python -m http.server 5173 --bind 127.0.0.1
```

Buka http://localhost:5173. Frontend memilih alamat backend dari nama host: `localhost` memakai backend lokal, selain itu memakai backend di Vercel. Saat pengembangan, email reset password tidak dikirim, tetapi dicetak di Terminal 1.

Pengembangan memakai `config.settings.development` secara bawaan. Halaman `/admin/` hanya aktif di mode ini. Untuk membuat akun admin lokal: `python manage.py createsuperuser`.

## Tes dan kualitas kode

Dari folder `backend`:

```powershell
python manage.py test
coverage run manage.py test
coverage report
```

Dari folder utama:

```powershell
ruff check .
ruff format --check .
```

Gaya kode Python memakai kutip ganda. GitHub menjalankan pemeriksaan yang sama pada setiap pull request.

## Endpoint

Semua alamat diawali `/api/v1/auth/`. Dokumentasi lengkap, contoh permintaan, dan contoh respons ada di `/api/docs/`.

| Metode | Alamat | Perlu token | Kode respons |
|---|---|---|---|
| POST | `register/` | Tidak | 201, 400, 429 |
| POST | `login/` | Tidak | 200, 401, 429 |
| POST | `token/refresh/` | Tidak | 200, 400, 401 |
| POST | `logout/` | Ya | 204, 400, 401 |
| POST | `password/change/` | Ya | 204, 400, 401 |
| POST | `password/reset/request/` | Tidak | 200, 400, 429 |
| POST | `password/reset/confirm/` | Tidak | 200, 400 |
| GET | `profile/` | Ya | 200, 401 |
| PATCH | `profile/` | Ya | 200, 400, 401 |

Token dikirim di header `Authorization: Bearer <access token>`.

## Variabel environment

Saat pengembangan, nilai dibaca dari `backend\.env`. Di production, nilai diisi di dashboard hosting, bukan di file.

| Variabel | Dipakai di | Keterangan |
|---|---|---|
| `DJANGO_SECRET_KEY` | Semua | Kunci acak. Wajib. Jangan dibagikan. |
| `DJANGO_DEBUG` | Pengembangan | `True` di lokal. |
| `DJANGO_SETTINGS_MODULE` | Production | Isi `config.settings.production`. |
| `DATABASE_URL` | Production | Alamat PostgreSQL (koneksi langsung, tanpa `-pooler`). Wajib. |
| `DJANGO_ALLOWED_HOSTS` | Production | Nama host backend, dipisah koma. |
| `DJANGO_CORS_ALLOWED_ORIGINS` | Production | Asal frontend yang boleh memanggil API (https, tanpa garis miring di akhir). |
| `DJANGO_FRONTEND_URL` | Production | Alamat frontend untuk tautan reset password. Wajib. |
| `BREVO_API_KEY` | Production | Kunci API Brevo, dibatasi hanya ke email transaksional. Wajib. |
| `DJANGO_DEFAULT_FROM_EMAIL` | Production | Alamat pengirim yang sudah Verified di Brevo. Wajib. |
| `DJANGO_SECURE_SSL_REDIRECT` | Production | Bawaannya `True`. |

Bila variabel yang wajib kosong, aplikasi production sengaja gagal start.

## Deploy

Ringkasan, detailnya ada di catatan di folder `docs/`:

- **Backend (Vercel):** Root Directory `backend`, preset Django, Python 3.14. Setiap merge ke `main` memicu deploy production. Variabel baru dibuat di dashboard lebih dulu, baru pull request yang membutuhkannya digabung.
- **Database (Neon):** migrasi dan tabel cache dibuat dari komputer sendiri (`python manage.py migrate` dan `python manage.py createcachetable`) dengan `DATABASE_URL` yang menunjuk ke Neon, karena Vercel tidak punya shell.
- **Frontend (Cloudflare Pages):** build output directory `frontend`, tanpa build command. File `frontend/_headers` memasang Content Security Policy.

## Dokumen

- `docs/Fase-3-desain.md` dan `docs/Fase-4-perencanaan.md`: desain dan rencana proyek.
- `docs/pemetaan-acceptance-criteria.md` dan `docs/hasil-uat-acceptance-criteria.md`: kriteria penerimaan dan hasil uji penerimaan.
- `docs/checklist-asvs-autentikasi-sesi.md`: checklist keamanan (OWASP ASVS).
- `docs/catatan-*.md`: catatan tiap sprint dan tugas, termasuk hosting, database, email, dan uji akhir.

## Keamanan

- Jangan commit `.env`, kunci API, atau connection string database.
- Pembatas laju memakai cache bersama di database, dan `NUM_PROXIES = 1` karena satu proxy (Vercel) berada di depan Django.
- Halaman `/admin/` dimatikan di production.