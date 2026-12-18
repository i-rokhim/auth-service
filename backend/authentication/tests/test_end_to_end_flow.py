from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from authentication.views import REGISTER_MESSAGE

EMAIL = "alur@example.com"
PASSWORD = "Kata-Sandi-Kuat-2026"
NEW_PASSWORD = "Kata-Sandi-Baru-2026"


class AccountLifecycleTests(APITestCase):
    def post_json(self, url_name, data):
        return self.client.post(reverse(url_name), data, format="json")

    def sign_in_with(self, access_token):
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

    def test_register_to_logout_flow(self):
        # 1. Daftar akun baru.
        registered = self.post_json(
            "register",
            {"email": EMAIL, "name": "Alur", "password": PASSWORD},
        )
        self.assertEqual(registered.status_code, status.HTTP_201_CREATED)
        self.assertEqual(registered.data, {"detail": REGISTER_MESSAGE})
        self.assertNotIn("password", registered.data)

        # 2. Masuk dengan akun itu.
        login = self.post_json("login", {"email": EMAIL, "password": PASSWORD})
        self.assertEqual(login.status_code, status.HTTP_200_OK)
        self.assertEqual(login.data["user"]["email"], EMAIL)
        old_refresh = login.data["refresh"]
        self.sign_in_with(login.data["access"])

        # 3. Lihat profil sendiri.
        profile = self.client.get(reverse("profile"))
        self.assertEqual(profile.status_code, status.HTTP_200_OK)
        self.assertEqual(profile.data["name"], "Alur")
        self.assertNotIn("password", profile.data)

        # 4. Ubah nama.
        renamed = self.client.patch(
            reverse("profile"),
            {"name": "Alur Baru"},
            format="json",
        )
        self.assertEqual(renamed.status_code, status.HTTP_200_OK)
        self.assertEqual(renamed.data["name"], "Alur Baru")

        # 5. Ganti password.
        changed = self.post_json(
            "password-change",
            {"old_password": PASSWORD, "new_password": NEW_PASSWORD},
        )
        self.assertEqual(changed.status_code, status.HTTP_204_NO_CONTENT)

        # 6. Sesi lama berakhir dan password lama tidak berlaku lagi.
        old_refresh_result = self.post_json("token-refresh", {"refresh": old_refresh})
        self.assertEqual(
            old_refresh_result.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
        old_login = self.post_json("login", {"email": EMAIL, "password": PASSWORD})
        self.assertEqual(old_login.status_code, status.HTTP_401_UNAUTHORIZED)

        # 7. Masuk dengan password baru, dan nama baru tersimpan.
        new_login = self.post_json(
            "login",
            {"email": EMAIL, "password": NEW_PASSWORD},
        )
        self.assertEqual(new_login.status_code, status.HTTP_200_OK)
        self.assertEqual(new_login.data["user"]["name"], "Alur Baru")
        new_refresh = new_login.data["refresh"]
        self.sign_in_with(new_login.data["access"])

        # 8. Token baru bisa ditukar sebelum keluar.
        refreshed = self.post_json("token-refresh", {"refresh": new_refresh})
        self.assertEqual(refreshed.status_code, status.HTTP_200_OK)

        # 9. Keluar.
        logout = self.post_json("logout", {"refresh": new_refresh})
        self.assertEqual(logout.status_code, status.HTTP_204_NO_CONTENT)

        # 10. Setelah keluar, refresh token tidak bisa dipakai lagi.
        after_logout = self.post_json("token-refresh", {"refresh": new_refresh})
        self.assertEqual(after_logout.status_code, status.HTTP_401_UNAUTHORIZED)
