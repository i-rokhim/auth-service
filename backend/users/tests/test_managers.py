from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase

User = get_user_model()


class CreateUserTests(TestCase):
    def test_create_user_saves_fields_and_hashes_password(self):
        user = User.objects.create_user(
            email="budi@example.com",
            password="Rahasia-Manager-2026!",
            name="Budi",
        )

        self.assertEqual(user.email, "budi@example.com")
        self.assertEqual(user.name, "Budi")
        self.assertNotEqual(user.password, "Rahasia-Manager-2026!")
        self.assertTrue(user.check_password("Rahasia-Manager-2026!"))

    def test_create_user_has_safe_defaults(self):
        user = User.objects.create_user(
            email="budi@example.com",
            password="Rahasia-Manager-2026!",
            name="Budi",
        )

        self.assertEqual(user.role, User.Role.USER)
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_create_user_stores_email_in_lowercase(self):
        user = User.objects.create_user(
            email="Budi@Example.COM",
            password="Rahasia-Manager-2026!",
            name="Budi",
        )
        user.refresh_from_db()

        self.assertEqual(user.email, "budi@example.com")

    def test_create_user_without_email_raises_error(self):
        with self.assertRaisesMessage(ValueError, "Email wajib diisi."):
            User.objects.create_user(
                email="",
                password="Rahasia-Manager-2026!",
                name="Budi",
            )

    def test_create_user_without_password_has_unusable_password(self):
        user = User.objects.create_user(email="budi@example.com", name="Budi")

        self.assertFalse(user.has_usable_password())

    def test_create_user_rejects_duplicate_email_ignoring_case(self):
        User.objects.create_user(
            email="budi@example.com",
            password="Rahasia-Manager-2026!",
            name="Budi",
        )

        with transaction.atomic(), self.assertRaises(IntegrityError):
            User.objects.create_user(
                email="BUDI@example.com",
                password="Rahasia-Manager-2026!",
                name="Budi Kedua",
            )


class CreateSuperuserTests(TestCase):
    def test_create_superuser_sets_admin_flags_and_role(self):
        user = User.objects.create_superuser(
            email="admin@example.com",
            password="Rahasia-Manager-2026!",
            name="Admin",
        )

        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
        self.assertEqual(user.role, User.Role.ADMIN)

    def test_create_superuser_requires_is_staff_true(self):
        with self.assertRaisesMessage(ValueError, "Superuser harus is_staff=True."):
            User.objects.create_superuser(
                email="admin@example.com",
                password="Rahasia-Manager-2026!",
                name="Admin",
                is_staff=False,
            )

    def test_create_superuser_requires_is_superuser_true(self):
        with self.assertRaisesMessage(ValueError, "Superuser harus is_superuser=True."):
            User.objects.create_superuser(
                email="admin@example.com",
                password="Rahasia-Manager-2026!",
                name="Admin",
                is_superuser=False,
            )
