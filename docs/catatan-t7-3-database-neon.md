# Catatan T7.3: database PostgreSQL di Neon

Dikerjakan 6 Desember 2026. Tugas T7.3 (Fase 7): membuat database di Neon dan menjalankan migrasi. Batasan paket Free ada di `docs/catatan-t7-1-paket-gratis.md`.

## Hasil

| Hal | Nilai |
| --- | --- |
| Proyek | `auth-service` |
| Paket | Free |
| Region | AWS Asia Pacific 1 (Singapore), `aws-ap-southeast-1` |
| Versi PostgreSQL | 18.7 |
| Branch | `production` (satu-satunya, bawaan) |
| Layanan tambahan | Tidak ada. Better Auth, Object storage, Functions, AI Gateway, dan Realtime tidak dipakai. |
| Migrasi | 31 migrasi terpasang tanpa error: contenttypes, auth, users, admin, sessions, token_blacklist |
| Tabel | 12 tabel, termasuk `users`, `token_blacklist_outstandingtoken`, `token_blacklist_blacklistedtoken`, `django_migrations`, dan `django_session` |
| Isi data | Kosong: belum ada pengguna |

## Keputusan

- Region Singapore dipilih karena terdekat dari Balikpapan. Region proyek Neon tidak bisa diubah setelah proyek dibuat. Service Render di T7.5 dibuat di Singapore juga supaya keduanya sewilayah.
- Connection string yang dipakai adalah koneksi langsung (Connection pooling dimatikan, host tanpa `-pooler`). Django menyimpan koneksi terbuka (`conn_max_age=600`) dan lalu lintas proyek ini kecil, jadi pooler tidak diperlukan.
- Connection string memuat password database. Ia hanya disimpan di dashboard Render sebagai environment variable `DATABASE_URL` (T7.5). Ia tidak ditulis di repositori, di deskripsi pull request, atau di catatan ini.
- Tidak ada superuser di database production. `/admin/` dimatikan di production (T7.2), jadi superuser tidak diperlukan.
- Migrasi dijalankan dari komputer sendiri karena Render gratis tidak punya shell dan tidak bisa menjalankan one-off job (lihat catatan T7.1). Cara untuk deploy berikutnya diputuskan di T7.5.

## Cara menjalankan migrasi ke Neon dari komputer sendiri

Variabel di bawah hanya hidup di jendela terminal itu dan hilang saat terminalnya ditutup. Connection string tidak ditulis di perintah, supaya tidak masuk riwayat terminal.

1. Buka terminal di folder `backend` dengan virtual environment aktif (ujung prompt menampilkan `(.venv)`).
2. Di terminal, tempel perintah di bawah ini tetapi jangan tekan Enter dulu:

   ```powershell
   $env:DATABASE_URL = (Get-Clipboard).Trim(); ([uri]$env:DATABASE_URL).Host
   ```

3. Di dashboard Neon, klik Connect, pastikan branch `production` dan Connection pooling mati, lalu salin connection string. Jangan menyalin apa pun lagi sesudahnya.
4. Kembali ke terminal dan tekan Enter. Hasil yang benar: satu nama host yang memuat `ap-southeast-1` dan tidak memuat `-pooler`.
5. Pasang pengaturan production sementara, lalu jalankan migrasi:

   ```powershell
   $env:DJANGO_SETTINGS_MODULE = "config.settings.production"; $env:DJANGO_SECRET_KEY = "kunci-sementara-hanya-untuk-migrasi"
   python manage.py migrate
   ```

6. Hapus variabel dari terminal supaya perintah berikutnya, terutama `python manage.py test`, tidak memakai database Neon:

   ```powershell
   Remove-Item Env:DATABASE_URL, Env:DJANGO_SETTINGS_MODULE, Env:DJANGO_SECRET_KEY
   ```

7. Ganti isi clipboard (misalnya dengan menyalin perintah lain) supaya connection string tidak tertinggal di sana.

## Catatan

- Compute Neon tidur setelah 5 menit tanpa aktivitas, jadi perintah pertama setelah lama diam bisa butuh beberapa detik.
- Bila password database bocor atau perlu diganti, ganti lewat dashboard Neon (reset password role), lalu perbarui `DATABASE_URL` di dashboard Render.