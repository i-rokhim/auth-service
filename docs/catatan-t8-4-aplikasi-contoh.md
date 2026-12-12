# Catatan T8.4: Aplikasi contoh yang memakai Auth Service

Dikerjakan 11 sampai 12 Desember 2026. Pull request: #69 (kode aplikasi contoh) dan #70 (contoh backend dan catatan ini).

## Hasil

Dua contoh sudah berjalan dan teruji terhadap server production:

- Aplikasi frontend contoh di https://auth-contoh-app.ikinkhim1.workers.dev, dari asal yang berbeda dari frontend Auth Service.
- Skrip backend contoh di `examples/contoh-backend/cek_pengguna.py`.

Keduanya mengikuti `docs/panduan-integrasi.md`, dan pengujian ini membuktikan bagian panduan yang tadinya ditandai belum teruji.

## Aplikasi frontend contoh

Folder `examples/contoh-app`: `index.html`, `app.js`, `style.css`, dan `_headers`. Satu halaman: formulir masuk, lalu data pengguna (email, nama, role) yang diambil dari `GET /profile/` dengan access token, penukaran refresh token bila 401, dan tombol keluar yang mencabut refresh token. Skrip dan gaya ada di file sendiri, data pengguna dipasang lewat `textContent`, dan `_headers` memasang CSP yang ketat dengan `connect-src` hanya ke backend Vercel.

### Memasang situs kedua

- Menu **Create application** yang tampil di layar pada 12 Desember 2026 berisi empat pilihan: From Git repository (dengan submenu Continue with Artifacts, GitHub, dan GitLab), Start with Hello World!, Select a template, dan Upload your static files. Tidak ada pilihan bernama Pages di menu itu. Catatan T7.6 menyebut ada tautan kecil "Continue to Pages" untuk alur lama; tautan itu tidak dicari di sini, jadi belum diketahui apakah masih ada.
- Jalur **From Git repository** membuka halaman bertuliskan "Configure your Worker project", yaitu Worker yang dibangun dari repo. Perintah deploy yang dibutuhkan untuk repo ini tidak kita ketahui, jadi jalur itu tidak dilanjutkan dan tidak ada yang di-deploy.
- Dipakai **Upload your static files**: keempat file diseret satu per satu (bukan foldernya) supaya `index.html` dan `_headers` berada di akar situs. Nama Worker `auth-contoh-app`, sehingga alamatnya `auth-contoh-app.ikinkhim1.workers.dev`. Bagian `ikinkhim1` berasal dari subdomain akun Cloudflare dan terlihat di alamat.
- Pengunggahan ini manual: situs tidak ikut berubah bila file di repo berubah, dan harus diunggah ulang.
- Header dari `_headers` terbukti terbaca di server: `content-security-policy`, `permissions-policy`, `referrer-policy`, `x-content-type-options`, dan `x-frame-options` tampil dengan nilai yang sama seperti file.

### Mendaftarkan asal baru di backend

`DJANGO_CORS_ALLOWED_ORIGINS` di Vercel diubah menjadi dua asal, dipisah koma tanpa spasi: `https://auth-service-afl.pages.dev,https://auth-contoh-app.ikinkhim1.workers.dev`. Perubahan baru berlaku setelah deployment baru, yang dibuat dengan Redeploy dari deployment production yang ada. Membuka nilai variabel dan menyimpannya meminta kode verifikasi 6 angka ke email.

Bukti di server (pemeriksaan awal CORS): asal baru menerima `access-control-allow-origin` dengan nilai asalnya, sedangkan asal asing (`https://jahat.example.com`) tidak menerima header itu.

## Hasil uji

| Pengujian | Hasil |
|---|---|
| Dari `localhost:5174` sebelum asalnya didaftarkan | Diblokir CORS, sesuai harapan |
| Masuk dari aplikasi contoh | Berhasil, tampil email, nama, dan role dari `profile/` |
| Console pada aplikasi contoh | Tanpa pesan CORS atau CSP, hanya `favicon.ico` 404 |
| Keluar lalu F5 | Formulir masuk tetap tampil, tidak masuk lagi |
| Skrip backend: token sah | Diterima, email dan role tampil |
| Skrip backend: token ngawur | Ditolak |
| Skrip backend: keluar | 204 |
| Skrip backend: refresh sesudah keluar | 401, token dicabut |

## Hal yang terjadi di tengah jalan

- Server uji lokal di port 5174 sempat dijalankan dari folder utama proyek, sehingga yang tampil adalah daftar seluruh folder proyek (termasuk `.git`). Server hanya terbuka di 127.0.0.1 (komputer sendiri) dan dihentikan, lalu dijalankan ulang dari `examples/contoh-app`. Pelajaran: periksa ujung prompt sebelum menjalankan server.
- `index.html` sempat tersimpan di `examples`, bukan di `examples/contoh-app`, dan dipindahkan.
- Password uji terlupa, dan diatur ulang lewat Lupa password di frontend Auth Service. Aplikasi contoh sengaja tidak punya halaman lupa password, yang sekaligus menunjukkan batasan di panduan: tautan reset hanya mengarah ke satu frontend.
- Teks hasil `git status` sempat tertempel ke terminal sebagai perintah. PowerShell menolaknya tanpa mengubah apa pun. Pelajaran: salin hanya perintah, bukan teks hasil.

## Belum teruji

- Aplikasi contoh dipasang dengan unggahan manual, bukan dari repo, jadi belum ada pemasangan otomatis untuk aplikasi kedua.
- Contoh backend hanya dicoba terhadap server production dari komputer sendiri, bukan dari server hosting.
- Header keamanan di frontend Auth Service yang asli (selain CSP) belum dibaca satu per satu dari server.
- Apakah jalur Pages lama masih tersedia di dashboard Cloudflare belum dicari.