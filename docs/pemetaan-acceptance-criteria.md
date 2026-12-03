# Pemetaan acceptance criteria ke tes (T6.1)

Dibuat 3 Desember 2026. Sumber kriteria: bagian 6 dokumen rencana (US-01 sampai US-08). Sumber tes: 157 tes di `backend/authentication/tests` dan `backend/users/tests`.

Pemetaan memakai nama tes. Isi tes tidak dibaca ulang satu per satu, jadi status "Tercakup" berarti nama tes menunjukkan bahwa kriteria itu diuji. Isi tes diperiksa di T6.2 dan T6.3 bila ada keraguan.

Status: **Tercakup**, **Sebagian**, atau **Belum** (belum ada tes otomatis).

## US-01 Registrasi

| Kriteria | Tes yang menutup | Status |
|---|---|---|
| Data diterima: email, nama, password | `test_register.py`: `test_register_creates_user`, `test_missing_fields_are_reported_per_field` | Tercakup |
| Email valid dan belum terdaftar, penolakan dengan pesan jelas | `test_register.py`: `test_invalid_email_is_rejected`, `test_duplicate_email_is_rejected`. `test_input_validation.py`: `test_duplicate_email_with_different_case_is_rejected`. `test_models.py`: `test_email_must_be_unique` | Tercakup |
| Password lolos validator Django | `test_register.py`: `test_weak_password_is_rejected`. `test_password_validation.py`: lima tes (kuat diterima, terlalu pendek, umum, angka saja, mirip email). `test_input_validation.py`: `test_password_longer_than_limit_is_rejected`, `test_password_of_exactly_the_limit_is_accepted` | Tercakup |
| Password disimpan sebagai hash dan tidak muncul di respons | `test_register.py`: `test_response_never_contains_password`. `test_models.py`: `test_password_is_stored_as_hash`. `test_managers.py`: `test_create_user_saves_fields_and_hashes_password` | Tercakup |
| Berhasil: 201 berisi data user tanpa password | `test_register.py`: `test_register_creates_user`, `test_response_never_contains_password` | Tercakup |

Tambahan di luar kriteria: `test_role_and_staff_flags_cannot_be_set_by_client`.

## US-02 Login

| Kriteria | Tes yang menutup | Status |
|---|---|---|
| Benar: access token dan refresh token | `test_login.py`: `test_login_returns_tokens_and_user` | Tercakup |
| Salah: 401 dengan pesan generik | `test_login.py`: `test_wrong_password_and_unknown_email_look_the_same`. `test_authentication.py`: `test_wrong_password_is_rejected`, `test_unknown_email_is_rejected`. `test_input_validation.py`: `test_overlong_password_looks_like_a_wrong_password` | Tercakup |
| Akun nonaktif tidak bisa login | `test_login.py`: `test_inactive_user_cannot_log_in`. `test_authentication.py`: `test_inactive_account_is_rejected` | Tercakup |

Tambahan: `test_response_never_contains_password`, `test_login_ignores_email_case`.

## US-03 Refresh token

| Kriteria | Tes yang menutup | Status |
|---|---|---|
| Access token 15 menit, refresh token 7 hari | `test_login.py`: `test_token_lifetimes_match_settings` | Tercakup |
| Refresh token valid menghasilkan access token baru | `test_refresh.py`: `test_valid_refresh_token_returns_new_access_token`, `test_refresh_token_is_not_rotated_yet` | Tercakup |
| Refresh token kedaluwarsa atau dicabut ditolak | `test_refresh.py`: `test_expired_token_is_rejected`, `test_blacklisted_token_is_rejected`, `test_garbage_token_is_rejected`, `test_access_token_cannot_be_used_as_refresh`. `test_logout.py`: `test_revoked_token_cannot_be_refreshed` | Tercakup |

## US-04 Logout

| Kriteria | Tes yang menutup | Status |
|---|---|---|
| Refresh token masuk blacklist sehingga tidak bisa dipakai lagi | `test_logout.py`: `test_logout_blacklists_refresh_token`, `test_revoked_token_cannot_be_refreshed`, `test_second_logout_with_same_token_is_rejected`, `test_logout_revokes_only_the_given_token`, `test_other_users_refresh_token_is_rejected` | Tercakup |

Tambahan: `test_logout_requires_access_token`, `test_garbage_refresh_token_is_rejected`, `test_missing_refresh_field_is_rejected`.

## US-05 dan US-06 Profil dan ganti password

| Kriteria | Tes yang menutup | Status |
|---|---|---|
| Hanya bisa diakses dengan access token valid | `test_profile.py`: `test_get_requires_access_token`, `test_invalid_access_token_is_rejected`, `test_patch_requires_access_token`. `test_change_password.py`: `test_requires_access_token`. `test_logout.py`: `test_invalid_access_token_is_rejected` | Sebagian: token tidak ada atau rusak sudah diuji, access token yang kedaluwarsa belum (celah G1) |
| User hanya bisa melihat dan mengubah data miliknya | `test_profile.py`: `test_get_returns_only_the_token_owners_profile`, `test_patch_does_not_touch_other_users`, `test_patch_ignores_role`, `test_patch_ignores_email` | Tercakup |
| Ganti password mewajibkan password lama dan lolos validator | `test_change_password.py`: `test_change_password_succeeds`, `test_wrong_old_password_is_rejected`, `test_weak_new_password_is_rejected`, `test_new_password_similar_to_email_is_rejected`, `test_missing_fields_are_rejected`, `test_old_password_stops_working_for_login`, `test_new_password_can_log_in_and_refresh` | Tercakup |

Tambahan: `test_put_is_not_allowed`, nama kosong dan terlalu panjang ditolak, semua refresh token dicabut setelah ganti password, token user lain tidak ikut dicabut.

## US-07 Reset password

| Kriteria | Tes yang menutup | Status |
|---|---|---|
| Email menghasilkan tautan berbatas waktu dan sekali pakai | `test_password_reset.py`: `test_registered_email_receives_one_email`, `test_email_contains_working_reset_link`, `test_link_lifetime_is_one_hour`, `test_expired_link_is_rejected`, `test_same_link_cannot_be_used_twice`, `test_valid_link_resets_password`, `test_link_from_email_resets_password` | Tercakup |
| Respons selalu sama, terdaftar maupun tidak | `test_password_reset.py`: `test_registered_email_gets_generic_response`, `test_unregistered_email_gets_same_response_and_no_email`, `test_email_matching_ignores_case` | Tercakup |
| Di mode development, email dicetak ke terminal | Tidak ada tes otomatis, karena tes memakai backend email memori. Dibuktikan manual di demo Sprint 3 (celah G3) | Belum |

Tambahan: uid atau token salah ditolak, tautan milik user lain ditolak, tautan user nonaktif ditolak, password lemah tidak menghanguskan tautan, semua refresh token dicabut setelah reset.

## US-08 Pembatasan percobaan login

| Kriteria | Tes yang menutup | Status |
|---|---|---|
| Setelah sekian kali, permintaan berikutnya ditolak sementara dengan 429 | `test_throttling.py`: `test_login_is_throttled_after_the_limit`, `test_throttled_response_says_how_long_to_wait`, `test_throttle_is_counted_per_ip_address`, `test_real_rates_apply_outside_tests` | Tercakup, dengan perbedaan penjelasan di bawah |

## Perbedaan antara kriteria dan implementasi

- **US-08:** kriteria menyebut "gagal berturut-turut" dan "per IP/akun". Implementasi menghitung semua permintaan login, termasuk yang berhasil (`test_successful_logins_count_too`), dan hanya per alamat IP. Ini keputusan T4.1 dan T4.2 dan sudah tertulis di deskripsi Swagger. Usulan: kalimat kriteria di dokumen disesuaikan dengan keputusan itu.

## Celah yang ditemukan

| Kode | Celah | Dikerjakan di |
|---|---|---|
| G1 | Access token yang kedaluwarsa belum diuji di endpoint terlindungi (profil, ganti password, logout). Yang ada: token rusak ditolak, dan token tetap berlaku sampai habis setelah ganti password | T6.3 |
| G2 | Belum ada tes alur gabungan dari awal sampai akhir: daftar, login, profil, ubah nama, ganti password, login dengan password baru, logout, lalu refresh ditolak. Yang ada hanya potongan alur | T6.2 |
| G3 | Email development yang dicetak ke terminal belum punya tes otomatis | T6.5 (manual) |
| G4 | Di luar acceptance criteria: akun dinonaktifkan setelah login. Nama tes tidak menunjukkan apakah refresh token dan access token lamanya masih berfungsi. Perlu dicek, belum tentu cacat | T6.3 |

## Kesimpulan

- Dari 19 butir kriteria, 17 tercakup (satu dengan perbedaan penjelasan di US-08), 1 sebagian (G1), dan 1 belum otomatis (G3).
- Tes di luar kriteria juga ada: CORS (14), dokumentasi API (8), validasi input (13), manager user (9), model (4), dan permission (7).
- T6.2 mengecil menjadi satu tes alur gabungan (G2). T6.3 mengecil menjadi G1, G4, dan checklist ASVS di T6.4.