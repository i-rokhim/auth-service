from django.contrib.auth.tokens import default_token_generator
from django.test import TestCase
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from authentication.views import REGISTER_MESSAGE
from users.models import User

PASSWORD = "Kata-Sandi-Kuat-2026"
NEW_PASSWORD = "Kata-Sandi-Baru-2026"
LONG_PASSWORD = "Aa1!" * 33
MAX_LENGTH_ERROR = "Ensure this field has no more than 128 characters."


class RegisterValidationTests(APITestCase):
    def setUp(self):
        self.url = reverse("register")
        User.objects.create_user(
            email="budi@example.com",
            password=PASSWORD,
            name="Budi",
        )

    def post_register(self, email="dua@example.com", password=PASSWORD):
        return self.client.post(
            self.url,
            {"email": email, "name": "Dua", "password": password},
            format="json",
        )

    def test_email_is_saved_in_lowercase(self):
        response = self.post_register(email="Dua@Example.COM")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data, {"detail": REGISTER_MESSAGE})
        self.assertTrue(User.objects.filter(email="dua@example.com").exists())

    def test_email_with_surrounding_spaces_is_trimmed(self):
        response = self.post_register(email="  dua@example.com  ")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data, {"detail": REGISTER_MESSAGE})
        self.assertTrue(User.objects.filter(email="dua@example.com").exists())

    def test_duplicate_email_with_different_case_creates_no_account(self):
        response = self.post_register(email="BUDI@Example.com")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data, {"detail": REGISTER_MESSAGE})
        self.assertEqual(User.objects.count(), 1)

    def test_password_longer_than_limit_is_rejected(self):
        response = self.post_register(password=LONG_PASSWORD)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data, {"password": [MAX_LENGTH_ERROR]})
        self.assertEqual(User.objects.count(), 1)

    def test_password_of_exactly_the_limit_is_accepted(self):
        response = self.post_register(password="Aa1!" * 32)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)


class LoginValidationTests(APITestCase):
    def setUp(self):
        self.url = reverse("login")
        User.objects.create_user(
            email="budi@example.com",
            password=PASSWORD,
            name="Budi",
        )

    def post_login(self, email="budi@example.com", password=PASSWORD):
        return self.client.post(
            self.url,
            {"email": email, "password": password},
            format="json",
        )

    def test_login_ignores_email_case(self):
        response = self.post_login(email="BUDI@Example.com")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertEqual(response.data["user"]["email"], "budi@example.com")

    def test_overlong_password_looks_like_a_wrong_password(self):
        wrong = self.post_login(password="salah-banget")

        response = self.post_login(password="x" * 129)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(response.data, wrong.data)


class PasswordLengthTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="budi@example.com",
            password=PASSWORD,
            name="Budi",
        )

    def authenticate(self):
        access = RefreshToken.for_user(self.user).access_token
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")

    def post_change(self, old, new):
        return self.client.post(
            reverse("password-change"),
            {"old_password": old, "new_password": new},
            format="json",
        )

    def post_confirm(self, password):
        uid = urlsafe_base64_encode(force_bytes(self.user.pk))
        token = default_token_generator.make_token(self.user)
        return self.client.post(
            reverse("password-reset-confirm"),
            {"uid": uid, "token": token, "new_password": password},
            format="json",
        )

    def test_change_rejects_overlong_new_password(self):
        self.authenticate()

        response = self.post_change(PASSWORD, LONG_PASSWORD)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data, {"new_password": [MAX_LENGTH_ERROR]})
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(PASSWORD))

    def test_change_rejects_overlong_old_password(self):
        self.authenticate()

        response = self.post_change("x" * 129, NEW_PASSWORD)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data, {"old_password": [MAX_LENGTH_ERROR]})

    def test_reset_rejects_overlong_new_password(self):
        response = self.post_confirm(LONG_PASSWORD)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data, {"new_password": [MAX_LENGTH_ERROR]})
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(PASSWORD))

    def test_reset_link_stays_valid_after_overlong_password(self):
        self.post_confirm(LONG_PASSWORD)

        response = self.post_confirm(NEW_PASSWORD)

        self.assertEqual(response.status_code, status.HTTP_200_OK)


class UserEmailTests(TestCase):
    def test_create_user_saves_email_in_lowercase(self):
        user = User.objects.create_user(
            email="Budi@Example.COM",
            password=PASSWORD,
            name="Budi",
        )

        self.assertEqual(user.email, "budi@example.com")

    def test_save_lowercases_a_changed_email(self):
        user = User.objects.create_user(
            email="budi@example.com",
            password=PASSWORD,
            name="Budi",
        )
        user.email = "BUDI.BARU@Example.com"
        user.save()

        user.refresh_from_db()
        self.assertEqual(user.email, "budi.baru@example.com")
