"""Contoh backend yang memeriksa pengguna lewat Auth Service (T8.4).

Mengikuti langkah 4 di docs/panduan-integrasi.md: backend tidak memeriksa token
sendiri, tetapi menanyakannya ke Auth Service lewat GET /profile/.

Cara pakai, dari folder utama dengan virtual environment aktif:
    python examples/contoh-backend/cek_pengguna.py

Skrip meminta email dan password, masuk, memeriksa token yang sah dan token
yang ngawur, lalu keluar supaya sesinya dicabut. Token tidak pernah dicetak.
"""

import getpass

import requests

AUTH_URL = "https://auth-service-auth21.vercel.app/api/v1/auth"


def current_user(access_token):
    """Kembalikan data pengguna bila token sah, atau None."""
    response = requests.get(
        f"{AUTH_URL}/profile/",
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=10,
    )
    if response.status_code == 200:
        return response.json()
    return None


def main():
    email = input("Email: ").strip()
    password = getpass.getpass("Password: ")

    login = requests.post(
        f"{AUTH_URL}/login/",
        json={"email": email, "password": password},
        timeout=10,
    )
    if login.status_code != 200:
        print(f"Masuk gagal, status {login.status_code}.")
        return
    tokens = login.json()

    user = current_user(tokens["access"])
    if user:
        print(f"Token sah: diterima. Email {user['email']}, role {user['role']}.")
    else:
        print("Token sah: DITOLAK (tidak seharusnya).")

    if current_user("token-ngawur") is None:
        print("Token ngawur: ditolak.")
    else:
        print("Token ngawur: DITERIMA (tidak seharusnya).")

    logout = requests.post(
        f"{AUTH_URL}/logout/",
        headers={"Authorization": f"Bearer {tokens['access']}"},
        json={"refresh": tokens["refresh"]},
        timeout=10,
    )
    print(f"Keluar: status {logout.status_code} (204 berarti berhasil).")

    refresh = requests.post(
        f"{AUTH_URL}/token/refresh/",
        json={"refresh": tokens["refresh"]},
        timeout=10,
    )
    print(
        f"Refresh sesudah keluar: status {refresh.status_code} (401 berarti dicabut)."
    )


if __name__ == "__main__":
    main()
