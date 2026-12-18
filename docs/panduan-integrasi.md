# Panduan integrasi: memasang Auth Service ke aplikasi baru

Panduan untuk pengembang aplikasi lain yang ingin memakai Auth Service sebagai layanan login. Semua alamat dan perilaku di bawah sudah diperiksa di server versi 1, kecuali yang disebut di bagian "Yang belum teruji".

- Backend: https://auth-service-auth21.vercel.app
- Dokumentasi interaktif: https://auth-service-auth21.vercel.app/api/docs/
- Semua endpoint diawali `/api/v1/auth/`

## Gambaran singkat

Auth Service mengurus daftar, masuk, profil, ganti password, dan reset password. Aplikasi Anda tidak menyimpan password. Aplikasi Anda hanya menyimpan dua token yang diberikan Auth Service dan mengirimkannya setiap kali perlu tahu siapa penggunanya.

| Token | Berlaku | Fungsi |
|---|---|---|
| Access token | 15 menit | Dikirim di header `Authorization: Bearer <access>` pada setiap permintaan |
| Refresh token | 7 hari | Ditukar dengan access token baru lewat `token/refresh/` |

## Langkah 1: daftarkan asal frontend Anda

Browser hanya mengizinkan frontend memanggil Auth Service bila asalnya terdaftar (CORS). Asal yang tidak terdaftar ditolak pada pemeriksaan awal.

1. Di dashboard Vercel milik Auth Service, tambahkan asal frontend Anda ke `DJANGO_CORS_ALLOWED_ORIGINS`. Daftar dipisah koma, memakai `https`, tanpa garis miring di akhir. Contoh: `https://auth-service-afl.pages.dev,https://app-anda.pages.dev`.
2. Setiap perubahan variabel butuh deployment baru di Vercel.
3. Bila frontend Anda memakai Content Security Policy, izinkan Auth Service di `connect-src`: `connect-src 'self' https://auth-service-auth21.vercel.app`.

Cookie tidak dipakai. Token dikirim di header, jadi tidak perlu pengaturan kredensial CORS.

## Langkah 2: alur dari sisi frontend

Contoh JavaScript biasa. Pola yang sama dipakai frontend Auth Service sendiri (`frontend/js/auth.js` dan `frontend/js/api.js`).

```javascript
const BASE_URL = 'https://auth-service-auth21.vercel.app/api/v1';

// Masuk: simpan token, kembalikan data pengguna.
async function login(email, password) {
  const response = await fetch(`${BASE_URL}/auth/login/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password }),
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.detail || 'Gagal masuk.');
  }
  localStorage.setItem('access', data.access);
  localStorage.setItem('refresh', data.refresh);
  return data.user;
}

// Tukar refresh token dengan access token baru.
async function renewAccess() {
  const refresh = localStorage.getItem('refresh');
  if (!refresh) {
    return false;
  }
  const response = await fetch(`${BASE_URL}/auth/token/refresh/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh }),
  });
  if (!response.ok) {
    return false;
  }
  const data = await response.json();
  localStorage.setItem('access', data.access);
  return true;
}

// Panggil endpoint yang butuh login. Bila 401, tukar token sekali lalu ulangi.
async function callApi(path, options = {}) {
  const send = () =>
    fetch(`${BASE_URL}${path}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${localStorage.getItem('access')}`,
      },
    });
  let response = await send();
  if (response.status === 401 && (await renewAccess())) {
    response = await send();
  }
  return response;
}

// Keluar: cabut refresh token di server, lalu hapus token di browser.
async function logout() {
  await callApi('/auth/logout/', {
    method: 'POST',
    body: JSON.stringify({ refresh: localStorage.getItem('refresh') }),
  });
  localStorage.removeItem('access');
  localStorage.removeItem('refresh');
}
```

Aturan yang perlu diikuti:

- Pesan galat dari server ditampilkan apa adanya. Pada 400, pesan dikelompokkan per kolom, misalnya `{"password": ["This password is too common."]}`. Pada 401 login, bentuknya `{"detail": "..."}`.
- Pendaftaran selalu dijawab sama (201 dengan `detail`), baik email baru maupun email yang sudah terdaftar, dan tidak mengembalikan data pengguna. Aplikasi Anda tidak bisa dan tidak perlu membedakannya. Setelah pendaftaran, arahkan pengguna ke halaman masuk, dan tampilkan pesan netral seperti "Pendaftaran diterima. Silakan masuk. Jika Anda sudah punya akun, kami sudah mengirim email ke alamat itu."
- Bila penukaran refresh token gagal, hapus token dan arahkan pengguna ke halaman masuk.
- Jangan menaruh token di alamat (URL) atau di log.

## Langkah 3: ringkasan endpoint

| Metode | Alamat | Perlu token | Isi permintaan | Respons sukses |
|---|---|---|---|---|
| POST | `register/` | Tidak | `email`, `name`, `password` | 201, `detail` (pesan sama untuk email baru dan email yang sudah terdaftar) |
| POST | `login/` | Tidak | `email`, `password` | 200, `access`, `refresh`, `user` |
| POST | `token/refresh/` | Tidak | `refresh` | 200, `access` baru |
| POST | `logout/` | Ya | `refresh` | 204 |
| GET | `profile/` | Ya | tidak ada | 200, `id`, `email`, `name`, `role` |
| PATCH | `profile/` | Ya | `name` | 200, data pengguna |
| POST | `password/change/` | Ya | `old_password`, `new_password` | 204 |
| POST | `password/reset/request/` | Tidak | `email` | 200 (selalu sama) |
| POST | `password/reset/confirm/` | Tidak | `uid`, `token`, `new_password` | 200 |

Kode galat yang mungkin: 400 (data tidak valid), 401 (login salah atau token tidak sah), 429 (terlalu banyak permintaan). Contoh lengkap ada di `/api/docs/`.

## Langkah 4: backend Anda memeriksa pengguna

Bila aplikasi Anda punya backend sendiri, jangan memeriksa token sendiri. Token ditandatangani dengan kunci rahasia milik Auth Service, dan kunci itu tidak boleh dibagikan. Cara yang disarankan: backend Anda menanyakan ke Auth Service lewat `GET /api/v1/auth/profile/` dengan token yang diterimanya.

```python
import requests

AUTH_URL = "https://auth-service-auth21.vercel.app/api/v1/auth"


def current_user(access_token):
    """Kembalikan data pengguna bila token sah, atau None."""
    response = requests.get(
        f"{AUTH_URL}/profile/",
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=5,
    )
    if response.status_code == 200:
        return response.json()
    return None
```

Hasil yang sudah teruji di server:

- Tanpa token: 401 dengan `{"detail": "Authentication credentials were not provided."}`.
- Token tidak sah: 401 dengan `{"detail": "Given token not valid for any token type", "code": "token_not_valid", ...}`.
- Token sah: 200 dengan `id`, `email`, `name`, `role`.

Beberapa saran:

- Beri `timeout` pada panggilan ini, dan perlakukan galat jaringan sebagai gagal masuk, bukan lolos.
- Endpoint `profile/` tidak dibatasi laju, tetapi hindari memanggilnya pada setiap permintaan bila lalu lintas tinggi. Simpan hasilnya sebentar (maksimal sekitar satu menit).
- Permintaan pertama setelah lama tidak dipakai bisa lebih lambat, karena database Neon menidurkan komputenya setelah 5 menit tanpa aktivitas.

## Batasan versi 1 yang perlu diketahui

| Batasan | Akibat bagi aplikasi Anda |
|---|---|
| Pembatas laju per alamat IP: masuk 5 per menit, daftar 10 per jam, minta reset password 5 per jam | Panggil `login/` dan `register/` dari browser pengguna, bukan dari server Anda. Bila server Anda memanggil login atas nama banyak pengguna, semuanya berbagi satu alamat IP dan cepat terkena 429. |
| Tautan reset password hanya mengarah ke satu frontend, yaitu alamat di `DJANGO_FRONTEND_URL`, dan alamat pengirim email hanya satu | Pengguna yang meminta reset dari aplikasi lain tetap menerima tautan ke frontend Auth Service. Aplikasi lain belum bisa memiliki halaman reset sendiri. |
| Token tidak memuat klaim audience (G10 di checklist keamanan) | Token dari Auth Service sah untuk semua aplikasi yang memakainya. Aplikasi tidak bisa membedakan untuk aplikasi mana sebuah token diterbitkan. |
| Access token tetap berlaku sampai 15 menit setelah logout (G7) | Setelah logout, refresh token langsung dicabut, tetapi access token yang sudah beredar bisa dipakai sampai habis. |
| Refresh token tidak dirotasi (G8) | Refresh token yang sama dipakai berulang sampai habis 7 hari atau dicabut lewat logout, ganti password, atau reset password. |
| Semua pengguna berbagi satu daftar akun | Email yang sama tidak bisa dipakai mendaftar dua kali, dan akun yang dibuat dari aplikasi mana pun sama. Pendaftaran ulang dengan email yang sudah ada tidak membuat akun baru dan tidak mengubah akun lama. Pemilik akun diberi tahu lewat email. |
| Pesan galat dari server berbahasa Inggris | Terjemahkan di aplikasi Anda bila perlu, atau tampilkan apa adanya. |

## Yang belum teruji

Semua endpoint sudah teruji dari frontend milik Auth Service, tetapi panduan ini belum dicoba dari aplikasi kedua yang sebenarnya. Dua hal yang belum dibuktikan: penambahan asal kedua di `DJANGO_CORS_ALLOWED_ORIGINS` (langkah 1) dan contoh backend di langkah 4. Keduanya akan dicoba di T8.4, saat aplikasi contoh dibuat.

## Dokumen terkait

- `README.md`: menjalankan proyek di komputer sendiri dan daftar variabel environment.
- `docs/checklist-asvs-autentikasi-sesi.md`: checklist keamanan dan celah yang dicatat (G7, G8, G10).
- `docs/catatan-t7-7-email-brevo.md`: cara kerja email production.