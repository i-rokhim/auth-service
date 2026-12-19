# F9.8: ukur selisih waktu respons pendaftaran

Dikerjakan Sabtu, 19 Desember 2026, mulai pukul 13.38. Tujuannya mengukur apakah pendaftaran dengan email yang sudah terdaftar (kirim email pemberitahuan) berbeda waktunya dari email baru (hash password dan simpan akun), sebagai tindak lanjut F9.4. Selisih waktu bisa dipakai pihak luar untuk menebak email yang terdaftar, walaupun isi responsnya sama.

## Cara

Skrip Python `ukur-waktu-pendaftaran.py` di `C:\projects` (di luar repositori, tidak ikut commit) mengirim 8 pendaftaran ke production dan mengukur waktu tiap permintaan dari komputer penguji di Balikpapan.

- 4 pendaftaran dengan email yang sudah terdaftar (akun id 1) dan 4 dengan email baru (`ikinkhim1+ukur1` sampai `+ukur4@gmail.com`), dikirim bergantian.
- Sebelumnya server dipanaskan dengan 2 percobaan login palsu, supaya permintaan pertama tidak terbebani start dingin.
- Jumlahnya sengaja 8, di bawah batas 10 pendaftaran per jam per alamat IP.
- Password uji acak sekali pakai, tidak ditampilkan.

## Hasil

| Pasangan | Email lama (ms) | Email baru (ms) |
|---|---|---|
| 1 | 1577 | 1040 |
| 2 | 768 | 1295 |
| 3 | 875 | 1230 |
| 4 | 989 | 1062 |
| Rata-rata | 1052 | 1157 |
| Median | 932 | 1146 |

Semua permintaan dijawab 201. Isi respons dari kedelapan permintaan persis sama (jumlah isi berbeda: 1).

## Kesimpulan

- Terbukti: isi respons untuk email lama dan email baru sama persis, dibandingkan teks demi teks di production. Ini menutup sebagian "belum diketahui" di catatan F9.5.
- Waktu respons: median email baru sekitar 200 ms lebih lama dari email lama (1146 ms dibanding 932 ms), tetapi rentangnya tumpang tindih (email lama 768 sampai 1577 ms, email baru 1040 sampai 1295 ms). Dengan 4 sampel per jenis, selisih itu belum bisa dipercaya. Belum bisa disimpulkan ada selisih yang bisa dimanfaatkan, dan belum bisa disimpulkan tidak ada.

## Efek samping

- 4 akun uji baru terbuat di database production (id 3 sampai 6). Semuanya dihapus lewat SQL Editor Neon dengan syarat id, email, dan nama cocok sekaligus (hasilnya 4 baris). Pemeriksaan akhir: tabel `users` berisi 1 akun (id 1).
- Pendaftaran dengan email lama mengirim 4 email pemberitahuan ke `ikinkhim1@gmail.com`. Kedatangannya tidak diperiksa.

## Belum diketahui

- Apakah ada selisih waktu yang konsisten antara email baru dan email lama. Sampelnya terlalu sedikit, dan pembatas 10 pendaftaran per jam per alamat IP membatasi pengumpulan sampel lewat production.
- Pengukuran dilakukan lewat jaringan dari Balikpapan, jadi mencakup variasi jaringan yang tidak berasal dari server.
- Kedatangan 4 email pemberitahuan tidak diperiksa.