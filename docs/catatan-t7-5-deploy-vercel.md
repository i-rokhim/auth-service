# Catatan T7.5: deploy backend dengan HTTPS

Dikerjakan 6 sampai 7 Desember 2026. Tugas T7.5 (Fase 7): men-deploy backend dengan HTTPS. Rencananya memakai Render, tetapi backend akhirnya berjalan di Vercel (paket Hobby). Jam mulai dan selesai tercatat di deskripsi pull request.

## Ringkasan

Backend berjalan di https://auth-service-auth21.vercel.app dan terhubung ke database Neon (branch production). HTTP dialihkan ke HTTPS. Frontend, CORS production, dan email production belum diatur, itu tugas T7.6 dan T7.7.

## Kenapa pindah dari Render ke Vercel

- Saat tombol Deploy web service diklik di Render, muncul jendela Add Card yang meminta data kartu untuk otorisasi sementara 1 USD, padahal paket yang dipilih Free ($0 per bulan).
- Saya tidak punya kartu debit atau kredit, jadi jalur Render dihentikan sebelum ada service yang dibuat. Akun Render sudah terdaftar tetapi kosong (tanpa service, tanpa tagihan).
- Alternatif yang dicek untuk backend tanpa kartu:
  - PythonAnywhere (gratis): Postgres hanya untuk akun berbayar dan akses internet keluar dibatasi daftar putih, jadi Neon kemungkinan tidak terjangkau.
  - Google Cloud Run: butuh akun penagihan.
  - Hugging Face Spaces: ada laporan komunitas bahwa CPU Basic gratis dan SDK Docker dibatasi untuk akun tanpa bayar, kabarnya belum jelas.
  - Vercel (Hobby): mendukung Django lewat serverless function, mendukung Python 3.14, dan pendaftaran tidak meminta kartu. Dipilih.
- Paket Hobby Vercel ditujukan untuk pemakaian pribadi non-komersial, yang sesuai dengan proyek belajar ini.

## Pengaturan yang dipakai di Vercel

- Repo i-rokhim/auth-service dihubungkan lewat GitHub App yang dibatasi ke satu repo (Only select repositories).
- Root Directory: backend. Application Preset: Django (terdeteksi otomatis lewat manage.py).
- Versi Python: file backend/.python-version berisi 3.14 (PR #56). Tanpa file ini Vercel memakai 3.12.
- Aplikasi ditemukan dari WSGI_APPLICATION = config.wsgi.application di base.py. Tidak ada vercel.json atau pyproject.toml.
- Environment variable (nilai rahasia hanya ada di dashboard Vercel):
  - DJANGO_SETTINGS_MODULE = config.settings.production (Production dan Preview), karena manage.py bawaannya config.settings.development.
  - DJANGO_SECRET_KEY: kunci acak baru, khusus Production. Kunci yang sempat tampil di tangkapan layar tidak dipakai.
  - DATABASE_URL: koneksi langsung ke Neon (Connection pooling mati, host tanpa -pooler, region ap-southeast-1), khusus Production.
  - DJANGO_ALLOWED_HOSTS = auth-service-auth21.vercel.app, khusus Production. Awalnya .vercel.app untuk deploy pertama, lalu dipersempit.
- DJANGO_CORS_ALLOWED_ORIGINS dan FRONTEND_URL belum diisi (T7.6).
- Migrasi untuk deploy berikutnya tetap dijalankan dari komputer sendiri dengan DATABASE_URL yang menunjuk ke Neon, seperti di T7.3. Vercel tidak punya shell, dan perintah migrate tidak ditaruh di perintah build supaya database production tidak berubah setiap deploy.
- Deploy pertama dibuat lewat Create Deployment dari cabang main (Deploy to Production), karena proyek sudah terbentuk saat environment variable pertama disimpan dan variabel lain belum ikut tersimpan.

## Vercel Authentication dimatikan

- Setelah deploy pertama, setiap panggilan dari luar browser yang sedang login ke Vercel dijawab 401 dengan pesan Protected by Vercel Authentication. Penyebabnya Standard Protection di Deployment Protection.
- Proteksi itu dimatikan (Require Log In dalam keadaan mati) karena API ini harus bisa dipanggil frontend dari internet. Perlindungan API ada di Django (JWT, throttling).
- Akibatnya deployment preview dan alamat deployment juga terbuka untuk umum. Risikonya kecil karena DJANGO_SECRET_KEY, DATABASE_URL, dan DJANGO_ALLOWED_HOSTS hanya diisi untuk Production.

## Hasil uji (7 Desember 2026)

- POST /api/v1/auth/login/ dengan akun yang tidak ada ke alamat produksi: 401 dengan pesan No active account found with the given credentials, dari Django. Ini membuktikan aplikasi hidup, memakai pengaturan production, dan menjangkau Neon.
- Permintaan http:// ke alamat produksi: 308 Permanent Redirect ke https:// (pengalihan dilakukan Vercel).
- Alamat deployment khusus (bukan alamat produksi) setelah DJANGO_ALLOWED_HOSTS dipersempit: Bad Request (400), sesuai harapan.
- Belum diuji: halaman /api/docs/, alur register dan login yang berhasil, dan email. Itu masuk T7.10 dan T7.7.

## Dampak ke tugas berikutnya

1. T7.6: alamat frontend dari Cloudflare Pages diisi ke DJANGO_CORS_ALLOWED_ORIGINS dan FRONTEND_URL di dashboard Vercel, lalu redeploy. Setiap perubahan environment variable butuh deployment baru dan verifikasi kode email.
2. T7.7: environment variable Brevo diisi di Vercel, bukan Render. Pengiriman lewat HTTPS API tetap sesuai.
3. T7.8: backend berjalan sebagai serverless function, jadi cache memori tidak dijamin bertahan antar permintaan dan jumlah instance tidak dikendalikan. Pilihan cache bersama dan NUM_PROXIES dipertimbangkan dengan fakta ini.
4. R9 (request pertama lambat): sekarang berlaku untuk Vercel dan Neon. Ukurannya dicatat di T7.10.
5. Batasan lain paket Hobby Vercel (durasi fungsi, jumlah koneksi database dari banyak instance) belum diperiksa satu per satu. Dicek di T7.8 dan T7.10.
6. Catatan T7.1 masih menyebut Render sebagai backend utama dan perlu dibaca bersama catatan ini.