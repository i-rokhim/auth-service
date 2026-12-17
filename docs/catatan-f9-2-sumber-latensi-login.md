# Catatan F9.2: sumber latensi login

Dikerjakan 17 Desember 2026. Lanjutan F9.1: sesudah fungsi Vercel dipindah ke Singapura, login hangat masih sekitar 1,1 sampai 1,3 detik. Tugas ini mencari dari mana sisanya.

## Ringkasan

Sisa waktu login berasal dari server, bukan jaringan dan bukan database. Perkiraan terbaik: penghitungan hash password, yang memang sengaja lambat. Tidak ada yang diubah di kode atau di pengaturan.

## Cara mengukur

`curl.exe` dengan penanda waktu `time_connect` (sambungan TCP), `time_appconnect` (selesai jabat tangan TLS), `time_starttransfer` (byte pertama), dan `time_total`, dari komputer di Balikpapan. Perkiraan waktu kerja server dihitung sebagai `firstbyte − tls`. Angka ini juga memuat satu kali bolak-balik jaringan kecil.

Tiga jenis permintaan, masing-masing menyentuh bagian server yang berbeda:

- `GET profile/` tanpa token: dijawab 401 tanpa database dan tanpa hash.
- `POST login/` dengan isi kosong `{}`: ditolak 400, tetapi lewat pembatas laju lebih dulu, jadi menyentuh tabel cache di Neon.
- `POST login/` dengan akun yang tidak ada: ditolak 401 sesudah pembatas laju, pencarian akun, dan penghitungan hash.

## Hasil

| Jalur | Jaringan (tls) | Waktu server |
|---|---|---|
| Profil, pertama sesudah diam berhari-hari | 0,65 detik | sekitar 2,0 detik |
| Profil, hangat (4 permintaan) | sekitar 0,17 sampai 0,20 detik | sekitar 0,07 sampai 0,35 detik |
| Login akun tidak ada, pertama sesudah diam berhari-hari | 0,19 detik | sekitar 2,6 detik |
| Login akun tidak ada, hangat (2 permintaan) | sekitar 0,18 detik | sekitar 0,88 sampai 0,90 detik |
| Login `{}`, ditolak 400, hangat | 0,29 detik | sekitar 0,12 detik |
| Respons 429 (pembatas laju) | 0,18 detik | sekitar 0,11 detik |

Sambungan TCP dari Balikpapan sekitar 0,045 detik, dan jabat tangan TLS selesai sekitar 0,18 detik.

## Kesimpulan

- **Jaringan kecil.** Dari Balikpapan, sambungan dan TLS hanya sekitar 0,2 detik, jadi jaringan bukan penyebab login butuh sekitar satu detik.
- **Database sewilayah cepat.** Jalur yang hanya lewat pembatas laju (tabel cache di Neon) butuh sekitar 0,11 sampai 0,12 detik, termasuk membaca dan menulis cache. Jadi database di Singapura tidak lagi jadi masalah sesudah F9.1.
- **Sisa sekitar 0,76 detik berasal dari login itu sendiri.** Selisih antara jalur tanpa hash (sekitar 0,12 detik) dan login lengkap (sekitar 0,88 detik) berisi pencarian akun (satu kueri) dan penghitungan hash password. Karena kueri tunggal itu murah, sebagian besar selisih kemungkinan berasal dari hash.
- **Hash yang lambat itu disengaja.** Itu pengaman terhadap tebakan password. Tidak disarankan menurunkannya demi kecepatan.
- Permintaan pertama sesudah diam berhari-hari kehilangan sekitar 2,0 sampai 2,6 detik, jauh lebih besar dari 0,4 detik yang terukur sesudah diam 10 menit di F9.1. Itu hanya satu sampel untuk tiap jenis permintaan.

## Yang belum diketahui

- Pembagian pasti antara pencarian akun dan hash tidak diukur terpisah.
- Perilaku Django yang tetap menghitung hash untuk akun yang tidak ada adalah pengetahuan tentang cara kerja Django, tidak dibuktikan di kode proyek ini.
- Hanya satu putaran, dari satu lokasi, dan satu permintaan 400 yang hangat. Permintaan ketiga di blok `{}` mendapat 429 karena batas 5 per menit sudah terlewati oleh permintaan sebelumnya, sehingga kelompok itu tidak lengkap.
- Login dengan akun yang ada (password benar) tidak diukur, karena butuh password. Kemungkinan angkanya mirip, karena hash tetap dihitung, tetapi itu belum diukur.
- Seberapa besar jatah CPU fungsi pada paket Hobby memengaruhi lamanya hash belum diperiksa.
- Pengukuran permintaan pertama sesudah diam yang lama belum diulang untuk memastikan 2,0 sampai 2,6 detik itu stabil.

## Dampak

Tidak ada perubahan kode atau pengaturan. Login sekitar satu detik dianggap wajar untuk layanan dengan hash password yang kuat. Bila nanti terasa terlalu lambat, pilihan yang perlu ditimbang dengan hati-hati adalah jatah CPU fungsi (rencana berbayar) atau mengurangi biaya hash. Dua-duanya punya konsekuensi, jadi sebaiknya diputuskan bersama catatan keamanan di checklist ASVS, bukan sekadar demi kecepatan.