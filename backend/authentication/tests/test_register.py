from django.core import mail
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from authentication.views import REGISTER_MESSAGE
from users.models import User

PASSWORD = "Kata-Sandi-Kuat-2026"
OTHER_PASSWORD = "Kata-Sandi-Lain-2026"


class RegisterTests(APITestCase):
    def setUp(self):
        self.url = reverse("register")
        self.payload = {
            "email": "budi@example.com",
            "name": "Budi",
            "password": PASSWORD,
        }

    def create_existing_user(self):
        return User.objects.create_user(
            email="budi@example.com",
            password=PASSWORD,
            name="Pertama",
        )

    def test_register_creates_user(self):
        response = self.client.post(self.url, self.payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data, {"detail": REGISTER_MESSAGE})
        user = User.objects.get(email="budi@example.com")
        self.assertEqual(user.role, User.Role.USER)
        self.assertNotEqual(user.password, PASSWORD)
        self.assertTrue(user.check_password(PASSWORD))

    def test_new_email_sends_no_email(self):
        self.client.post(self.url, self.payload, format="json")

        self.assertEqual(len(mail.outbox), 0)

    def test_response_never_contains_password(self):
        response = self.client.post(self.url, self.payload, format="json")

        self.assertNotIn("password", response.data)
        self.assertNotIn(PASSWORD, str(response.content))

    def test_duplicate_email_gets_same_response_as_new_email(self):
        new = self.client.post(self.url, self.payload, format="json")

        duplicate = self.client.post(self.url, self.payload, format="json")

        self.assertEqual(duplicate.status_code, new.status_code)
        self.assertEqual(duplicate.data, new.data)

    def test_duplicate_email_creates_no_account_and_keeps_data(self):
        self.create_existing_user()
        self.payload.update({"name": "Kedua", "password": OTHER_PASSWORD})

        self.client.post(self.url, self.payload, format="json")

        self.assertEqual(User.objects.filter(email="budi@example.com").count(), 1)
        user = User.objects.get(email="budi@example.com")
        self.assertEqual(user.name, "Pertama")
        self.assertTrue(user.check_password(PASSWORD))
        self.assertFalse(user.check_password(OTHER_PASSWORD))

    def test_duplicate_email_notifies_the_owner(self):
        self.create_existing_user()

        self.client.post(self.url, self.payload, format="json")

        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["budi@example.com"])

    def test_inactive_account_gets_same_response_and_no_email(self):
        user = self.create_existing_user()
        user.is_active = False
        user.save()

        response = self.client.post(self.url, self.payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data, {"detail": REGISTER_MESSAGE})
        self.assertEqual(len(mail.outbox), 0)

    def test_weak_password_is_rejected(self):
        self.payload["password"] = "password"

        response = self.client.post(self.url, self.payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password", response.data)
        self.assertFalse(User.objects.filter(email="budi@example.com").exists())

    def test_password_similar_to_name_is_rejected(self):
        self.payload.update({"name": "Budi Santoso", "password": "budisantoso"})

        response = self.client.post(self.url, self.payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            response.data["password"],
            ["The password is too similar to the name."],
        )
        self.assertFalse(User.objects.filter(email="budi@example.com").exists())

    def test_invalid_email_is_rejected(self):
        self.payload["email"] = "bukan-email"

        response = self.client.post(self.url, self.payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", response.data)

    def test_missing_fields_are_reported_per_field(self):
        response = self.client.post(self.url, {}, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(set(response.data), {"email", "name", "password"})

    def test_role_and_staff_flags_cannot_be_set_by_client(self):
        self.payload.update({"role": "admin", "is_staff": True, "is_superuser": True})

        response = self.client.post(self.url, self.payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(email="budi@example.com")
        self.assertEqual(user.role, User.Role.USER)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
