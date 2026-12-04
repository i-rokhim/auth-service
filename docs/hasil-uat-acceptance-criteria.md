# Hasil user acceptance test (T6.5)

Dijalankan 3 sampai 4 Desember 2026 di Chrome, dengan backend di `http://127.0.0.1:8000` dan frontend di `http://127.0.0.1:5173`. Akun uji: `uat6@example.com`. Acceptance criteria dari bagian 6 dokumen rencana (US-01 sampai US-08). Pemetaan kriteria ke tes otomatis ada di `docs/pemetaan-acceptance-criteria.md`.

Hasil dicatat apa adanya dari yang terlihat di layar atau terminal. Pesan yang tampil di antarmuka adalah pesan dari API, jadi berbahasa Inggris.

## Hasil per skenario

| No | Kriteria | Skenario | Hasil yang teramati | Status |
|---|---|---|---|---|
| 1 | US-01 | Daftar dengan nama, email, dan password yang ditempel | Kolom password tersamarkan, tempel berhasil, pendaftaran berhasil dan langsung masuk ke halaman Profil | Lulus |
| 2 | US-01 | Daftar ulang dengan email sama, hurufnya berbeda (`UAT6@Example.com`) | Ditolak, pesan merah `user with this email already exists.` di bawah kolom email, tidak ada akun ganda | Lulus (diulang, lihat catatan 1) |
| 3 | US-02 | Masuk dengan data benar | Halaman Profil menampilkan email, role `user`, dan nama | Lulus |
| 4 | US-02 | Masuk dengan password salah | `No active account found with the given credentials`, tetap di halaman Masuk | Lulus |
| 5 | US-02 | Masuk dengan akun yang dinonaktifkan | Pesan yang sama persis dengan skenario 4, tidak membocorkan bahwa akunnya nonaktif | Lulus |
| 6 | US-05 | Ubah nama, lalu muat ulang halaman (F5) | Tulisan hijau muncul, nama berubah dan tetap setelah F5 (tersimpan di server) | Lulus |
| 7 | US-06 | Ganti password lewat halaman Ganti password | Dipindah ke `index.html?changed=1` dengan tulisan hijau "Password berhasil diganti" | Lulus |
| 8 | US-06 | Masuk dengan password lama | Ditolak dengan pesan generik | Lulus |
| 9 | US-06 | Masuk dengan password baru | Berhasil, nama hasil skenario 6 tetap tersimpan | Lulus |
| 10 | US-04 | Klik Keluar, lalu `Object.keys(localStorage)` | Dibawa ke halaman Masuk, hasilnya `[]` | Lulus |
| 11 | US-03 dan US-04 | Lewat API: login, tukar refresh token, logout, tukar lagi | Refresh token valid menghasilkan access token baru, setelah logout token yang sama ditolak dengan 401 | Lulus |
| 12 | US-07 | Lupa password dengan email terdaftar | Email tercetak di terminal server berisi tautan dengan `uid` dan `token` | Lulus |
| 13 | US-07 | Atur password baru lewat tautan | Pesan hijau "Password berhasil diatur ulang" | Lulus (setelah satu penolakan, lihat catatan 2) |
| 14 | US-07 | Pakai tautan yang sama untuk kedua kali | Ditolak dengan `Invalid or expired reset link.`, password tidak berubah | Lulus |
| 15 | US-07 | Lupa password dengan email yang tidak terdaftar | Pesan umum yang sama, tidak ada email di terminal, respons `200` berukuran sama (68 byte) | Lulus (lihat catatan 3) |
| 16 | US-08 | Enam kali masuk dengan password salah dalam kurang dari semenit | Klik 1 sampai 5 pesan gagal generik, klik 6 `Request was throttled. Expected available in 42 seconds.` (429) | Lulus |

Ringkasan: 16 skenario, 16 lulus.

## Butir lain yang ikut terjawab

- **ASVS 6.2.6** (password disamarkan): terpenuhi di halaman Daftar dan Masuk (skenario 1 dan 3).
- **ASVS 6.2.7** (tempel diizinkan): terpenuhi, password ditempel di Daftar dan Masuk tanpa hambatan.
- **ASVS 7.4.4** (logout mudah ditemukan): terpenuhi, tombol Keluar terlihat di halaman Profil dan bekerja.
- **G3** (email development dicetak ke terminal): terjawab lewat skenario 12.

## Catatan

1. **Skenario 2** pertama kali tidak benar-benar menguji pendaftaran kedua. Setelah daftar di skenario 1 sesi masih aktif, sehingga halaman Daftar mengalihkan ke Profil dan formulir tidak pernah terkirim. Database dicek (hanya satu akun `uat6`), lalu skenario diulang setelah klik Keluar dan hasilnya lulus. Perilaku mengalihkan pengguna yang sudah masuk dianggap wajar.
2. **Skenario 13**: percobaan pertama ditolak dengan `Invalid or expired reset link.`. Pemeriksaan langsung di server menunjukkan pasangan `uid` dan token dari email masih valid, dan percobaan kedua dengan tautan yang dibersihkan berhasil. Penyebab penolakan pertama tidak terbukti. Dugaan terkuat: tautan yang disalin dari terminal masih memuat penyandian email (`=3D` dan sambungan baris `=`) atau ada karakter yang bergeser saat disalin. Email asli di production tidak melewati terminal, jadi masalah ini tidak diperkirakan terjadi di sana, tetapi tetap perlu dilihat lagi di T7.7 saat email Brevo diuji.
3. **Skenario 15**: kesamaan pesan antara email terdaftar dan tidak terdaftar dibuktikan dari respons `200` yang sama-sama 68 byte, ditambah pesan di skenario 15. Pesan browser pada skenario 12 tidak dicatat, jadi kedua pesan belum dibandingkan berdampingan. Tes otomatisnya membandingkan isi respons (`test_unregistered_email_gets_same_response_and_no_email`).
4. **Pesan berbahasa Inggris** di antarmuka berbahasa Indonesia (email sudah terdaftar, throttling, login gagal, tautan tidak valid). Sesuai keputusan pesan API berbahasa Inggris. Terjemahan di antarmuka belum diputuskan.
5. Akun `uat6@example.com` tetap ada di `db.sqlite3` setelah UAT. Password terakhirnya hasil skenario 13.

## Kriteria yang tidak dicoba di browser

Hanya tes otomatis yang menutup butir berikut (lihat `docs/pemetaan-acceptance-criteria.md`):

- US-01: format email yang salah, password lemah, dan password tidak muncul di respons.
- US-03: refresh token kedaluwarsa.
- US-05 dan US-06: akses tanpa token atau dengan token kedaluwarsa, dan akses data milik user lain.
- US-07: tautan reset yang kedaluwarsa (1 jam).
- G5 (spasi di awal dan akhir password dipangkas, ASVS 6.2.8) juga tidak diuji di browser. Perbaikannya dijadwalkan di T6.7.