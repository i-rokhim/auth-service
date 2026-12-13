# Retrospective proyek dan catatan akhir

Ditulis 13 Desember 2026, di akhir Fase 8. Isinya dirangkum dari kesimpulan tiap fase di dokumen proyek dan catatan di folder `docs`.

## Ringkasan

Auth Service versi 1 sudah online dan teruji di server. Layanan login berbentuk API ini punya sembilan operasi (daftar, masuk, penyegaran token, keluar, profil dua operasi, ganti password, dan reset password dua langkah), enam halaman frontend, dokumentasi API, dua contoh pemakaian (aplikasi frontend dan skrip backend), serta panduan untuk pengembang berikutnya. Seluruh fitur Must (US-01 sampai US-08) selesai. Fitur Should dan Could (kelola pengguna oleh admin, cek identitas untuk aplikasi klien, verifikasi email, log aktivitas, login Google, 2FA) sengaja tidak masuk versi 1.

- Backend: https://auth-service-auth21.vercel.app
- Frontend: https://auth-service-afl.pages.dev
- Situs contoh: https://auth-contoh-app.ikinkhim1.workers.dev

## Angka akhir

| Hal | Nilai |
|---|---|
| Tes otomatis | 199 lulus |
| Cakupan kode | 99% (diukur 10 Desember 2026) |
| Operasi API | 9, semuanya dicocokkan dengan perilaku server di T8.1 |
| Pull request | sampai #71 |
| Jadwal | selesai 13 Desember 2026, rencana awal di 4.2 sampai akhir Maret 2027 |

Perkembangan tes: 104 (akhir Sprint 3), 157 (Sprint 4), 176 (Fase 6), 192 (awal T7.7), 198 (akhir Sprint 5), 199 (T8.1). Perkembangan cakupan: 91%, 95%, 99%.

## Perjalanan per fase

| Fase | Hasil | Catatan |
|---|---|---|
| 1 sampai 4 | Visi, 15 user story, desain, dan rencana 45 tugas | Keputusan penting: backend hanya menjawab JSON, frontend terpisah (Jalur B) |
| Sprint 0 sampai 4 (Fase 5) | Inti autentikasi, API dan JWT, fitur akun, penguatan | Sprint 3 dan 4 selesai jauh lebih cepat dari estimasi 1 sampai 3 jam per tugas |
| 6 | Pengujian menyeluruh, UAT 16 skenario, checklist ASVS | Suite tes turun dari 393 detik menjadi sekitar 8 detik |
| 7 (Sprint 5) | Deployment: Vercel, Neon, Cloudflare Pages, Brevo, throttling bersama, CSP, uji akhir | Tiga temuan Sprint 4 masuk menjadi T7.7 sampai T7.9 |
| 8 | Swagger diperiksa, README, panduan integrasi, aplikasi contoh, panduan environment dan deploy | Dua batasan panduan dibuktikan lewat situs kedua |

## Yang berjalan baik

- Memetakan kriteria penerimaan ke tes sebelum menulis tes baru (Fase 6) membuat tugas jauh lebih kecil dari estimasi. Tes baru dibuktikan gagal pada kode lama sebelum diterima.
- Setiap perubahan diuji di server nyata sebelum tugas dicentang, dan hasil yang tidak sesuai harapan dicatat apa adanya. Contohnya pengujian logout yang pertama tidak dihitung karena password salah ketik.
- Satu cabang per tugas, pull request dengan squash, dan jam mulai serta selesai di deskripsi membuat riwayat mudah ditelusuri.
- Tes yang gagal sering menunjukkan sesuatu yang berguna: tes daftar kode respons menangkap kekurangan dokumentasi `token/refresh` di T8.1, dan tes pengaturan production menangkap variabel baru yang belum tercatat.
- Dokumentasi diperiksa terhadap kenyataan: README, panduan integrasi, dan panduan environment menandai bagian yang belum teruji, tidak menuliskannya seolah terbukti.

## Yang berubah dari rencana

- **Hosting backend:** rencana awal Render, tetapi Render meminta kartu pembayaran saat deploy walau paketnya Free. Backend dipindah ke Vercel (paket Hobby) dengan Neon sebagai database (T7.5).
- **Email production:** SMTP diblokir di banyak host, jadi dipakai API Brevo lewat django-anymail, dengan pengirim Gmail yang Verified. Akibatnya email berasal dari alamat teknis brevosend.com, dengan Balas-ke ke Gmail.
- **Throttling:** karena backend serverless, cache di memori tidak mengumpulkan hitungan, jadi hitungan disimpan di tabel database Neon dengan `NUM_PROXIES = 1`.
- **Situs contoh:** menu Cloudflare di layar tidak menampilkan pilihan Pages, dan jalur Git membuat Worker. Dipakai unggah file manual.
- **Jadwal:** seluruh proyek selesai jauh lebih awal dari rencana. Tabel jadwal Fase 6 sampai 8 di bagian 4.2 dokumen proyek belum diperbarui dan masih memuat tanggal awal.

## Pelajaran

1. **Rahasia sempat tampil dua kali di tangkapan layar.** DJANGO_SECRET_KEY di T7.5 dan kunci API Brevo di T7.7. Keduanya diganti dan tidak pernah masuk repo, tetapi risiko R4 di registrasi hanya membahas rahasia yang ter-commit. Halaman yang menampilkan rahasia tidak boleh difoto, dan rahasia disalin dengan ikon salin lalu ditempel langsung.
2. **Clipboard tertimpa saat menyalin perintah dari percakapan.** Perintah yang membaca clipboard ternyata membaca dirinya sendiri. Urutan yang benar: tempel perintah di terminal dulu, baru salin rahasianya.
3. **Baca ujung prompt dan hasil perintah secara utuh.** Beberapa kejadian berasal dari folder yang salah (server lokal dijalankan dari folder utama sehingga `.git` terlihat, file tersimpan di folder yang salah, virtual environment belum aktif). Dua kali teks tertempel ke terminal sebagai perintah, sekali berupa hasil `git status` dan sekali berupa isi dokumen ini.
4. **Simpan pekerjaan sering.** VS Code sempat berhenti sendiri karena kehabisan memori. File yang sudah disimpan selamat.
5. **Jangan menyimpulkan dari satu hasil.** Beberapa kesimpulan yang tadinya terdengar pasti ternyata tidak terbukti, misalnya tentang menu Cloudflare dan penyebab penolakan tautan reset di UAT.

## Yang masih terbuka

- **Pendaftaran membuka informasi email terdaftar:** pendaftaran dengan email yang sudah ada menjawab "user with this email already exists.", sedangkan lupa password sengaja menjawab sama untuk semua email. Belum diputuskan: menukar kemudahan pengguna dengan kerahasiaan.
- **Penyebab penolakan pertama tautan reset password saat UAT (Fase 6):** tidak muncul lagi di production dan belum terbukti.
- **Pesan galat server berbahasa Inggris** di antarmuka Indonesia, termasuk pesan throttling bawaan.
- **Permintaan pertama yang lambat (R9):** rencananya diukur di T7.10, tetapi belum pernah diukur. Batas paket Hobby Vercel (durasi fungsi, koneksi database dari banyak instance) juga belum diperiksa satu per satu.
- **Belum teruji di server:** mengganti `DJANGO_SECRET_KEY` dan `BREVO_API_KEY`, mengganti password role Neon, rollback di Vercel dan Cloudflare Pages, header keamanan selain CSP di frontend asli, pengiriman formulir reset dengan token asli di bawah CSP, contoh backend dari server hosting, dan setup README dari awal di komputer bersih.
- **Keamanan sesi (G7 sampai G11 di checklist ASVS):** access token berlaku sampai 15 menit setelah logout, refresh token tidak dirotasi dan tidak ada batas tidak aktif, token tanpa klaim audience, tidak ada pemeriksaan password bocor, dan tautan reset berlaku 1 jam (keputusan). Ditinjau di Fase 9.
- **Email:** DKIM dan DMARC Gmail tidak selaras (domain pengirim sendiri akan memperbaikinya), dan 2FA akun Brevo belum diaktifkan.
- **Situs contoh:** dipasang manual, tidak ikut berubah bila file di repo berubah.
- **Dokumen proyek:** tabel jadwal 4.2 belum diperbarui.

## Langkah berikutnya (Fase 9)

Daftar di dokumen proyek: monitoring dan log dasar, pembaruan dependensi berkala, retrospective proyek (selesai lewat dokumen ini), dan fitur lanjutan (verifikasi email, login Google, 2FA, log aktivitas, menuju SSO). Urutan yang disarankan oleh isi retrospective ini: putuskan dulu soal informasi email terdaftar, ukur permintaan pertama, lalu pilih fitur lanjutan.

## Dokumen

- `README.md`, `docs/panduan-integrasi.md`, `docs/panduan-environment-dan-deploy.md`: cara memakai dan men-deploy.
- `docs/checklist-asvs-autentikasi-sesi.md`: checklist keamanan dan celah G5 sampai G11.
- `docs/catatan-*.md`: catatan tiap sprint dan tugas.