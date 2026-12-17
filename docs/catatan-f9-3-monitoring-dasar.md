# Catatan F9.3: monitoring dasar

Dikerjakan 17 Desember 2026. Tugas ketiga Fase 9. Pull request: #75 (workflow pemantau) dan satu pull request lagi untuk catatan ini.

## Tujuan

Bila backend atau frontend production berhenti bekerja, pemilik repo mendapat email dari GitHub, tanpa harus membuka situsnya. Dipilih cara tanpa akun atau layanan baru, tanpa biaya, dan tanpa rahasia: workflow GitHub Actions terjadwal di `.github/workflows/pantau.yml`.

## Cara kerja

Workflow `Pantau` berjalan tiap 6 jam (menit 17 UTC: 00.17, 06.17, 12.17, 18.17) dan bisa dijalankan manual lewat tombol **Run workflow**. Ia mengirim beberapa permintaan `curl` ke production dan gagal bila jawabannya tidak sesuai harapan. Setiap langkah berdiri sendiri (`if: always()`), jadi satu kegagalan tidak menyembunyikan yang lain.

| Langkah | Diharapkan | Yang dibuktikan |
|---|---|---|
| Backend hidup | `GET profile/` tanpa token menjawab 401 | Fungsi Vercel berjalan dan memakai pengaturan production |
| Database menjawab | `POST login/` dengan isi kosong menjawab 400 (atau 429) | Jalur lewat tabel cache di Neon terjangkau |
| Frontend hidup | Halaman utama menjawab 200 | Cloudflare Pages menyajikan situs |
| Header keamanan | Header `content-security-policy` ada | File `_headers` terbaca |
| Uji kegagalan | Hanya jalan bila input `paksa_gagal` bernilai true | Kegagalan dilaporkan |

Tiap permintaan memakai batas waktu 30 detik dan dua kali coba ulang, supaya hiccup sesaat (misalnya fungsi atau database yang baru bangun) tidak langsung dianggap gagal. Tidak ada password, token, atau rahasia lain yang dipakai. Isi permintaan login hanya `{}`.

## Hasil uji

| Uji | Hasil |
|---|---|
| Pantau #1, dijalankan manual dengan `paksa_gagal` false | Berhasil (centang hijau, 11 detik). Karena tiap langkah keluar dengan `exit 1` bila hasilnya tidak sesuai, centang hijau berarti keempat pemeriksaan lolos. Angka tiap langkah tidak dibaca dari log. |
| Pantau #2, dijalankan manual dengan `paksa_gagal` true | Gagal (Failure). Email "Pantau: All jobs have failed" diterima di kotak masuk. Dua anotasi yang tampil hanya berisi pesan uji kegagalan dan `exit code 1`. Tidak ada anotasi dari empat pemeriksaan production, jadi yang gagal adalah langkah yang sengaja dipicu. Ikon tiap langkah tidak dilihat satu per satu. |

## Hal yang terjadi di tengah jalan

- Push pertama ditolak GitHub: `refusing to allow a Personal Access Token to create or update workflow ... without workflow scope`. Token classic yang dipakai untuk push belum punya izin `workflow`. Scope `workflow` ditambahkan pada token yang sama di pengaturan token GitHub, lalu push diulang dan berhasil. Setiap perubahan di folder `.github/workflows` selanjutnya memerlukan izin itu.
- Pembuatan file `pantau.yml` dari VS Code sempat tidak berhasil pada percobaan pertama (perintah gabungan tidak menghasilkan file). Dibuat ulang dengan dua perintah terpisah.
- Isi catatan ini sempat tersimpan terpotong di tengah (40 baris, berhenti di tengah kalimat). Ketahuan karena isi file diperiksa dari disk, bukan hanya dipercaya "sudah tersimpan". Penyebab terpotongnya belum diketahui.

## Keterbatasan

- **Hanya memeriksa bahwa situs menjawab seperti biasa.** Alur masuk, pendaftaran, dan reset password tidak dijalankan.
- **Email Brevo tidak dipantau.** Memeriksanya berarti benar-benar mengirim email. Kegagalan email tidak akan ketahuan oleh workflow ini, jadi perlu dicek manual (misalnya meminta reset password ke akun sendiri) atau lewat riwayat transaksional di dashboard Brevo.
- **Jadwal GitHub bisa tertunda** beberapa menit, kadang lebih saat GitHub sibuk.
- **GitHub menonaktifkan workflow terjadwal pada repo yang tidak ada aktivitas selama 60 hari.** Kalau repo lama tidak disentuh, pemantauan ini berhenti tanpa pemberitahuan. Pantauan bisa diaktifkan kembali lewat tab Actions.
- **Email kegagalan hanya sampai bila notifikasi GitHub aktif** untuk akun pemilik repo. Itu terbukti di uji Pantau #2.
- **Pemeriksaan database sengaja ringan:** hanya lewat pembatas laju. Ia tidak membuktikan bahwa tabel pengguna sehat.

## Belum teruji

- Jalan terjadwal otomatis belum pernah teramati. Jadwal pertama sesudah workflow masuk ke `main` adalah 12.17 UTC pada 18 Desember 2026 (sekitar 20.17 WITA), kecuali dijalankan manual.
- Kegagalan sungguhan dari production (backend atau frontend yang benar-benar mati) belum pernah dialami, jadi belum terbukti bahwa pesan galat langkah yang gagal terbaca jelas di email.
- Seberapa sering hiccup sesaat menyebabkan peringatan palsu belum diketahui. Coba ulang dua kali diharapkan menahannya, tetapi belum diukur.

## Cara memakai

- Menjalankan manual: tab Actions → Pantau → Run workflow.
- Melihat hasil: tab Actions → Pantau, lalu klik proses terakhir.
- Menguji bahwa kegagalan dilaporkan: Run workflow dengan `paksa_gagal` bernilai `true`.
- Bila alamat backend atau frontend berubah, ubah dua nilai `BACKEND` dan `FRONTEND` di bagian `env` file `pantau.yml`.