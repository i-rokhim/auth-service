# Catatan T7.7: Email production lewat Brevo API

Dikerjakan 8 sampai 9 Desember 2026. Pull request kode: #61.

## Hasil

Email reset password dari backend di Vercel terkirim lewat Brevo dan sampai di Kotak Masuk Gmail. Tautan di email mengarah ke frontend di Cloudflare Pages dan diterima pada percobaan pertama.

## Yang dipasang

- Akun Brevo paket Free. Pendaftaran tidak meminta kartu pembayaran.
- Alamat pengirim ikinkhim1@gmail.com berstatus Verified. Brevo menerima alamat gmail.com sebagai pengirim, jadi domain sendiri tidak diperlukan (ini menjawab pertanyaan yang tersisa dari T7.1).
- API key bernama auth-service-vercel, akses Restricted, izin hanya Transactional email (All). Kedaluwarsa 8 Desember 2027 atau setelah 90 hari tidak dipakai. Brevo meminta verifikasi nomor telepon sebelum kunci bisa dibuat.
- django-anymail 15.3 beserta paket pendukungnya (requests, urllib3, idna, charset_normalizer, certifi) ditambahkan ke backend/requirements.txt.
- config/settings/production.py memakai anymail.backends.brevo.EmailBackend. BREVO_API_KEY dan DJANGO_DEFAULT_FROM_EMAIL wajib ada; bila kosong, aplikasi gagal start.
- Environment variable di Vercel, hanya Production: BREVO_API_KEY (Sensitive) dan DJANGO_DEFAULT_FROM_EMAIL (tersimpan sebagai Sensitive).
- Komentar di production.py yang menyebut Render sudah diganti ke Vercel.
- Tes pengaturan production diperbarui: dua variabel palsu baru ditambahkan ke environment tes, ditambah tes untuk pengaturan email.

## Temuan

- Email dikirim dari alamat teknis di domain brevosend.com, bukan langsung dari Gmail. Balas-ke tetap ikinkhim1@gmail.com. Brevo memberi peringatan DKIM dan DMARC pada pengirim Gmail karena Brevo tidak bisa menandatangani email atas nama domain Gmail.
- Pada uji ini email masuk Kotak Masuk, bukan Spam. Hasil ini belum tentu sama untuk penerima lain atau di penyedia email lain.
- Email gratis tidak memuat tulisan atau stiker "Sent with Brevo".
- Pratinjau deployment di dashboard Vercel menampilkan Bad Request (400) karena memakai alamat auth-service-amber-beta.vercel.app, yang tidak ada di DJANGO_ALLOWED_HOSTS. Alamat produksi auth-service-auth21.vercel.app bekerja normal.
- Fitur "Activate for API keys" (pembatasan IP) di Brevo tidak dinyalakan, karena IP Vercel berganti-ganti.

## Hal yang terjadi di tengah jalan

Kunci API pertama sempat tampil di tangkapan layar yang dikirim ke percakapan. Kunci itu dihapus di Brevo dan diganti kunci baru, yang disalin lewat ikon salin lalu ditempel langsung ke Vercel tanpa ditampilkan. Pelajaran: halaman "Copy your key now" tidak boleh difoto.

## Hasil uji di production

Diuji dari browser di https://auth-service-afl.pages.dev pada 8 sampai 9 Desember 2026:

- Pendaftaran akun: berhasil.
- Lupa password: pesan yang sama tampil, email datang di Kotak Masuk.
- Atur password baru lewat tautan email: berhasil pada percobaan pertama. Diulang pada 9 Desember dan berhasil lagi.
- Masuk dengan password baru dan melihat Profil: berhasil.
- Ganti password dari halaman Profil: berhasil.

## Belum terjawab

Penyebab penolakan pertama tautan reset password saat UAT (Fase 6) tidak muncul lagi di production dan belum terbukti.

## Sisa

- Beberapa fitur belum diuji di production: ubah nama dan logout.
- Cabang lokal lama style/apply-ruff-format masih bisa dihapus.