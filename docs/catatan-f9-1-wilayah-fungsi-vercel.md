# Catatan F9.1: waktu respons dan wilayah fungsi Vercel

Dikerjakan 13 Desember 2026. Tugas pertama Fase 9, dipilih untuk menjawab risiko R9 (permintaan pertama lambat) yang dijanjikan diukur di T7.10 tetapi belum pernah dikerjakan.

## Ringkasan

Login di production lambat setiap kali, bukan hanya pada permintaan pertama. Penyebabnya, fungsi Django berjalan di Washington D.C. (`iad1`) sedangkan database Neon ada di Singapura. Setelah wilayah fungsi dipindah ke Singapura (`sin1`), login yang hangat turun dari sekitar 4,3 sampai 5,1 detik menjadi sekitar 1,1 sampai 1,3 detik.

## Cara mengukur

`curl.exe` dengan `-w "%{http_code} %{time_total}s"` dari komputer di Balikpapan, tiga permintaan per jenis. Waktu total termasuk penyambungan TLS. Dua jenis permintaan:

- `GET /api/v1/auth/profile/` tanpa token: dijawab 401 tanpa menyentuh database, jadi mengukur fungsi saja.
- `POST /api/v1/auth/login/` dengan akun yang tidak ada: dijawab 401 setelah menyentuh database (pembatas laju dan pencarian akun). Hanya tiga permintaan per putaran karena batas masuk 5 per menit.

## Hasil sebelum perubahan (fungsi di `iad1`)

| Permintaan | Waktu |
|---|---|
| Profil, hangat | 2,60 detik (pertama), lalu 0,80 dan 0,72 |
| Login, hangat | 5,13, 4,54, dan 4,32 detik |
| Login, pertama sesudah diam 10 menit | 4,80 detik, lalu 4,36 detik |

Header `X-Vercel-Id: sin1::iad1::...` menunjukkan permintaan masuk lewat Singapura tetapi fungsi dijalankan di `iad1`. Dokumentasi Vercel menyebut `iad1` sebagai wilayah bawaan fungsi untuk semua proyek baru, dan paket Hobby dibatasi satu wilayah.

Bangun dari tidur bukan penyebab utamanya: permintaan pertama sesudah diam 10 menit hanya sekitar 0,4 detik lebih lambat dari permintaan hangat.

## Perubahan

Di dashboard Vercel: **Settings → Functions → Function Region**, wilayah diubah dari `iad1` ke `sin1` (Asia Pacific), lalu Redeploy (perubahan baru berlaku setelah deployment baru). Pengaturan ini ada di dashboard, bukan di repo, jadi tidak ikut terbawa bila proyek Vercel dibuat ulang. Di proyek baru, wilayahnya kembali ke `iad1`.

Terbukti dari server sesudahnya: `X-Vercel-Id: sin1::sin1::...`.

## Hasil sesudah perubahan (fungsi di `sin1`)

| Permintaan | Waktu |
|---|---|
| Profil, hangat | 1,01 detik (pertama), lalu 0,49 dan 0,53 |
| Login, hangat | 2,48 detik (pertama), lalu 1,33 dan 1,07 |

## Yang belum diketahui

- Sisa sekitar satu detik pada login belum diselidiki. Sebagian mungkin berasal dari jarak komputer pengukur ke server, dan sebagian mungkin dari penghitungan hash password.
- Permintaan pertama sesudah diam lama **tidak diukur ulang** sesudah perubahan. Sebelum perubahan, selisihnya kecil (sekitar 0,4 detik).
- Pengukuran hanya satu putaran, tiga permintaan per jenis, dari satu lokasi. Angka-angkanya menunjukkan arah dan urutan besar, bukan nilai yang pasti.
- Batas lain paket Hobby Vercel (durasi fungsi, koneksi database dari banyak instance) tetap belum diperiksa.

## Status R9

Terjawab sebagian: permintaan pertama sesudah diam tidak jauh lebih lambat, tetapi login lambat setiap kali, dan penyebab utamanya sudah ditemukan dan diperbaiki dengan memindahkan wilayah fungsi.