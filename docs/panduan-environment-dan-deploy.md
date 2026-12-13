# Panduan variabel environment dan deploy ulang

Untuk yang akan mengubah pengaturan atau men-deploy ulang Auth Service. Semua langkah di bawah berasal dari yang sudah dikerjakan dan diuji di server versi 1, kecuali yang disebut di bagian "Belum teruji".

## Gambaran

| Bagian | Hosting | Cara berubah |
|---|---|---|
| Backend | Vercel (paket Hobby), Root Directory `backend`, preset Django, Python 3.14 | Setiap merge ke `main` memicu deploy production otomatis |
| Database | Neon (branch production, koneksi langsung, region Singapore) | Migrasi dijalankan dari komputer sendiri |
| Frontend | Cloudflare Pages, build output directory `frontend`, tanpa build command | Setiap commit ke `main` memicu build otomatis |
| Email | Brevo lewat API | Kunci API dan alamat pengirim di Vercel |

Vercel tidak punya shell dan Cloudflare Pages tidak punya variabel environment untuk proyek ini. Semua rahasia hanya ada di dashboard Vercel.

## Variabel environment di Vercel

Semuanya diisi di Vercel, **Settings → Environment Variables**, kecuali disebut lain. Yang berikon gembok nilainya tersembunyi setelah disimpan.

| Variabel | Environment | Keterangan |
|---|---|---|
| `DJANGO_SETTINGS_MODULE` | Production dan Preview | `config.settings.production`. Tanpa ini Django memakai pengaturan development. |
| `DJANGO_SECRET_KEY` | Production | Kunci acak, rahasia. Wajib. |
| `DATABASE_URL` | Production | Koneksi langsung ke Neon (tanpa `-pooler`). Rahasia, wajib. |
| `DJANGO_ALLOWED_HOSTS` | Production | Nama host backend: `auth-service-auth21.vercel.app`. Alamat lain (misalnya alamat deployment khusus) dijawab 400. |
| `DJANGO_CORS_ALLOWED_ORIGINS` | Production | Asal frontend yang boleh memanggil API, dipisah koma tanpa spasi, memakai https dan tanpa garis miring di akhir. |
| `DJANGO_FRONTEND_URL` | Production | Alamat frontend untuk tautan di email reset password. Wajib. |
| `BREVO_API_KEY` | Production | Kunci API Brevo, dibatasi hanya ke email transaksional. Rahasia, wajib. |
| `DJANGO_DEFAULT_FROM_EMAIL` | Production | Alamat pengirim yang sudah Verified di Brevo. Wajib. |
| `DJANGO_SECURE_SSL_REDIRECT` | Production | Opsional. Bawaannya `True`. |

Aturan penting:

- Variabel yang wajib dibaca dengan `os.environ[...]`. Bila salah satu tidak ada, aplikasi **sengaja gagal start** (KeyError) supaya kesalahan terlihat saat deploy, bukan diam-diam di pemakaian.
- Rahasia (`DJANGO_SECRET_KEY`, `DATABASE_URL`, `BREVO_API_KEY`) tidak boleh ada di repo, di deskripsi pull request, di catatan, atau di chat. Nilai yang bukan rahasia (alamat frontend, asal CORS) memakai jenis yang bisa dibaca lagi di dashboard supaya masalah CORS mudah diperiksa.
- Nilai di dashboard hanya berlaku untuk **deployment baru**. Mengubah variabel tidak mengubah deployment yang sudah berjalan.
- Membuka atau menyimpan nilai di Vercel meminta kode verifikasi 6 angka yang dikirim ke email akun. Kode itu tidak dikirim ke tempat lain.

Daftar lengkap contoh untuk komputer sendiri ada di `backend/.env.example`.

## Pengaturan di dashboard Vercel yang bukan variabel

Beberapa pengaturan penting hanya ada di dashboard, tidak di repo, jadi tidak ikut terbawa bila proyek Vercel dibuat ulang. Pengaturan ini harus diulang di proyek baru.

| Pengaturan | Nilai | Letak | Alasan |
|---|---|---|---|
| Function Region | `sin1` (Singapore, Asia Pacific) | Settings → Functions → Function Regions | Wilayah bawaan proyek baru adalah `iad1` (Washington D.C.), jauh dari Neon di Singapura. Dengan `iad1`, login butuh sekitar 4 sampai 5 detik; dengan `sin1`, sekitar 1 detik (F9.1). Paket Hobby hanya boleh satu wilayah. |
| Vercel Authentication (Deployment Protection) | Mati | Settings → Deployment Protection | API harus bisa dipanggil publik dari frontend. Perlindungan ada di Django (JWT, pembatas laju). |
| Ignored Build Step | Only build production | Settings → Git | Pull request tidak memicu build preview, karena hanya Production yang punya variabel rahasia. |

Perubahan wilayah fungsi, seperti variabel, baru berlaku setelah deployment baru (Redeploy). Wilayah yang sedang dipakai bisa dibaca dari header `X-Vercel-Id` (`curl.exe -sI <alamat backend>/api/v1/auth/profile/`): bagian kedua dari `sin1::sin1::...` adalah wilayah fungsi.

## Mengubah variabel

1. Vercel → proyek `auth-service` → **Settings → Environment Variables**.
2. Pada barisnya, klik titik tiga (**⋯**) → **Edit**, ubah nilai, pastikan environment tetap **Production**, lalu **Save**. Masukkan kode 6 angka bila diminta.
3. **Deployments** → pada deployment production paling atas, titik tiga → **Redeploy** → konfirmasi. Tunggu status **Ready** (sekitar 20 detik).
4. Periksa hasilnya (bagian "Memeriksa sesudah deploy").

## Menambah frontend lain (asal CORS baru)

Contohnya saat aplikasi lain memakai Auth Service (lihat `docs/panduan-integrasi.md`):

1. Tambahkan alamat frontend baru ke `DJANGO_CORS_ALLOWED_ORIGINS`, dipisah koma tanpa spasi. Contoh: `https://auth-service-afl.pages.dev,https://auth-contoh-app.ikinkhim1.workers.dev`.
2. Redeploy (langkah 3 di atas).
3. Bila frontend baru memakai CSP, tambahkan `https://auth-service-auth21.vercel.app` ke `connect-src`.

Tautan reset password tetap mengarah ke satu frontend, yaitu `DJANGO_FRONTEND_URL`.

## Deploy rutin

- **Backend:** merge pull request ke `main`, lalu Vercel membuat deployment production otomatis. Build preview untuk pull request sengaja dilewati (Ignored Build Step "Only build production"), jadi status Vercel di pull request berbunyi "Canceled by Ignored Build Step". Itu normal.
- **Frontend:** merge ke `main` juga memicu build Cloudflare Pages. Alamat backend ditulis langsung di `frontend/js/api.js` (localhost memakai backend lokal, selain itu backend Vercel), karena frontend tidak punya langkah build untuk menyuntik variabel. Header keamanan dan CSP ada di `frontend/_headers`.
- **Urutan kerja bila pull request membutuhkan variabel baru:** buat variabelnya di Vercel **lebih dulu**, baru gabungkan pull request. Bila digabung lebih dulu, deploy production gagal karena variabelnya belum ada.

## Migrasi dan tabel cache dari komputer sendiri

Vercel tidak punya shell, dan perintah migrasi sengaja tidak ditaruh di perintah build supaya database production tidak berubah di setiap deploy. Jalankan dari komputer sendiri bila ada migrasi baru atau tabel baru:

1. Terminal 3, folder `backend`, virtual environment aktif. Isi variabel sementara dengan nilai palsu (hanya berlaku di jendela itu):

```powershell
$env:DJANGO_SETTINGS_MODULE = "config.settings.production"; $env:DJANGO_SECRET_KEY = "kunci-sementara-hanya-untuk-migrasi"; $env:DJANGO_FRONTEND_URL = "https://auth-service-afl.pages.dev"; $env:BREVO_API_KEY = "kunci-sementara"; $env:DJANGO_DEFAULT_FROM_EMAIL = "sementara@example.com"
```

2. Isi `DATABASE_URL` dari clipboard. **Urutannya penting**: tempel perintah di bawah ke terminal **lebih dulu** (jangan tekan Enter), baru salin connection string, karena menyalin perintah dari tempat lain menimpa clipboard dan perintahnya akan membaca dirinya sendiri.

```powershell
$env:DATABASE_URL = (Get-Clipboard).Trim(); $env:DATABASE_URL.StartsWith("postgres"); ([uri]$env:DATABASE_URL).Host
```

3. Di dashboard Neon: branch **production** → **Connect** → matikan **Connection pooling** → salin connection string dengan ikon salin (tunggu tanda ceklis). Pindah ke terminal dengan Alt+Tab, **tanpa mengklik atau menyorot isi terminal**, lalu tekan Enter.
4. Hasil yang benar: baris pertama `True`, lalu nama host berakhiran `neon.tech` tanpa `-pooler`. Bila `False`, jangan lanjut: bersihkan variabel dan ulangi dari langkah 2.
5. Jalankan yang dibutuhkan:

```powershell
python manage.py migrate
python manage.py createcachetable
```

`createcachetable` membuat tabel `throttle_cache` untuk pembatas laju dan hanya perlu sekali. Perintah ini aman diulang (menjawab bahwa tabel sudah ada).

6. Bersihkan variabel dan clipboard:

```powershell
Remove-Item Env:DATABASE_URL, Env:DJANGO_SETTINGS_MODULE, Env:DJANGO_SECRET_KEY, Env:DJANGO_FRONTEND_URL, Env:BREVO_API_KEY, Env:DJANGO_DEFAULT_FROM_EMAIL; Set-Clipboard -Value "kosong"
```

Jangan menampilkan connection string di layar, di foto layar, atau di chat. Jangan menyalin hal lain di terminal sesudahnya.

## Memeriksa sesudah deploy

Dari terminal, tanpa rahasia apa pun:

```powershell
curl.exe -s -w "`nstatus: %{http_code}`n" https://auth-service-auth21.vercel.app/api/v1/auth/profile/
```

Hasil yang benar: `{"detail":"Authentication credentials were not provided."}` dan `status: 401`. Itu membuktikan aplikasi hidup, memakai pengaturan production, dan menjawab.

Header frontend (CSP dan lainnya):

```powershell
curl.exe -sI https://auth-service-afl.pages.dev/
```

Hasil yang benar: `HTTP/... 200` dan baris `content-security-policy: default-src 'none'; ...`.

CORS, untuk asal yang baru didaftarkan (ganti alamat asal sesuai kebutuhan):

```powershell
curl.exe -s -i -X OPTIONS -H "Origin: https://auth-service-afl.pages.dev" -H "Access-Control-Request-Method: POST" -H "Access-Control-Request-Headers: content-type" https://auth-service-auth21.vercel.app/api/v1/auth/login/ | Select-String -Pattern "HTTP/|access-control-allow-origin"
```

Hasil yang benar: `200` dan `Access-Control-Allow-Origin` berisi asal itu. Dengan asal yang tidak terdaftar, baris `Access-Control-Allow-Origin` tidak ada.

Dari browser: buka frontend, masuk dengan akun yang ada, dan lihat Console. Tidak boleh ada pesan CORS atau "Content Security Policy" (error `favicon.ico` 404 pada situs contoh bisa diabaikan).

## Masalah yang pernah terjadi dan penyebabnya

| Gejala | Penyebab | Cara mengatasi |
|---|---|---|
| Deploy production **Error** setelah merge | Variabel wajib belum ada | Buat variabelnya di Vercel, lalu Redeploy |
| Bad Request (400) di alamat deployment khusus atau di pratinjau Vercel | Host itu tidak ada di `DJANGO_ALLOWED_HOSTS` | Normal untuk alamat selain `auth-service-auth21.vercel.app` |
| Browser memblokir permintaan dengan alasan CORS | Asal belum ada di `DJANGO_CORS_ALLOWED_ORIGINS`, atau belum Redeploy | Tambahkan asal, lalu Redeploy |
| Respons 429 | Pembatas laju per alamat IP (masuk 5 per menit, daftar 10 per jam, minta reset 5 per jam) | Tunggu, jangan mengulang percobaan |
| Setiap panggilan dari luar dijawab "Protected by Vercel Authentication" | Deployment Protection Vercel aktif | Dimatikan di T7.5 supaya API bisa dipanggil publik. Perlindungan ada di Django |
| Login selalu lambat (sekitar 4 sampai 5 detik, bukan hanya permintaan pertama) | Fungsi berjalan di `iad1` (Washington D.C.), jauh dari Neon di Singapura | Pindahkan Function Region ke `sin1` lalu Redeploy (F9.1) |
| Permintaan pertama sesudah lama diam lebih lambat | Vercel dan database Neon bangun dari tidur (Neon tidur setelah 5 menit tanpa aktivitas) | Wajar. Selisihnya kecil (sekitar 0,4 detik pada pengukuran F9.1) |
| `DATABASE_URL` yang disalin tidak terbaca (`False`) | Clipboard tertimpa perintah yang disalin dari chat | Ulangi dengan urutan di bagian migrasi |
| Server uji lokal menampilkan daftar seluruh folder proyek | Server dijalankan dari folder utama | Hentikan (Ctrl+C), jalankan dari folder yang dimaksud |

## Batasan versi 1

- Paket Hobby Vercel untuk pemakaian pribadi non-komersial, dan hanya satu wilayah fungsi. Backend berjalan sebagai fungsi serverless, jadi cache di memori tidak bertahan antar permintaan. Itu sebabnya cache pembatas laju disimpan di tabel database.
- Mengganti variabel tidak otomatis memicu deployment baru, dan setiap perubahan butuh Redeploy.
- Aplikasi contoh di `examples/contoh-app` dipasang manual dengan unggah file di Cloudflare. Situs itu tidak ikut berubah bila file di repo berubah.

## Belum teruji

- Mengganti `DJANGO_SECRET_KEY`. Karena token ditandatangani dengan kunci ini, mengganti kunci kemungkinan membuat semua token yang beredar tidak sah dan semua pengguna harus masuk lagi. Ini kesimpulan dari kode, belum dicoba.
- Mengganti `BREVO_API_KEY` (membuat kunci baru di Brevo, menempel di Vercel, Redeploy, lalu menghapus kunci lama) dan mengganti password role di Neon lalu memperbarui `DATABASE_URL`.
- Rollback lewat tombol **Instant Rollback** di Vercel dan rollback di Cloudflare Pages.
- Menjalankan langkah setup dari awal di komputer bersih (README).

## Dokumen terkait

- `README.md`: menjalankan di komputer sendiri dan ringkasan variabel.
- `docs/catatan-t7-3-database-neon.md`, `catatan-t7-5-deploy-vercel.md`, `catatan-t7-6-frontend-cloudflare.md`, `catatan-t7-7-email-brevo.md`, `catatan-t8-4-aplikasi-contoh.md`, `catatan-f9-1-wilayah-fungsi-vercel.md`: riwayat dan alasan di balik tiap pengaturan.
- `docs/panduan-integrasi.md`: memasang Auth Service ke aplikasi lain.