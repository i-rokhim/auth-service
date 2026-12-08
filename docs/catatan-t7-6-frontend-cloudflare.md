# Catatan T7.6: frontend di Cloudflare Pages, CORS dan FRONTEND_URL production

Dikerjakan 7 sampai 8 Desember 2026. Tugas T7.6 (Fase 7): men-deploy frontend ke Cloudflare Pages, lalu mengisi CORS dan FRONTEND_URL production. Jam mulai dan selesai tercatat di deskripsi pull request.

## Ringkasan

Frontend berjalan di https://auth-service-afl.pages.dev dan berhasil memanggil backend di https://auth-service-auth21.vercel.app. Backend mengizinkan asal frontend itu (CORS) dan memakainya untuk tautan di email reset password. Email production (Brevo) belum diatur, itu T7.7.

## Cloudflare Pages

- Akun Cloudflare dibuat lewat login GitHub (i-rokhim). Tidak diminta kartu atau data pembayaran.
- Panel Cloudflare sekarang menawarkan jalur baru (Workers dengan file statis) dan tautan kecil Continue to Pages untuk alur lama. Yang dipakai alur Pages, karena paling sederhana untuk HTML biasa dan sesuai catatan T7.1 dan rencana _headers di T7.9. Jalur Workers biasanya membutuhkan file konfigurasi tambahan di repo.
- GitHub App Cloudflare dibatasi ke satu repo (Only select repositories: auth-service).
- Pengaturan proyek: nama auth-service, production branch main, Framework preset None, Build command kosong, Build output directory frontend. Tidak ada environment variable di Cloudflare.
- Alamat situs auth-service-afl.pages.dev (Cloudflare menambahkan akhiran -afl karena nama polos sudah dipakai).

## Alamat backend di frontend (PR #58)

- Sebelumnya frontend/js/api.js selalu memakai http://localhost:8000/api/v1, sehingga frontend di internet tidak bisa menjangkau backend.
- Sekarang alamat dipilih dari hostname halaman: localhost atau 127.0.0.1 memakai http://localhost:8000/api/v1, selain itu memakai https://auth-service-auth21.vercel.app/api/v1. Pengujian lokal (server di port 5173) tidak berubah.
- Alamat backend ditulis langsung di kode karena frontend tidak punya langkah build untuk menyuntik variabel.

## CORS dan FRONTEND_URL di backend (PR #59 dan dashboard Vercel)

- DJANGO_CORS_ALLOWED_ORIGINS di Vercel diisi https://auth-service-afl.pages.dev (https, tanpa garis miring di akhir), jenis Config, khusus Production. Kode CORS sudah ada sejak tugas sebelumnya, jadi tidak ada perubahan kode untuk bagian ini.
- FRONTEND_URL di base.py bernilai tetap http://localhost:5173 dan dipakai authentication/serializers.py untuk membuat tautan reset password di email. Mengisi variabel di dashboard saja tidak berefek, jadi production.py diubah supaya membaca DJANGO_FRONTEND_URL (PR #59).
- DJANGO_FRONTEND_URL wajib ada: bila tidak ada, aplikasi gagal start (KeyError), supaya tautan email tidak diam-diam mengarah ke localhost. Garis miring di akhir alamat dibuang dengan rstrip, karena kode email menambahkan /reset-password.html sesudahnya.
- Urutan kerja: variabel dibuat di Vercel lebih dulu, baru PR digabung. Bila digabung lebih dulu, deploy production otomatis gagal karena variabelnya belum ada.
- Dua file tes (config/test_production_settings.py dan authentication/tests/test_cors.py) ikut diperbarui karena memuat production.py dengan environment variable palsu. Sebelum diperbarui 16 tes gagal dengan KeyError. Ditambah dua tes baru untuk DJANGO_FRONTEND_URL. Total tes sekarang 192.
- Nilai variabel yang bukan rahasia (alamat frontend) memakai jenis Config supaya bisa dibaca lagi di dashboard saat memeriksa masalah CORS. Rahasia tetap Secret.

## Pengaturan Vercel yang ikut diuji

- Ignored Build Step diatur Only build production (T7.5). Setelah PR #58 dan #59 tidak ada build preview baru yang gagal. Satu-satunya build preview yang gagal adalah milik PR #57, sebelum pengaturan diubah.

## Hasil uji (8 Desember 2026)

- Build production setelah merge PR #59: Ready (20 detik).
- Permintaan preflight OPTIONS ke /api/v1/auth/login/ dengan Origin https://auth-service-afl.pages.dev: 200 dengan header Access-Control-Allow-Origin berisi alamat itu. Dengan Origin asing (https://jahat.example.com): 200 tanpa header Access-Control-Allow-Origin.
- Dari browser, halaman login di https://auth-service-afl.pages.dev dengan akun yang tidak ada: tampil pesan No active account found with the given credentials dari Django. Ini membuktikan frontend memilih alamat backend yang benar, CORS menerima situs, dan backend menjangkau database. Tidak ada data yang dibuat di database production.
- Belum diuji: pendaftaran dan login yang berhasil, halaman profil, ganti password, dan email reset password. Itu masuk T7.7 dan T7.10.

## Dampak ke tugas berikutnya

1. T7.7: tautan di email reset password sekarang dibentuk dari DJANGO_FRONTEND_URL, jadi alamatnya sudah mengarah ke Cloudflare Pages. Variabel Brevo diisi di Vercel.
2. T7.9: header keamanan frontend lewat file _headers (maksimal 100 aturan). CSP harus mengizinkan koneksi ke https://auth-service-auth21.vercel.app (connect-src), karena frontend memanggil backend di alamat berbeda. File _headers ditaruh di folder frontend.
3. T7.10: pengujian akhir dari browser memakai alamat https://auth-service-afl.pages.dev. Permintaan pertama setelah lama diam bisa lambat karena Vercel dan Neon sama-sama bangun dari tidur (risiko R9).
4. Cloudflare Pages memulai build setiap ada commit ke main, termasuk commit yang hanya mengubah backend atau dokumen. Batas paket gratis 500 build per bulan (catatan T7.1) jauh di atas kebutuhan, tetapi dipantau.
5. Sisa kecil: komentar di backend/config/settings/production.py masih menyebut Render (soal shell dan proxy). Belum diubah supaya PR tetap kecil, dirapikan di PR lain.