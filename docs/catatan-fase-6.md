# Catatan Fase 6: Pengujian

## Yang selesai

- T6.1 Pemetaan acceptance criteria US-01 sampai US-08 ke tes yang sudah ada, `docs/pemetaan-acceptance-criteria.md` (#44)
- T6.2 Satu tes alur lengkap lewat API: daftar, masuk, profil, ubah nama, ganti password, sesi lama berakhir, masuk dengan password baru, refresh, keluar, refresh ditolak (#45)
- T6.3 Sembilan tes keamanan token: access token kedaluwarsa, token palsu, token tanpa tanda tangan, refresh token dipakai sebagai access token, dan akun yang dinonaktifkan setelah login (#46)
- T6.4 Checklist OWASP ASVS v5.0.0 untuk autentikasi, sesi, dan token mandiri, `docs/checklist-asvs-autentikasi-sesi.md` (#47)
- T6.5 User acceptance test di browser: 16 skenario, semuanya lulus, `docs/hasil-uat-acceptance-criteria.md` (#48)
- T6.6 Hasher password cepat khusus tes, dengan empat tes penjaga (#49)
- T6.7 Perbaikan celah G5 (spasi di awal dan akhir password dipangkas), dengan lima tes (#50)
- Di luar daftar tugas: catatan ini
- Gerbang Fase 6: cakupan kode di atas 80% (terakhir diukur 95% di T6.6) dan semua acceptance criteria teruji, lewat tes otomatis atau UAT di browser
- Hasil akhir: 176 tes otomatis lulus dalam sekitar 7 detik (157 dari Sprint 4, ditambah 1 di T6.2, 9 di T6.3, 4 di T6.6, dan 5 di T6.7), `ruff check` dan `ruff format --check` bersih (47 file)

## Demo

- UAT di Chrome dengan akun `uat6@example.com`, backend di `http://127.0.0.1:8000` dan frontend di `http://127.0.0.1:5173`. Skenario: daftar, email ganda ditolak (hurufnya berbeda), masuk, password salah, akun nonaktif, ubah nama (tetap setelah F5), ganti password (dialihkan ke Masuk dengan tulisan hijau), password lama ditolak, password baru berhasil, keluar (`Object.keys(localStorage)` menghasilkan `[]`), lupa password dengan email terdaftar (email tercetak di terminal), atur password lewat tautan, tautan dipakai dua kali ditolak, lupa password dengan email tidak terdaftar (jawaban sama, tanpa email), dan pembatasan percobaan login (klik ke-6 mendapat 429).
- Refresh token dan logout diuji lewat API dari PowerShell, karena token tidak tampil di halaman: refresh token valid menghasilkan access token baru, dan setelah logout token yang sama ditolak dengan 401.
- Pengukuran T6.6: 167 tes dalam 393 detik menjadi 171 tes dalam 8 detik tanpa coverage. Dengan coverage, 157 tes dalam 1109 detik menjadi 171 tes dalam 7,4 detik. Cakupan tetap 95%.
- T6.7 dibuktikan dengan menyimpan perbaikan sementara (`git stash`): pada kode lama 4 dari 5 tes baru gagal, pada kode baru semuanya lulus.

## Yang saya pelajari

- Pemetaan acceptance criteria ke tes cukup dari nama tes. Dari 19 butir, 17 sudah tercakup, jadi T6.2 dan T6.3 mengecil jauh dari estimasi. Status "tercakup" berasal dari nama tes, bukan dari membaca isinya.
- Tes keamanan token memakai pustaka JWT untuk membuat token palsu: ditandatangani kunci lain, dan tanpa tanda tangan (algoritma `none`). Keduanya ditolak dengan 401.
- Akun yang dinonaktifkan setelah login langsung kehilangan akses: access token lamanya ditolak, dan refresh token lamanya tidak bisa ditukar. Ini bukan cacat.
- ASVS 5.0.0 (Mei 2025) memakai bab V6 untuk autentikasi, V7 untuk sesi, dan V9 untuk token mandiri. Rujukan resmi ditulis dalam format `v5.0.0-6.2.8`. Targetnya Level 1, ditambah butir Level 2 yang relevan.
- Butir ASVS dinilai dengan bukti: nama tes, pengaturan di `base.py`, atau hasil perintah di `manage.py shell`. Butir yang buktinya belum ada ditandai "cek di T6.5", bukan ditebak.
- DRF `CharField` memangkas spasi di awal dan akhir secara bawaan (`trim_whitespace=True`). `LoginSerializer` dari simplejwt membuat kolom password sendiri, jadi perbaikan di `password_field()` saja tidak menjangkau login. Kolom login diganti terpisah, tanpa `max_length`, supaya password terlalu panjang tetap menjadi 401, bukan 400.
- Tes baru baru bermakna kalau terbukti gagal pada kode lama. `git stash` pada satu file menjadi cara cepat membuktikannya, asalkan `git stash pop` dijalankan sesudahnya.
- Hasher password di tes bisa dibuat 1 putaran lewat subclass `PBKDF2PasswordHasher` (`iterations = 1`). Hasher tidak aman bawaan Django (misalnya MD5) sudah dihapus mengikuti jadwal deprecation, jadi tidak bisa diandalkan di Django 6.1. Hasher cepat dipasang di `base.py` hanya saat `"test" in sys.argv`.
- Menjaga hasher cepat tidak bocor ke production dilakukan dengan memuat `base.py` lewat `runpy` dengan `sys.argv` palsu, lalu memeriksa bahwa `PASSWORD_HASHERS` hanya ada saat `manage.py test`.
- Sebagian besar waktu suite tes ternyata habis untuk hashing password yang sengaja lambat: 393 detik menjadi 8 detik setelah hasher diganti.
- Halaman Daftar mengalihkan pengguna yang masih login ke Profil. Pengujian email ganda di browser harus dimulai dengan Keluar.
- Pesan dari API tampil di antarmuka apa adanya, jadi berbahasa Inggris (email sudah terdaftar, throttling, login gagal, tautan tidak valid).

## Temuan keamanan

- **G5 diperbaiki (T6.7):** spasi di awal dan akhir password tidak dipangkas lagi (ASVS 6.2.8, Level 1). Akun yang password-nya diawali atau diakhiri spasi dan dibuat sebelum perbaikan tidak akan cocok lagi, karena hash-nya dibuat dari versi yang sudah dipangkas. Untuk database latihan ini risikonya kecil.
- **G6 belum diperbaiki:** halaman `/admin/` adalah jalur login kedua tanpa throttling dan tanpa dokumentasi (ASVS 6.3.1 dan 6.3.4). Dijadwalkan di T7.2.
- **G7:** access token tetap berlaku sampai 15 menit setelah logout. Keputusan 3.4 tetap, dan teruji.
- **G8:** tidak ada timeout tidak aktif karena refresh token tidak dirotasi. Dijadwalkan di Fase 9.
- **G9:** tidak ada daftar kata konteks dan tidak ada pemeriksaan password yang sudah bocor. Di luar versi 1.
- **G10:** token tidak memuat klaim audience. Ditinjau saat beberapa aplikasi memakai Auth Service (T8.3, Fase 9).
- **G11:** tautan reset berlaku 1 jam. Keputusan Sprint 3 tetap.
- Tes keamanan token tidak menemukan celah baru: token kedaluwarsa, token palsu, token tanpa tanda tangan, dan akun nonaktif semuanya ditolak.
- Hasher 1 putaran di production akan menjadi lubang keamanan. Empat tes penjaga memeriksa bahwa hasher itu hanya aktif saat `manage.py test`. Tetap diperiksa lagi saat settings production disiapkan di T7.2.
- Token GitHub yang dipakai untuk push disimpan hanya di variabel terminal selama pemeriksaan, lalu dihapus (`Remove-Variable`). Tokennya berlaku 7 hari dan hanya berizin `repo`.

## Kendala dan solusinya

- Skenario UAT 2 pertama kali tidak menguji pendaftaran kedua, karena sesi dari skenario 1 masih aktif dan halaman Daftar mengalihkan ke Profil. Solusinya memeriksa database (hanya satu akun `uat6`), lalu mengulang setelah klik Keluar.
- Server backend dan frontend mati saat UAT, karena terminalnya tertutup. Solusinya menyalakannya lagi dan memastikan Terminal 1 dan 2 tetap terbuka selama pengujian.
- Pada UAT 13, tautan reset ditolak sekali dengan `Invalid or expired reset link.`, padahal pemeriksaan di server menunjukkan token masih valid. Percobaan kedua dengan tautan yang dibersihkan berhasil. Penyebab penolakan pertama tidak terbukti. Dugaan terkuat: tautan yang disalin dari terminal masih memuat penyandian email (`=3D` dan sambungan baris `=`), atau ada karakter yang bergeser saat disalin.
- Akses langsung ke repositori OWASP ASVS di GitHub diblokir untuk pembacaan otomatis. Solusinya membaca teks persyaratan V9 dari berkas resmi OWASP, dan V6 serta V7 dari terjemahan Jepang ASVS 5.0 yang memuat nomor dan levelnya.
- `git push` ditolak dua kali dengan `Invalid username or token` memakai token baru. Token terbukti sah (40 karakter, berawalan `ghp_`, izin `repo`, milik `i-rokhim`), jadi penyebabnya ada di cara Git menerima password dari prompt. Solusinya mengirim token lewat header otentikasi hanya untuk satu perintah `git push`, tanpa menyimpannya di konfigurasi repository. Penyebab pasti di prompt tidak diketahui. Push T6.7 kembali berhasil lewat prompt biasa.
- Setelah tes hasher cepat lulus, prompt tampil tanpa `(.venv)`. Solusinya mengaktifkan venv dan memastikan versi Django-nya `6.1.3`.
- Pelajaran dari ketiganya: perintah dan hasil perlu dibaca utuh sebelum disimpulkan, dan token tidak pernah ditulis di prompt atau percakapan.

## Waktu nyata

Jam lokal, dicatat di deskripsi pull request.

| Tanggal | Tugas | Mulai | Selesai | Lama |
|---|---|---|---|---|
| 3 Des | T6.1 | 01.45 | 12.25 | rentang kalender, ada jeda |
| 3 Des | T6.2 | 12.39 | 16.10 | 3 jam 31 menit |
| 3 Des | T6.3 | 16.18 | 16.34 | 16 menit |
| 3 Des | T6.4 | 16.39 | 16.57 | 18 menit |
| 3 sampai 4 Des | T6.5 | 17.09 | 21.14 | rentang kalender, ada jeda semalam |
| 5 Des | T6.6 | 08.47 | 09.31 | 44 menit |
| 5 Des | T6.7 | 09.37 | 09.54 | 17 menit |

Estimasi di 4.1 untuk Fase 6 sekitar 14 jam. Lama pada T6.1 dan T6.5 tidak bisa dibaca sebagai lama pengerjaan, karena ada jeda di antara jam mulai dan jam selesainya. Waktu bersih tidak diukur. Waktu catatan ini dicatat di deskripsi pull request-nya sendiri (mulai 5 Des 13.36).

## Yang masih ingin saya pahami

- Apa penyebab penolakan pertama tautan reset di UAT 13?
  Jawaban sementara: kemungkinan penyandian email atau karakter yang bergeser saat disalin. Belum terbukti, dilihat lagi di T7.7 saat email Brevo diuji.
- Mengapa Git menolak token dari prompt tetapi menerimanya lewat header?
  Jawaban sementara: belum diketahui.
- Berapa cakupan kode sekarang, setelah T6.7?
  Jawaban sementara: terakhir terukur 95% di T6.6. Belum diukur ulang setelah T6.7, dan akan terlihat saat GitHub Actions berjalan di T7.4.
- Perlukah pesan API diterjemahkan di antarmuka?
  Jawaban sementara: belum diputuskan.

## Keputusan yang masih terbuka

- `/admin/` di production: dinonaktifkan atau dibatasi (G6, T7.2).
- Timeout tidak aktif dan rotasi refresh token (G8, Fase 9).
- Klaim audience di token (G10, T8.3 dan Fase 9).
- Cache bersama dan `NUM_PROXIES` untuk throttling di production (T7.8).
- Content Security Policy dan skrip tidak inline (T7.9).
- Nilai `FRONTEND_URL` dan `DJANGO_CORS_ALLOWED_ORIGINS` untuk production (T7.6).
- Bahasa pesan API di antarmuka.

Sudah diputuskan di fase ini: seluruh stack deployment memakai layanan gratis (Render, Neon, Cloudflare Pages, Brevo). Email production lewat Brevo HTTP API, karena Render paket gratis memblokir SMTP. Hasher cepat hanya aktif saat `manage.py test`. Password dipakai persis seperti yang diketik, tanpa pemangkasan spasi. Target checklist keamanan adalah ASVS Level 1, ditambah butir Level 2 yang relevan.