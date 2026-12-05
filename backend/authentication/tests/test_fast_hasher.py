import runpy
import sys
from pathlib import Path
from unittest import mock

from django.conf import settings
from django.contrib.auth.hashers import check_password, make_password
from django.test import SimpleTestCase

FAST_HASHER = "config.fast_hashers.FastPBKDF2PasswordHasher"
BASE_SETTINGS = Path(settings.BASE_DIR) / "config" / "settings" / "base.py"


def load_base_settings(argv):
    with mock.patch.object(sys, "argv", argv):
        return runpy.run_path(str(BASE_SETTINGS))


class FastHasherTests(SimpleTestCase):
    def test_tests_use_the_fast_hasher(self):
        self.assertEqual(settings.PASSWORD_HASHERS, [FAST_HASHER])

    def test_fast_hasher_uses_one_iteration_and_still_verifies(self):
        encoded = make_password("Kata-Sandi-Kuat-2026")

        self.assertTrue(encoded.startswith("pbkdf2_sha256$1$"))
        self.assertTrue(check_password("Kata-Sandi-Kuat-2026", encoded))
        self.assertFalse(check_password("salah-banget", encoded))

    def test_base_settings_enable_fast_hasher_when_running_tests(self):
        loaded = load_base_settings(["manage.py", "test"])

        self.assertEqual(loaded["PASSWORD_HASHERS"], [FAST_HASHER])

    def test_base_settings_keep_default_hashers_outside_tests(self):
        for argv in (["manage.py", "runserver"], ["gunicorn", "config.wsgi"]):
            with self.subTest(argv=argv):
                loaded = load_base_settings(argv)

                self.assertNotIn("PASSWORD_HASHERS", loaded)
