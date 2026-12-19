# F9.7: hapus akun uji dari database production

Dikerjakan Sabtu, 19 Desember 2026, mulai pukul 13.10. Tujuannya menghapus akun uji `ikinkhim1+uji-f95@gmail.com` yang tertinggal di database production setelah F9.5.

## Cara

Lewat SQL Editor di dashboard Neon, database `neondb`, supaya connection string tidak perlu disentuh. Semua pemeriksaan memakai perintah yang hanya membaca, kecuali dua perintah hapus di bagian "Penghapusan".

## Yang ditemukan

- Tabel akun bernama `users`, bukan `users_user` (nama bawaan Django). Perintah pertama dengan `users_user` gagal dengan `relation "users_user" does not exist`.
- Kolom tabel `users`: `id`, `password`, `last_login`, `is_superuser`, `email`, `name`, `role`, `is_active`, `is_staff`. Tidak ada kolom waktu pembuatan akun, jadi pertanyaan "apakah percobaan 1 di F9.5 membuat akun uji?" tidak bisa dijawab dari database.
- Sebelum penghapusan ada dua akun: id 1 (`ikinkhim1@gmail.com`, nama `nama_koe2`) dan id 2 (akun uji, nama `Uji F9.5`), keduanya role `user` dan aktif.
- Akun uji tidak punya baris di `token_blacklist_outstandingtoken`, `users_groups`, `users_user_permissions`, dan `django_admin_log` (keempatnya 0), jadi tidak ada yang mengacu padanya.

## Penghapusan

1. `DELETE FROM users WHERE id = 2 AND email = 'ikinkhim1+uji-f95@gmail.com' RETURNING id, email;` Id dan email harus cocok sekaligus supaya akun id 1 tidak mungkin ikut terhapus. Hasilnya satu baris: id 2 dan email akun uji.
2. `DROP TABLE playing_with_neon;` Untuk tabel demo yang tidak sengaja terbuat (lihat di bawah). Hasilnya sukses tanpa error.

## Kejadian tidak sengaja: tabel demo Neon

Pada percobaan pertama membaca isi tabel akun, SQL Editor Neon masih berisi contoh bawaan, dan instruksi saat itu tidak meminta editor dikosongkan lebih dulu. Yang terjalankan adalah contoh bawaan, dicatat di riwayat Neon sebagai "create and populate sample Neon demo table" pukul 13.16. Akibatnya tabel `playing_with_neon` terbuat di `neondb` dengan beberapa baris contoh. Tabel itu tidak menyentuh tabel Auth Service. Dihapus dengan langkah 2 di atas. Sejak itu setiap perintah di editor didahului instruksi untuk mengosongkan editor (Ctrl+A, Delete).

## Pemeriksaan akhir

Satu perintah baca menghitung akun dan tabel demo: `jumlah_akun` bernilai 1 dan `tabel_demo` bernilai 0. Jadi database production kembali berisi satu akun (id 1), dan tabel demo sudah tidak ada. Catatan T7.10 bahwa database hanya berisi satu akun berlaku lagi.

## Belum diketahui

- Apakah percobaan 1 di F9.5 membuat akun uji atau memakai email akun id 1 (tidak ada kolom waktu pembuatan, dan email pemberitahuan tidak ditemukan di Gmail setelah percobaan itu).
- Isi tabel demo `playing_with_neon` tidak diperiksa sebelum dihapus. Isinya hanya data contoh Neon, dan tidak ada tabel lain yang mengacu padanya (dibuktikan dari daftar tabel, bukan dari daftar kunci asing).