# Catatan T7.1: pengecekan paket gratis

Dicek pada 5 Desember 2026. Tugas T7.1 (Fase 7): memastikan layanan gratis yang direncanakan masih bisa dipakai, mencatat batasannya, dan menyiapkan alternatif gratis.

## Ringkasan

Semua komponen rencana masih tersedia gratis: Render (backend), Neon (database), Cloudflare Pages (frontend), dan Brevo (email). Tidak ada yang perlu diganti sekarang. Ada beberapa batasan yang memengaruhi tugas Fase 7 berikutnya, dicatat di bagian "Dampak ke tugas Fase 7".

## Render (backend, web service Free)

- 750 jam instance gratis per bulan untuk satu workspace. Satu layanan yang menyala sebulan penuh cukup. Jika jam habis, semua layanan gratis disuspend sampai awal bulan berikutnya.
- Layanan tidur setelah 15 menit tanpa lalu lintas masuk dan butuh sekitar 1 menit untuk bangun saat ada request.
- Filesystem sementara: isinya hilang saat deploy ulang, restart, atau tidur. SQLite tidak cocok di sini.
- Render bisa me-restart layanan gratis kapan saja.
- Tidak ada akses shell (SSH atau Dashboard), tidak bisa menjalankan one-off job, tidak ada persistent disk, dan hanya satu instance.
- Lalu lintas keluar ke port SMTP 25, 465, dan 587 diblokir untuk layanan gratis (berlaku sejak 26 September 2025). Port 25 diblokir di semua paket. HTTPS (port 443) tidak diblokir, jadi pengiriman email lewat HTTP API tetap bisa.
- Layanan gratis yang memulai lalu lintas keluar yang sangat tinggi bisa disuspend. Akses ke database eksternal termasuk jenis lalu lintas ini, tetapi trafik proyek ini kecil.
- HTTPS (sertifikat TLS terkelola), custom domain, dan log stream tersedia.
- Database Render Postgres gratis kedaluwarsa 30 hari setelah dibuat, jadi tidak dipakai. Database memakai Neon.
- Acuan harga paket berbayar terendah (tidak dipakai): web service Starter sekitar 7 USD per bulan.

## Neon (PostgreSQL, paket Free)

- Tanpa batas waktu dan tanpa kartu kredit.
- 100 proyek, 10 branch per proyek.
- 1 GB penyimpanan per proyek (maksimal 20 GB total). Jika lewat 1 GB, penulisan yang menambah data gagal. Tidak ada tagihan kelebihan di paket Free.
- 100 CU-jam compute per proyek per bulan, autoscaling sampai 2 CU. Cukup untuk compute 0,25 CU yang menyala sekitar 400 jam sebulan.
- Scale to zero setelah 5 menit tidak aktif, dan tidak bisa dimatikan di paket Free. Request pertama setelah idle bisa sedikit lebih lambat.
- Transfer jaringan publik 5 GB per bulan.
- Naik ke paket Launch tidak mengubah connection string.

## Cloudflare Pages (frontend, paket Free)

- Situs, request, dan bandwidth tidak dibatasi (kebijakan penggunaan wajar berlaku).
- 500 build per bulan, 1 build sekaligus, build dihentikan setelah 20 menit.
- Maksimal 20.000 file per situs dan 25 MiB per file.
- 100 custom domain per proyek dan 100 proyek per akun.
- File _headers maksimal 100 aturan.
- Frontend ini HTML statis tanpa langkah build, jadi 500 build per bulan lebih dari cukup.

## Brevo (email production, paket Free)

- 300 email per hari, tanpa batas waktu dan tanpa kartu kredit. Batas harian di-reset tiap hari dan tidak diakumulasi.
- Pengiriman lewat REST API (HTTPS port 443), sehingga tidak terkena blokir SMTP Render.
- Alamat pengirim harus diverifikasi lebih dulu (dikerjakan di T7.7).
- Brevo menyebut email dari paket Free selalu memuat stiker "Sent with Brevo". Apakah ini muncul di email reset password diperiksa di T7.7.
- Data disimpan di server Eropa (Prancis dan Jerman).
- 300 email per hari jauh di atas kebutuhan proyek ini.

## Dampak ke tugas Fase 7

1. T7.3 dan T7.5: Render gratis tidak punya shell dan tidak bisa menjalankan one-off job, jadi migrasi pertama ke Neon dijalankan dari komputer sendiri dengan DATABASE_URL yang menunjuk ke Neon (T7.3). Cara menjalankan migrasi untuk deploy berikutnya diputuskan di T7.5.
2. T7.7: email lewat Brevo API sudah sesuai karena SMTP diblokir. Verifikasi alamat pengirim dikerjakan lebih dulu.
3. T7.8: Render gratis hanya satu instance, tetapi gunicorn bisa memakai beberapa worker dan cache memori hilang saat restart atau tidur. Pilihan cache bersama diputuskan di T7.8.
4. T7.9: file _headers di Cloudflare Pages (maksimal 100 aturan) menjadi kandidat tempat header CSP. Dipastikan di T7.9.
5. Risiko R9: dua layanan bisa tidur sekaligus (Render sekitar 1 menit untuk bangun, Neon scale to zero setelah 5 menit). Request pertama setelah lama diam bisa lebih lambat dari target di bawah 1 detik, dan ini dicatat di dokumentasi sebagai batasan paket gratis.
6. Risiko R6: pengecekan ini dilakukan jauh lebih awal dari jadwal (1 Maret 2027). Jika jarak ke T7.5 lebih dari 4 minggu, halaman pricing dicek ulang sebelum deploy.

## Alternatif gratis (cadangan)

| Komponen | Utama | Cadangan | Catatan |
| --- | --- | --- | --- |
| Backend | Render Free | PythonAnywhere Beginner, Google Cloud Run | PythonAnywhere: 1 web app, 100 CPU-detik per hari, internet keluar terbatas, tanpa custom domain, web app yang tidak dipakai kedaluwarsa dalam 1 bulan. Perlu dicek apakah Neon dan Brevo bisa dijangkau dari akun gratisnya. Cloud Run punya tingkat 0 USD tetapi butuh akun penagihan. |
| Backend (tidak dipilih) | - | Railway, Fly.io, Heroku, Koyeb | Railway hanya percobaan 30 hari lalu kredit 1 USD per bulan. Fly.io dan Heroku tidak punya paket gratis. Koyeb dilaporkan tidak gratis untuk akun baru. |
| Database | Neon Free | Supabase Free | Supabase: 500 MB per proyek, 2 proyek aktif, dijeda jika tidak aktif. |
| Frontend | Cloudflare Pages | Render Static Site, Netlify Free | Netlify: 100 GB bandwidth dan 300 menit build per bulan. |
| Email | Brevo | Resend Free | Resend: 100 email per hari dan 3.000 per bulan. Syarat verifikasi pengirim dicek bila dipakai. |

Sumber utama (situs resmi) dipakai untuk Render, Neon, Cloudflare, dan Brevo. Bagian alternatif memakai sumber sekunder, jadi dicek ulang di situs resminya sebelum dipakai.

## Sumber (dicek 5 Desember 2026)

- https://render.com/docs/free
- https://render.com/changelog/free-web-services-will-no-longer-allow-outbound-traffic-to-smtp-ports
- https://render.com/articles/can-i-send-email-over-smtp-from-render
- https://neon.com/faqs/free-plan-limits-and-quotas
- https://neon.com/docs/introduction/plans
- https://developers.cloudflare.com/pages/platform/limits/
- https://help.brevo.com/hc/en-us/articles/208580669-FAQs-What-are-the-sending-limits-for-the-Free-plan
- https://www.brevo.com/features/email-api/
- https://dev.to/vikasprogrammer/cheapest-python-hosting-for-flask-and-fastapi-7-hosts-compared-3o8k
- https://fly.io/learn/python-hosting/
- https://render.com/hosting/python