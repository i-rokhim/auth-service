# F9.5: uji pendaftaran generik di production

Dikerjakan Sabtu, 19 Desember 2026, mulai pukul 06.39. Tujuannya membuktikan di server production dua hal dari F9.4 (PR #77) yang tes otomatisnya hanya memakai backend email memori: respons pendaftaran yang sama untuk email baru dan email yang sudah terdaftar, dan email pemberitahuan ke pemilik akun lewat Brevo.

## Yang diperiksa lebih dulu

Deployment teratas di dashboard Vercel berstatus Ready, dari cabang `main`, commit `5b2ee9c`, dengan pesan commit F9.4. Jadi kode F9.4 sudah terpasang di production sebelum pengujian.

## Percobaan 1: email yang tidak pasti

Pendaftaran dari https://auth-service-afl.pages.dev/register.html dengan nama "Uji F9.5". Halaman mengalihkan ke halaman masuk dengan pesan "Pendaftaran diterima. Silakan masuk. Jika Anda sudah punya akun, kami sudah mengirim email ke alamat itu." Tidak ada tulisan error di bawah kolom mana pun.

Kolom Email di halaman masuk terisi `ikinkhim1@gmail.com`, tanpa bagian `+uji-f95` yang direncanakan. Tidak diketahui apakah itu isian otomatis peramban atau alamat yang diketik (ingatan penguji: alamat ditempel dari petunjuk pengisian). Pencarian email pemberitahuan di Gmail setelah percobaan ini tidak menemukan apa pun. Hasil ini tidak ditarik kesimpulan: bila alamatnya alias baru, memang tidak ada email, bila alamat Gmail yang akunnya sudah ada, email seharusnya masuk. Karena itu dibuat percobaan 2 yang pasti.

## Percobaan 2: dua pendaftaran berturut-turut

Pendaftaran dua kali berturut-turut dengan nama "Uji F9.5" dan email `ikinkhim1+uji-f95@gmail.com`, alamat diketik sendiri. Pendaftaran kedua pasti memakai email yang sudah terdaftar.

Hasil: kedua kali halaman mengalihkan ke halaman masuk dengan pesan yang sama. Email "Percobaan mendaftar di Auth Service" masuk ke Kotak Masuk (bukan Spam) pukul 06.55, dari Auth Service dengan alamat pengirim teknis di brevosend.com, ditujukan ke alamat alias. Isinya sesuai rancangan: akun dengan email itu sudah ada dan tidak ada akun baru yang dibuat, tautan masuk ke frontend, dan permintaan mengabaikan email bila bukan penerimanya.

## Kesimpulan

- Terbukti di production: pendaftaran dengan email yang sudah terdaftar mengirim email pemberitahuan ke pemilik akun lewat Brevo, dan email itu masuk Kotak Masuk.
- Terbukti dari layar: halaman menampilkan pesan yang sama pada pendaftaran pertama dan kedua.

## Efek samping

Akun uji `ikinkhim1+uji-f95@gmail.com` (nama "Uji F9.5") sekarang ada di database production dan belum dihapus. Catatan T7.10 yang menyebut database hanya berisi satu akun tidak berlaku lagi.

## Belum diketahui

- Apakah percobaan 1 membuat akun baru atau tidak, karena alamat yang diketik tidak diingat.
- Respons tidak dibandingkan byte per byte di server, hanya dari tampilan halaman. Kesamaannya dibuktikan oleh tes otomatis (`test_duplicate_email_gets_same_response_as_new_email`).
- Bahwa email baru tidak memicu email apa pun hanya dibuktikan oleh tes otomatis, tidak diperiksa di production.
- Selisih waktu respons antara email baru (hash password) dan email lama (kirim email) belum diukur.
- Penghapusan akun uji belum dikerjakan.