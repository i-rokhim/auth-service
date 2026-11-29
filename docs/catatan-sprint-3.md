# Catatan Sprint 3: Akun, ganti password, dan reset password

## Yang selesai

- T3.1 Profil `GET` dan `PATCH /api/v1/auth/profile/` (#27)
- T3.2 Ganti password `POST /api/v1/auth/password/change/` (#28)
- T3.3 Semua refresh token dicabut setelah ganti password (#29)
- T3.4 Email development lewat console backend (#30)
- T3.5 Reset password langkah 1, minta tautan `POST /api/v1/auth/password/reset/request/` (#31)
- T3.6 Reset password langkah 2, atur password baru `POST /api/v1/auth/password/reset/confirm/` (#32)
- T3.7 Permission class `IsAdmin` di `users/permissions.py` (#33)
- T3.8 Tes: profil 14, permission 7, ganti password 12, reset password 28 (#34)
- T3.9 Halaman Profil terhubung ke API, ditambah halaman Ganti password, Lupa password, dan Atur password baru (#35)
- T3.10 Pengalihan ke Masuk setelah ganti password berhasil (#36)
- T3.11 Demo semua fitur akun, lalu catatan ini
- Di luar daftar tugas: `ruff format` untuk kode Sprint 0 sampai 2 (#26), dikerjakan sebelum T3.1 supaya pull request T3.1 hanya berisi kode profil
- Hasil akhir: 104 tes otomatis lulus (43 dari Sprint 2 ditambah 61 baru), `ruff check` dan `ruff format --check` bersih

## Demo

Satu kali jalan penuh di browser dengan akun baru `demo3@example.com`: Daftar, Masuk, halaman Profil, ubah nama dari `Demo Tiga` menjadi `Demo Tiga Baru` (tulisan hijau muncul), Ganti password, lalu pindah ke Masuk dengan tulisan hijau "Password berhasil diganti". Login dengan password baru berhasil, lalu Keluar. Sesudah Keluar, `Object.keys(localStorage)` menghasilkan `[]`, dan konsol browser menampilkan "No errors". Berikutnya Lupa password: email tercetak di terminal server, tautannya dibuka, password diatur ulang, dan login dengan password hasil reset berhasil.

Di database, akun demo punya 3 token yang diterbitkan, 2 di antaranya dicabut (satu saat ganti password, satu saat Keluar), dan 1 masih berlaku. Akun demo lalu dihapus beserta 3 token dan 2 catatan pencabutannya.

## Yang saya pelajari

- Token reset password dibuat oleh Django (`default_token_generator`) dari hash password, waktu login terakhir, dan cap waktu. Token tidak disimpan di database. Karena hash password ikut dihitung, token otomatis tidak berlaku begitu password berubah, jadi tautan hanya bisa dipakai sekali tanpa tabel tambahan. Masa berlaku 1 jam (`PASSWORD_RESET_TIMEOUT = 3600`), dan di tes kedaluwarsa dibuat dengan `override_settings(PASSWORD_RESET_TIMEOUT=-1)`.
- Endpoint minta tautan menjawab persis sama untuk email terdaftar dan tidak terdaftar, supaya orang tidak bisa menebak email mana yang punya akun. Tesnya membandingkan isi respons dan memeriksa bahwa `mail.outbox` kosong untuk email yang tidak terdaftar.
- Pada konfirmasi reset, tautan diperiksa lebih dulu daripada kekuatan password. Uid yang salah, uid user yang tidak ada, dan token yang salah memberi respons yang sama. `ValidationError` di dalam serializer membungkus pesan menjadi daftar, jadi untuk bentuk `{"detail": "..."}` saya memakai exception khusus `InvalidResetLink` (turunan `APIException`).
- Ganti password dan reset password sama-sama mencabut semua refresh token milik user lewat fungsi `revoke_all_refresh_tokens`, di dalam `transaction.atomic` bersama penyimpanan password. Access token yang sudah beredar tetap berlaku sampai habis (15 menit), dan ada tes yang mendokumentasikan hal itu.
- `ProfileSerializer` mewarisi `UserSerializer` dan hanya membuka `name`. Field `role` dan `email` yang dikirim di `PATCH` diabaikan, bukan ditolak. `PUT` ditolak 405 lewat `http_method_names`.
- `IsAdmin` membaca role dari database di setiap permintaan, bukan dari token. Tesnya membuktikan admin yang diturunkan langsung kehilangan akses walau tokennya masih berlaku. Belum login memberi 401, user biasa memberi 403.
- Console email backend mencetak email mentah di terminal server. Isinya memakai penyandian `quoted-printable`, jadi tautan yang disalin dari terminal berisi `=3D` dan sambungan baris `=`. Untuk pengujian saya membuat tautan langsung lewat `manage.py shell`. Test runner Django otomatis memakai backend memori, jadi email di tes tidak tercetak.
- Di frontend, pesan error server ditampilkan apa adanya lewat `Api.firstMessage`, pesan yang menyangkut satu kolom ditaruh di bawah kolomnya, dan pengecekan "ulangi password" hanya terjadi di browser. Semua teks pengguna dipasang dengan `textContent`. Setelah ganti password, sesi di browser dihapus dan pengguna dipindah ke `index.html?changed=1`.
- `ruff format` memakai kutip ganda secara bawaan. Kode Sprint 0 sampai 2 memakai kutip tunggal, jadi satu kali menjalankan `ruff format .` mengubah 24 file. Keputusannya: ikuti bawaan Ruff, dengan satu pull request terpisah (#26).
- Seluruh suite 104 tes memakan sekitar 276 detik, jauh lebih lama dari 43 tes di Sprint 2 (sekitar 90 detik), karena setiap tes yang membuat user menjalankan hashing password yang sengaja lambat.

## Temuan keamanan

- Login membedakan huruf besar dan kecil pada email, sedangkan permintaan reset password mencocokkan email tanpa membedakannya. Ketidakkonsistenan kecil dari Sprint 2. Pertimbangan untuk Sprint 4.
- Endpoint minta tautan reset belum dibatasi jumlah permintaannya. Seseorang bisa memakainya untuk membanjiri kotak masuk email orang lain. Pembatasan percobaan (respons 429) terjadwal di Sprint 4.
- Tautan reset memuat `uid` dan `token` di alamat halaman, jadi bisa tersimpan di riwayat browser atau log server. Mitigasi yang ada: tautan hanya berlaku 1 jam dan hanya sekali pakai.
- Access token lama tetap berlaku sampai 15 menit setelah ganti atau reset password. Ini keputusan 3.4 dan tidak diubah.
- Di development email hanya tercetak di terminal. Untuk production perlu SMTP sungguhan dan nilai `FRONTEND_URL` yang benar, dikerjakan di Fase 7.
- Temuan Sprint 2 yang masih berlaku: refresh token tersimpan sebagai teks asli di tabel `OutstandingToken`, dan token di frontend disimpan di `localStorage`.

## Kendala dan solusinya

- `ruff format .` memformat 25 file yang tidak berhubungan dengan T3.1, hanya karena beda gaya kutip dan baris baru. Solusinya mengamankan empat file T3.1 ke folder cadangan, membuat pull request format terpisah (#26), lalu mengembalikan kode T3.1 dari cadangan. Pelajarannya: periksa `git status` sebelum commit, dan jalankan `ruff format` pada folder yang dimaksud.
- `ruff check` melaporkan `F401` (import tidak terpakai) dan `I001` (urutan import) saat potongan kode belum lengkap tersimpan. Pelajarannya: `--fix` hanya aman untuk `I001`, dan `F401` menandakan ada perubahan yang belum tersimpan.
- Dua file baru (`urls.py` dan `views.py`) terbuat di folder `backend`, bukan di `authentication`, sehingga muncul 15 temuan `ruff`. Solusinya menghapus keduanya dan membuka file asli lewat Ctrl+P dengan membaca path-nya.
- Perintah dijalankan dari folder yang salah (`config\settings`), sehingga `manage.py` tidak ditemukan. Solusinya membaca ujung prompt sebelum menjalankan perintah.
- Baris lama `return { request };` di `api.js` tertinggal, sehingga `Api.firstMessage` tidak pernah diekspor dan halaman macet diam-diam. Setelah itu tanda `...` dari contoh ikut tertempel sebagai kode. Solusinya mengganti seluruh isi file. Pelajarannya: jangan menempel potongan yang berisi `...`, dan periksa dengan `Select-String`.
- Email `T31test@example.com` dengan huruf besar tidak bisa masuk, karena login membedakan huruf besar dan kecil. Isian otomatis Chrome juga mengisi kolom dengan akun lain.
- Windows Defender Firewall menampilkan peringatan untuk `http.server`. Solusinya menjalankannya dengan `--bind 127.0.0.1`.
- `git push` menggantung karena terminal VS Code memakai perantara kredensial GitHub dan meminta izin tambahan (Workflow) yang tidak dibutuhkan. Solusinya membatalkan izin itu dan menjalankan `Remove-Item Env:GIT_ASKPASS` di terminal tersebut.
- `git branch -d` memperingatkan "not yet merged" setelah squash merge. Solusinya memakai `-D` untuk branch yang pull request-nya sudah ter-merge.
- Kedua server mati semalam sehingga pengujian harus dimulai dengan menjalankannya lagi.

## Waktu nyata

Mulai Sprint 3, jam mulai dan jam selesai tiap tugas ditulis di deskripsi pull request (jam lokal).

| Tanggal | Tugas | Mulai | Selesai | Lama |
|---|---|---|---|---|
| 27 Nov | T3.1 | 12.47 | 14.25 | 98 menit, termasuk urusan format (#26) |
| 27 Nov | T3.2 | 14.31 | 14.50 | 19 menit |
| 27 Nov | T3.3 | 14.54 | 18.03 | 3 jam 9 menit, ada jeda |
| 27 Nov | T3.4 | 18.41 | 18.49 | 8 menit |
| 27 Nov | T3.5 | 18.54 | 19.28 | 34 menit |
| 27 sampai 28 Nov | T3.6 | 20.43 | 09.47 | jeda semalam |
| 28 Nov | T3.7 | 09.52 | 10.01 | 9 menit |
| 28 Nov | T3.8 | 10.12 | 10.40 | 28 menit |
| 28 Nov | T3.9 | 10.45 | 19.50 | ada jeda |
| 29 Nov | T3.10 | 08.15 | 09.41 | 86 menit |

Sepuluh tugas (T3.1 sampai T3.10) selesai dalam tiga hari kalender. Lama pada T3.3, T3.6, dan T3.9 tidak bisa dibaca sebagai lama pengerjaan, karena ada jeda di antara jam mulai dan jam selesainya. Waktu T3.11 dicatat di deskripsi pull request-nya sendiri.

## Yang masih ingin saya pahami

- Bagaimana mempercepat tes yang sekarang sekitar 276 detik?
  Jawaban sementara: pakai hasher password yang cepat khusus untuk tes. Belum saya coba, dan dibahas di T4.7.
- Apakah email sebaiknya dicocokkan tanpa membedakan huruf besar dan kecil di semua endpoint, termasuk login dan daftar?
  Jawaban sementara: sebaiknya konsisten. Belum diputuskan.
- Apakah `uid` dan `token` di alamat halaman reset cukup aman?
  Jawaban sementara: cukup untuk latihan karena tautan sekali pakai dan berlaku 1 jam. Perlu dipikirkan lagi saat Fase 7.

## Keputusan yang masih terbuka

- Visibilitas repository (public atau private).
- Mengganti email commit ke alamat noreply GitHub.
- Mencocokkan model `User` dengan ERD di 3.2.
- Nilai `FRONTEND_URL` dan pengaturan SMTP untuk production (Fase 7).
- Konsistensi huruf besar dan kecil pada email di semua endpoint.

Sudah diputuskan di sprint ini: gaya kutipan kode mengikuti bawaan Ruff, yaitu kutip ganda.