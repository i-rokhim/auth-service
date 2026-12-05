from django.contrib.auth.tokens import default_token_generator
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from rest_framework import status
from rest_framework.test import APITestCase

from users.models import User

PASSWORD = " Kata-Sandi-Kuat-2026 "
NEW_PASSWORD = "  Kata-Sandi-Baru-2026  "


class PasswordWhitespaceTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="budi@example.com",
            password=PASSWORD,
            name="Budi",
        )

    def test_register_keeps_spaces_around_the_password(self):
        response = self.client.post(
            reverse("register"),
            {"email": "ani@example.com", "name": "Ani", "password": PASSWORD},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(email="ani@example.com")
        self.assertTrue(user.check_password(PASSWORD))
        self.assertFalse(user.check_password(PASSWORD.strip()))

    def test_login_needs_the_exact_password(self):
        exact = self.client.post(
            reverse("login"),
            {"email": "budi@example.com", "password": PASSWORD},
            format="json",
        )
        trimmed = self.client.post(
            reverse("login"),
            {"email": "budi@example.com", "password": PASSWORD.strip()},
            format="json",
        )

        self.assertEqual(exact.status_code, status.HTTP_200_OK)
        self.assertEqual(trimmed.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_change_password_old_password_must_match_exactly(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            reverse("password-change"),
            {"old_password": PASSWORD.strip(), "new_password": NEW_PASSWORD},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("old_password", response.data)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(PASSWORD))

    def test_change_password_keeps_spaces_around_the_new_password(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            reverse("password-change"),
            {"old_password": PASSWORD, "new_password": NEW_PASSWORD},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(NEW_PASSWORD))
        self.assertFalse(self.user.check_password(NEW_PASSWORD.strip()))

    def test_reset_keeps_spaces_around_the_new_password(self):
        response = self.client.post(
            reverse("password-reset-confirm"),
            {
                "uid": urlsafe_base64_encode(force_bytes(self.user.pk)),
                "token": default_token_generator.make_token(self.user),
                "new_password": NEW_PASSWORD,
            },
            format="json",
        )

        self.assertIn(
            response.status_code,
            (status.HTTP_200_OK, status.HTTP_204_NO_CONTENT),
        )
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(NEW_PASSWORD))
        self.assertFalse(self.user.check_password(NEW_PASSWORD.strip()))
