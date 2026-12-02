# Catatan Sprint 4: Penguatan

## Yang selesai

- T4.1 Throttling DRF untuk login, registrasi, dan reset password langkah 1, respons 429 (#38)
- T4.2 Penyesuaian angka throttling dan umur token setelah dicoba (tanpa pull request, keputusan dicatat di dokumen)
- T4.3 Validasi input: format email, panjang name, dan pesan error yang konsisten (#39)
- T4.4 CORS production lewat environment variable `DJANGO_CORS_ALLOWED_ORIGINS` (#40)
- T4.5 Dokumentasi Swagger dengan drf-spectacular, semua endpoint tampil dengan contoh (#41)
- T4.6 Tinjauan risiko XSS di frontend dan keputusan refresh token di body respons (tanpa kode, keputusan dicatat di dokumen)
- T4.7 Tes throttling (9), CORS (14), dan manager user (9), ditambah `coverage==7.18.0` di `requirements-dev.txt` (#42)
- T4.8 Demo penguatan, lalu catatan ini
- Hasil akhir: 157 tes otomatis lulus (104 dari Sprint 3, 21 baru di T4.1 sampai T4.6, 32 baru di T4.7), cakupan kode 95% (sebelumnya 91%), `ruff check` dan `ruff format --check` bersih

## Demo

Empat demo dijalankan dengan akun uji `t31test@example.com`, backend di `http://127.0.0.1:8000` dan frontend di `http://127.0.0.1:5173`.

- Throttling: di halaman Masuk dengan password yang sengaja salah, klik Masuk 6 kali dalam kurang dari semenit. Klik ke-1 sampai ke-5 memberi pesan gagal yang generik. Klik ke-6 memberi respons 429 dengan pesan "Request was throttled. Expected available in 19 seconds."
- Swagger: `http://localhost:8000/api/docs/` menampilkan endpoint dengan deskripsi berbahasa Indonesia. Endpoint login memuat umur token (15 menit dan 7 hari), batas 5 permintaan per menit per alamat IP, dan contoh permintaan berisi email dan password.
- CORS: permintaan preflight (`OPTIONS`) ke `/api/v1/auth/login/` dari asal `http://127.0.0.1:5173` mendapat header `Access-Control-Allow-Origin` berisi asal itu. Dari asal `http://evil.example.com` header tersebut tidak ada sama sekali.
- XSS: nama profil diubah menjadi `<img src=x onerror=alert(1)>`. Teks itu tampil apa adanya di baris Nama dan di kolom Ubah nama. Tidak ada kotak alert dan tidak ada gambar rusak.

## Yang saya pelajari

- `normalize_email` bawaan Django hanya menurunkan huruf besar di bagian domain. Penyimpanan email huruf kecil seluruhnya dikerjakan oleh `User.save()`. Karena itu tes email unik tanpa membedakan huruf memakai `BUDI@example.com` melawan `budi@example.com`, dan keduanya bertabrakan sebagai satu akun.
- Manager user punya dua jalur yang perlu dites: `create_user` (email wajib, password disimpan sebagai hash, password kosong menjadi tidak bisa dipakai) dan `create_superuser` (otomatis `is_staff`, `is_superuser`, dan role `admin`, serta menolak nilai yang bertentangan).
- Angka cakupan memandu tes mana yang perlu ditulis. `config/settings/production.py` naik dari 0% ke 100% dan `users/managers.py` dari 55% ke 100%. `users/admin.py` (65%) sengaja tidak dikejar.
- Perintah cakupan memakai `--omit` untuk membuang migrasi, tes, `.venv`, `manage.py`, `wsgi.py`, dan `asgi.py`, supaya angkanya mengukur kode aplikasi saja.
- Batas throttling per alamat IP: login 5 per menit, registrasi 10 per jam, reset password langkah 1 5 per jam. Penanda `TESTING` melonggarkan batas itu saat tes berjalan.
- Access token berumur 15 menit dan refresh token 7 hari. Refresh token tetap di body respons dan di `localStorage` untuk versi 1, dan rotasi refresh tidak diaktifkan.
- Pesan API berbahasa Inggris dan teks antarmuka berbahasa Indonesia, jadi pesan throttling bawaan DRF tampil dalam bahasa Inggris di halaman yang teksnya Indonesia.

## Temuan keamanan

- Tinjauan XSS (T4.6) lulus: data pengguna dipasang dengan `textContent`, dan nama berisi tag tampil sebagai teks (dikonfirmasi lagi di demo).
- Token masih di `localStorage` dan refresh token tidak dirotasi. Cookie httpOnly dan rotasi refresh token ditinjau di Fase 9.
- Cache throttling di development hanya berlaku per proses server. Untuk production perlu cache bersama dan pengaturan `NUM_PROXIES` supaya alamat IP yang dihitung benar (Fase 7).
- Content Security Policy menuntut skrip tidak ditulis inline di halaman. Perlu dikerjakan di Fase 7.
- `FRONTEND_URL` dan `DJANGO_CORS_ALLOWED_ORIGINS` perlu diisi nilai production (Fase 7).
- Temuan Sprint 3 yang kini ditangani: permintaan tautan reset password sudah dibatasi jumlahnya (T4.1).
- Pesan throttling berbahasa Inggris tampil di antarmuka berbahasa Indonesia. Pesannya benar, hanya tidak seragam bahasanya.

## Kendala dan solusinya

- Saat menjalankan `python manage.py test users.tests.test_managers`, muncul `ModuleNotFoundError: No module named 'users.tests.test_managers'`. Ternyata `test_managers.py` tidak pernah tersimpan. Solusinya memeriksa folder dengan `Get-ChildItem users\tests`, mencari ke seluruh repo, lalu membuat ulang file itu dari awal. Pelajarannya: setelah membuat file, pastikan tab-nya tidak bertanda titik putih dan file muncul di `Get-ChildItem`.
- `ruff format users\tests\test_managers.py` gagal dengan "The system cannot find the path specified" karena terminal sedang berada di `backend\users\tests`. Solusinya `cd C:\projects\auth-service\backend`. Pelajarannya: baca ujung prompt sebelum menjalankan perintah dengan path relatif.
- Seperti biasa, `ruff format` menambah baris baru di akhir file yang ditempel (`1 file reformatted` pada percobaan pertama, `1 file left unchanged` pada kedua).
- Seluruh suite 157 tes dengan coverage memakan 1109 detik (sekitar 18,5 menit), jauh lebih lama dari 276 detik untuk 104 tes di Sprint 3. Belum ada perbaikan. Lihat bagian "Yang masih ingin saya pahami".

## Waktu nyata

Jam lokal, dicatat di deskripsi pull request (mulai Sprint 3).

| Tanggal | Tugas | Mulai | Selesai | Lama |
|---|---|---|---|---|
| 29 Nov | T4.1 | 14.38 | 19.39 | 5 jam 1 menit |
| 29 sampai 30 Nov | T4.2 | 19.52 | 00.00 | 4 jam 8 menit |
| 30 Nov | T4.3 | 00.00 | 07.11 | 7 jam 11 menit |
| 30 Nov | T4.4 | 07.17 | 16.16 | 8 jam 59 menit |
| 30 Nov sampai 1 Des | T4.5 | 16.24 | 16.42 | ada jeda |
| 1 sampai 2 Des | T4.6 | 16.53 | 07.57 | ada jeda semalam |
| 2 Des | T4.7 | 07.57 | 18.34 | 10 jam 37 menit, rentang kalender |

Waktu T4.8 dicatat di deskripsi pull request-nya sendiri (mulai 2 Des 18.42). Lama pada T4.2 sampai T4.7 adalah rentang jam di dinding, bukan jam kerja bersih, karena ada jeda dan satu kali menjalankan suite penuh selama sekitar 18,5 menit di T4.7.

## Yang masih ingin saya pahami

- Bagaimana mempercepat suite tes yang kini sekitar 18,5 menit dengan coverage?
  Jawaban sementara: pakai hasher password yang cepat khusus untuk tes. Belum saya coba.
- Bagaimana menyiapkan cache bersama dan `NUM_PROXIES` untuk throttling di production?
  Jawaban sementara: dikerjakan di Fase 7.
- Kapan cookie httpOnly dan rotasi refresh token layak menggantikan `localStorage`?
  Jawaban sementara: ditinjau di Fase 9.
- Perlukah pesan throttling diterjemahkan ke bahasa Indonesia di antarmuka?
  Jawaban sementara: belum diputuskan.

## Keputusan yang masih terbuka

- Cache bersama dan `NUM_PROXIES` untuk throttling di production (Fase 7).
- Content Security Policy dan skrip tidak inline (Fase 7).
- Nilai `FRONTEND_URL` dan `DJANGO_CORS_ALLOWED_ORIGINS` untuk production (Fase 7).
- Cookie httpOnly dan rotasi refresh token (Fase 9).
- Bahasa pesan throttling di antarmuka.

Sudah diputuskan di sprint ini: batas throttling login 5 per menit, registrasi 10 per jam, dan reset password langkah 1 5 per jam; access token 15 menit dan refresh 7 hari; email disimpan huruf kecil dan password maksimal 128 karakter; pesan API berbahasa Inggris dan teks antarmuka berbahasa Indonesia; CORS production dari environment variable; refresh token tetap di body dan `localStorage` untuk versi 1.