# Catatan T7.10: Uji akhir di server dan checklist keamanan

Dikerjakan 9 Desember 2026. Server yang diuji: backend di Vercel (https://auth-service-auth21.vercel.app), frontend di Cloudflare Pages (https://auth-service-afl.pages.dev), database Neon (branch production).

## Skenario inti yang sudah teruji di server

Teruji dari browser di T7.5 sampai T7.9, dan diulang sebagian di tugas ini:

- Pendaftaran akun, masuk, melihat profil, ubah nama, dan keluar.
- Lupa password: email dikirim lewat Brevo, masuk Kotak Masuk, tautan diterima pada percobaan pertama, password baru berlaku.
- Ganti password dari halaman Profil.
- CORS: asal frontend diizinkan, asal asing tidak (T7.6).
- Throttling login (T7.8): lima kali 401 lalu 429 dari satu IP, sedangkan IP lain (ponsel di data seluler) tetap dilayani.
- CSP (T7.9): header terbaca dari server dan keenam halaman frontend bekerja tanpa pemblokiran.

## Pengujian tambahan di T7.10

| Pengujian | Hasil |
|---|---|
| GET /admin/ dan /admin/login/ di production | 404 pada keduanya, jalur admin tidak ada |
| GET alamat yang tidak ada | 404 |
| Permintaan http:// ke backend | dialihkan 308 ke HTTPS |
| Refresh token sebelum logout | 200 |
| Logout | 204 |
| Refresh token yang sama sesudah logout | 401, token benar-benar dicabut di server |
| Jumlah akun di database production | 1 akun, 0 superuser, 0 staf |
| GET /api/schema/ dan /api/docs/ tanpa login | 200 keduanya |

Percobaan logout pertama dan kedua tidak dihitung: login gagal karena password yang diketik tidak cocok, sehingga tiga permintaan berikutnya hanya mengirim isi kosong. Setelah password diatur ulang lewat Lupa password, pengujian diulang dan lulus.

## Butir checklist ASVS yang disentuh

- 6.3.1 (kontrol terhadap brute force): throttling kini memakai cache bersama di database dan NUM_PROXIES = 1, dan teruji di server (T7.8). Sisa yang dicatat di checklist ("cache throttling per proses server") sudah teratasi.
- 6.3.2 (tidak ada akun bawaan): terpenuhi di server production. Database hanya berisi satu akun uji dan tidak ada superuser atau staf.
- 7.4.1 (sesi berakhir tidak bisa dipakai lagi): logout mencabut refresh token di server production. Access token tetap berlaku sampai 15 menit sesuai keputusan 3.4 (G7).

## Keputusan

- Dokumentasi API (/api/schema/ dan /api/docs/) dibiarkan terbuka untuk publik di versi 1. Daftar endpoint sudah bisa ditemukan dari kode frontend, dokumentasi tidak memuat data pengguna, dan Auth Service nanti dipakai beberapa aplikasi (T8.3). Bila ingin ditutup, cukup dinonaktifkan lewat pengaturan di production.py.

## Temuan untuk ditinjau

- Pendaftaran dengan email yang sudah terdaftar menjawab "user with this email already exists.", sehingga pihak luar bisa mengecek apakah sebuah email terdaftar. Lupa password sengaja memberi pesan yang sama untuk email terdaftar maupun tidak. Belum dicek apakah perbedaan ini sudah tercatat di checklist ASVS.
- Pesan galat dari server berbahasa Inggris, sedangkan antarmuka berbahasa Indonesia.

## Belum teruji

- Header keamanan selain Content-Security-Policy di frontend (Referrer-Policy, X-Content-Type-Options, X-Frame-Options, Permissions-Policy) belum dibaca satu per satu dari server.
- Pengiriman formulir Atur password baru dengan token asli belum diulang di bawah CSP.