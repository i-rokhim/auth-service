# Checklist OWASP ASVS: autentikasi dan sesi (T6.4)

Dibuat 3 Desember 2026, diperbarui 5 Desember 2026 untuk celah G6 (T7.2). Standar: OWASP ASVS v5.0.0 (Mei 2025), bab V6 Autentikasi, V7 Manajemen Sesi, dan V9 Token Mandiri (JWT). Target: Level 1, ditambah butir Level 2 yang relevan. Butir Level 3 tidak dinilai.

Teks persyaratan V9 dibaca dari repositori resmi OWASP. Teks V6 dan V7 dibaca dari terjemahan Jepang ASVS 5.0 yang memuat nomor dan levelnya, lalu ditulis ulang di sini dalam bahasa Indonesia. Rujukan resmi memakai format `v5.0.0-bab.bagian.butir`. Di tabel nomor ditulis tanpa awalan itu supaya ringkas.

Bukti: 167 tes otomatis di `main` (commit 63071f3), `config/settings/base.py`, `config/urls.py`, `authentication/serializers.py`, dan `users/models.py`.

Status: **Terpenuhi**, **Sebagian**, **Belum**, **Celah** (ada kekurangan nyata), **Tidak berlaku**, dan **Cek di T6.5** (bagian frontend, diperiksa di browser).

## Ringkasan

- Level 1: 23 butir. 16 terpenuhi, 3 sebagian, 1 celah (G5), 2 dicek di T6.5, 1 tidak berlaku.
- Level 2: 24 butir yang relevan. 8 terpenuhi, 5 sebagian, 6 belum, tidak ada celah, 1 dicek di T6.5, 4 tidak berlaku.
- Celah yang diperbaiki segera: G5 di T6.7 dan G6 di T7.2. Sisanya dijadwalkan atau menjadi keputusan yang dicatat (lihat "Celah dan tindak lanjut").

## Level 1

| Butir | Persyaratan (ringkas) | Status | Bukti |
|---|---|---|---|
| 6.1.1 | Pembatasan percobaan dan perlindungan serangan otomatis didokumentasikan | Terpenuhi | Batas login 5 per menit, registrasi 10 per jam, reset password 5 per jam per IP tertulis di deskripsi Swagger dan catatan Sprint 4. Tidak ada penguncian akun, jadi tidak ada risiko penguncian berbahaya. |
| 6.2.1 | Password minimal 8 karakter | Terpenuhi | `MinimumLengthValidator` (bawaan 8 karakter), `test_too_short_password_is_rejected`. Panjang 15 hanya anjuran ASVS dan belum diterapkan. |
| 6.2.2 | Pengguna bisa mengubah password | Terpenuhi | `test_change_password_succeeds` |
| 6.2.3 | Ganti password butuh password lama dan baru | Terpenuhi | `test_wrong_old_password_is_rejected`, `test_missing_fields_are_rejected` |
| 6.2.4 | Password dicocokkan dengan daftar password umum | Terpenuhi | `CommonPasswordValidator`, `test_common_password_is_rejected`. Jumlah entri daftar bawaan Django belum dihitung, jadi cakupan 3000 teratas belum dibuktikan satu per satu. |
| 6.2.5 | Tanpa aturan komposisi huruf besar, angka, atau simbol | Terpenuhi | Validator di `base.py` tidak memuat aturan komposisi. `NumericPasswordValidator` hanya menolak password yang seluruhnya angka. |
| 6.2.6 | Kolom password disamarkan, boleh ditampilkan sementara | Cek di T6.5 | Bagian frontend. |
| 6.2.7 | Tempel dan pengelola password diizinkan | Cek di T6.5 | Bagian frontend. |
| 6.2.8 | Password diverifikasi persis seperti yang diketik | Celah (G5) | `password_field()` tidak mematikan `trim_whitespace`, dan nilainya `True` (dibuktikan lewat `manage.py shell`), jadi spasi di awal dan akhir dipangkas. |
| 6.3.1 | Kontrol terhadap credential stuffing dan brute force berjalan sesuai dokumen | Sebagian | Throttling tiga endpoint teruji (`test_login_is_throttled_after_the_limit`, `test_register_is_throttled_after_the_limit`, `test_password_reset_request_is_throttled_after_the_limit`). Di production halaman login `/admin/` dinonaktifkan (`test_admin_is_gone_when_disabled`), jadi hanya jalur API yang ada. Sisanya: cache throttling per proses server (cache bersama dan NUM_PROXIES di Fase 7). |
| 6.3.2 | Tidak ada akun bawaan | Terpenuhi | Kode tidak membawa akun bawaan, superuser dibuat manual. Dicek lagi di T7.10 untuk server production. |
| 6.4.1 | Kode aktivasi buatan sistem acak dan cepat kedaluwarsa | Terpenuhi | Tautan reset dibuat generator token Django, berlaku 1 jam, dan sekali pakai: `test_link_lifetime_is_one_hour`, `test_expired_link_is_rejected`, `test_same_link_cannot_be_used_twice`. Tidak ada password awal buatan sistem. |
| 6.4.2 | Tanpa petunjuk password atau pertanyaan rahasia | Terpenuhi | Model `User` tidak punya kolom seperti itu. |
| 7.2.1 | Semua token divalidasi oleh backend tepercaya | Terpenuhi | `JWTAuthentication` di `REST_FRAMEWORK`, `ForgedTokenTests`. |
| 7.2.2 | Token dibuat dinamis, bukan API key statis | Terpenuhi | simplejwt, umur access 15 menit dan refresh 7 hari. |
| 7.2.3 | Reference token acak minimal 128 bit | Tidak berlaku | Token kita adalah JWT mandiri, bukan reference token. Keamanannya dinilai lewat V9. |
| 7.2.4 | Token baru saat autentikasi, token saat ini diakhiri | Sebagian | Login selalu menerbitkan pasangan token baru (`test_login_returns_tokens_and_user`). Token dari login sebelumnya tidak dicabut (perilaku multi-perangkat, terlihat di `test_change_revokes_all_refresh_tokens` yang memakai dua token milik satu user). |
| 7.4.1 | Sesi yang berakhir tidak bisa dipakai lagi | Sebagian (G7) | Logout memasukkan refresh token ke blacklist (`test_logout_blacklists_refresh_token`, `test_revoked_token_cannot_be_refreshed`). Access token tetap berlaku sampai 15 menit (`test_current_access_token_stays_valid_until_it_expires`), sesuai keputusan 3.4. |
| 7.4.2 | Akun dinonaktifkan mengakhiri semua sesi | Terpenuhi | `DeactivatedUserTests` (access dan refresh token lama ditolak), `test_inactive_user_cannot_log_in`. |
| 9.1.1 | Token divalidasi dengan tanda tangan | Terpenuhi | `test_token_signed_with_another_key_is_rejected` |
| 9.1.2 | Hanya algoritma di daftar izin, tanpa 'none' | Terpenuhi | `test_unsigned_token_is_rejected`. Algoritma bawaan simplejwt tidak diubah di `SIMPLE_JWT`. |
| 9.1.3 | Kunci verifikasi dari sumber tepercaya | Terpenuhi | Kunci diambil dari pengaturan server (`SECRET_KEY`), bukan dari header token. Di production `SECRET_KEY` wajib dari environment (`test_debug_is_off_and_secret_key_comes_from_environment`, `test_missing_secret_key_stops_startup`). |
| 9.2.1 | Masa berlaku token diperiksa | Terpenuhi | `ExpiredAccessTokenTests`, `test_expired_token_is_rejected` |

## Level 2 (butir yang relevan)

| Butir | Persyaratan (ringkas) | Status | Bukti |
|---|---|---|---|
| 6.1.2 | Daftar kata konteks untuk password terdokumentasi | Belum | Tidak ada daftar. |
| 6.1.3 | Jalur autentikasi ganda terdokumentasi dan konsisten | Terpenuhi | Ada dua jalur: API JWT dan halaman `/admin/` (sesi Django). Keduanya didokumentasikan di bagian "Jalur autentikasi". Di production hanya jalur API yang ada. |
| 6.2.9 | Password 64 karakter atau lebih diizinkan | Terpenuhi | Batas 128 karakter, `test_password_of_exactly_the_limit_is_accepted`. |
| 6.2.10 | Tanpa penggantian password berkala | Terpenuhi | Tidak ada kedaluwarsa password di pengaturan. |
| 6.2.11 | Cegah password yang mudah ditebak lewat kata konteks | Sebagian | `UserAttributeSimilarityValidator` memeriksa kolom `email` dan `name` lewat `OPTIONS` di `config/settings/base.py` (sejak F9.9). Teruji di ganti password untuk email (`test_new_password_similar_to_email_is_rejected`) dan nama (`test_new_password_similar_to_name_is_rejected`). Sebelum F9.9 kolom `name` tidak diperiksa, karena validator memakai daftar kolom bawaan Django (`username`, `first_name`, `last_name`, `email`) dan model kita memakai `name`. Kata konteks lain (misalnya nama aplikasi) belum ada (G9). |
| 6.2.12 | Cek password yang sudah bocor | Belum (G9) | Tidak ada pemeriksaan daftar password bocor. |
| 6.3.3 | Autentikasi multi-faktor | Belum | Di luar versi 1. |
| 6.3.4 | Tidak ada jalur autentikasi tak terdokumentasi, kontrol konsisten | Terpenuhi | Di production `/admin/` tidak dipasang (`ADMIN_ENABLED = False` di `config/settings/production.py`), teruji di `test_admin_is_gone_when_disabled` dan `test_api_still_works_when_admin_is_disabled`. Di development `/admin/` aktif tanpa throttling dan tercatat di bagian "Jalur autentikasi". |
| 6.4.3 | Reset password tidak menembus MFA | Tidak berlaku | Belum ada MFA. |
| 6.4.4 | Pemulihan faktor MFA yang hilang | Tidak berlaku | Belum ada MFA. |
| 6.5.1 | Kode atau tautan lewat jalur lain hanya sekali pakai | Terpenuhi | `test_same_link_cannot_be_used_twice` |
| 6.5.5 | Masa berlaku kode jalur lain maksimal 10 menit | Sebagian (G11) | Tautan reset berlaku 1 jam (`PASSWORD_RESET_TIMEOUT = 3600`). |
| 7.1.1 | Timeout tidak aktif dan masa sesi maksimum terdokumentasi, dengan alasan | Sebagian | Umur token terdokumentasi (15 menit dan 7 hari). Alasan penyimpangan dari NIST SP 800-63B belum ditulis. |
| 7.1.2 | Jumlah sesi bersamaan terdokumentasi | Sebagian | Jumlahnya tidak dibatasi, tetapi perilaku itu belum didokumentasikan. |
| 7.3.1 | Ada timeout tidak aktif | Belum (G8) | Refresh token tidak dirotasi, jadi tidak ada batas tidak aktif selain masa 7 hari. |
| 7.3.2 | Ada masa sesi maksimum | Terpenuhi | Refresh token berlaku 7 hari dan tidak diperpanjang. |
| 7.4.3 | Sesi lain diakhiri setelah faktor autentikasi berubah | Terpenuhi | `test_change_revokes_all_refresh_tokens`, `test_reset_revokes_all_refresh_tokens`. Berjalan otomatis, lebih kuat dari sekadar opsi. |
| 7.4.4 | Logout mudah diakses di semua halaman terautentikasi | Cek di T6.5 | Bagian frontend. |
| 7.4.5 | Admin bisa mengakhiri sesi pengguna | Sebagian | Admin bisa menonaktifkan akun, dan efeknya terbukti di `DeactivatedUserTests`. Belum ada cara mengakhiri semua sesi tanpa menonaktifkan akun. |
| 7.5.1 | Autentikasi ulang sebelum mengubah atribut sensitif | Tidak berlaku | Email tidak bisa diubah (`test_patch_ignores_email`), PATCH profil hanya menerima `name`. |
| 7.5.2 | Pengguna bisa melihat dan mengakhiri sesi aktifnya | Belum | Fitur belum ada, kandidat Fase 9. |
| 9.2.2 | Tipe token diperiksa | Terpenuhi | `test_refresh_token_cannot_be_used_as_access_token`, `test_access_token_cannot_be_used_as_refresh`. |
| 9.2.3 | Hanya menerima token yang ditujukan untuk layanan ini (audience) | Belum (G10) | Token tidak punya klaim audience. |
| 9.2.4 | Pembatasan audience bila satu kunci dipakai untuk banyak audience | Tidak berlaku | Saat ini satu layanan dan satu kunci. Relevan lagi bila beberapa aplikasi memakai Auth Service (T8.3). |

## Jalur autentikasi

Layanan ini punya dua jalur login. Keduanya tercatat di sini (butir 6.1.3 dan 6.3.4).

| Jalur | Mekanisme | Development | Production | Pembatasan percobaan |
|---|---|---|---|---|
| API (`/api/v1/auth/`) | JWT: access 15 menit, refresh 7 hari | Aktif | Aktif | Login 5 per menit, registrasi 10 per jam, reset password 5 per jam per IP |
| Halaman admin (`/admin/`) | Sesi Django (cookie sesi) | Aktif, hanya di komputer sendiri | Dinonaktifkan: jalurnya tidak dipasang dan menjawab 404 | Tidak ada. Karena itu dimatikan di production. |

Pengaturannya: `config/urls.py` memasang `/admin/` hanya bila `ADMIN_ENABLED` bernilai `True` (bawaannya `True`). `config/settings/production.py` mengisinya `False`. Frontend hanya memakai jalur API.

## Celah dan tindak lanjut

Kode G1 sampai G4 ada di `docs/pemetaan-acceptance-criteria.md` (T6.1).

| Kode | Butir | Celah | Tindak lanjut |
|---|---|---|---|
| G5 | 6.2.8 (L1) | `trim_whitespace=True` di `password_field()`: spasi awal dan akhir password dipangkas di register, login, ganti password, dan reset password. | T6.7: matikan `trim_whitespace` di `password_field()` dan tambah tes di keempat endpoint. |
| G6 | 6.3.1 (L1), 6.1.3 dan 6.3.4 (L2) | `/admin/` adalah jalur login kedua tanpa throttling dan tanpa dokumentasi. | Selesai di T7.2: `/admin/` dinonaktifkan di production (`ADMIN_ENABLED = False`) dan dibiarkan aktif di development. Kedua jalur didokumentasikan di bagian "Jalur autentikasi". |
| G7 | 7.4.1 (L1) | Access token tetap berlaku sampai 15 menit setelah logout. | Keputusan 3.4 tetap. Tertulis di dokumentasi dan teruji. |
| G8 | 7.3.1, 7.1.1 (L2) | Tidak ada timeout tidak aktif karena refresh token tidak dirotasi. | Fase 9, bersama peninjauan rotasi refresh token dan cookie httpOnly. |
| G9 | 6.2.11, 6.2.12 (L2) | Tidak ada daftar kata konteks dan tidak ada pemeriksaan password bocor. | Di luar versi 1. |
| G10 | 9.2.3 (L2) | Token tidak memuat klaim audience. | Ditinjau saat beberapa aplikasi memakai Auth Service (T8.3, Fase 9). |
| G11 | 6.5.5 (L2) | Tautan reset berlaku 1 jam, sedangkan batas 10 menit ditujukan untuk kode jalur lain pada autentikasi multi-faktor. | Keputusan: tetap 1 jam (keputusan Sprint 3). Alasan: tautan sekali pakai dan batal otomatis bila password berubah. |
| G12 | 6.2.6, 6.2.7, 7.4.4 | Bagian frontend belum diperiksa. | T6.5, di browser. |

## Butir yang tidak dinilai

- Level 3: 6.3.5 sampai 6.3.8, 6.4.5, 6.4.6, 6.5.6 sampai 6.5.8, 6.6.4, 6.7.1, 6.7.2, dan 7.5.3. Catatan untuk 6.3.8: login, reset password, dan, sejak F9.4, registrasi menjawab sama untuk email terdaftar maupun tidak. Registrasi selalu membalas 201 dengan pesan yang sama, tidak membuat akun ganda, dan memberi tahu pemilik email lewat email (`test_duplicate_email_gets_same_response_as_new_email`, `test_duplicate_email_notifies_the_owner`). Selisih yang tersisa: waktu respons untuk email baru (hash password) dan email lama (kirim email) bisa berbeda, dan belum diukur.
- Level 2 yang tidak berlaku karena fiturnya belum ada (MFA, autentikasi lewat jalur lain, penyedia identitas, federasi): 6.5.2 sampai 6.5.4, 6.6.1 sampai 6.6.3, 6.8.1 sampai 6.8.4, 7.1.3, 7.6.1, dan 7.6.2.