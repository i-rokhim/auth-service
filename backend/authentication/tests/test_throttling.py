import json
import subprocess
import sys
from unittest import mock

from django.conf import settings
from django.core import mail
from django.core.cache import cache
from django.test import SimpleTestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework.throttling import ScopedRateThrottle

from users.models import User

PASSWORD = "Kata-Sandi-Kuat-2026"

# Batas rendah khusus tes. Saat menjalankan tes, batas di settings dilonggarkan
# menjadi 1000 per menit, jadi di sini dipasang ulang supaya cepat tercapai.
LOW_RATES = {"login": "3/min", "register": "2/hour", "password_reset": "2/hour"}


class ThrottlingTests(APITestCase):
    def setUp(self):
        cache.clear()
        patcher = mock.patch.dict(ScopedRateThrottle.THROTTLE_RATES, LOW_RATES)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(cache.clear)
        User.objects.create_user(
            email="budi@example.com",
            password=PASSWORD,
            name="Budi",
        )

    def post(self, name, data, **extra):
        return self.client.post(reverse(name), data, format="json", **extra)

    def login(self, password="salah-banget", **extra):
        data = {"email": "budi@example.com", "password": password}
        return self.post("login", data, **extra)

    def test_login_is_throttled_after_the_limit(self):
        codes = [self.login().status_code for _ in range(4)]

        self.assertEqual(codes, [401, 401, 401, 429])

    def test_successful_logins_count_too(self):
        codes = [self.login(PASSWORD).status_code for _ in range(4)]

        self.assertEqual(codes, [200, 200, 200, 429])

    def test_throttled_response_says_how_long_to_wait(self):
        for _ in range(3):
            self.login()

        response = self.login()

        self.assertEqual(response.status_code, status.HTTP_429_TOO_MANY_REQUESTS)
        self.assertIn("throttled", response.data["detail"])
        self.assertIn("Retry-After", response.headers)

    def test_throttle_is_counted_per_ip_address(self):
        for _ in range(4):
            self.login(REMOTE_ADDR="10.0.0.1")

        other_ip = self.login(REMOTE_ADDR="10.0.0.2")

        self.assertEqual(other_ip.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_each_scope_has_its_own_counter(self):
        for _ in range(4):
            self.login()

        response = self.post("register", {})

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_is_throttled_after_the_limit(self):
        codes = [self.post("register", {}).status_code for _ in range(3)]

        self.assertEqual(codes, [400, 400, 429])

    def test_password_reset_request_is_throttled_after_the_limit(self):
        data = {"email": "budi@example.com"}

        codes = [
            self.post("password-reset-request", data).status_code for _ in range(3)
        ]

        self.assertEqual(codes, [200, 200, 429])
        self.assertEqual(len(mail.outbox), 2)

    def test_other_endpoints_are_not_throttled(self):
        codes = {self.post("password-reset-confirm", {}).status_code for _ in range(10)}

        self.assertEqual(codes, {400})


class ThrottleSettingsTests(SimpleTestCase):
    def test_real_rates_apply_outside_tests(self):
        # Dijalankan di proses terpisah, karena di dalam tes penanda TESTING
        # sudah menyala dan batasnya dilonggarkan.
        code = (
            "import json; from config.settings import base; "
            "print(json.dumps(base.REST_FRAMEWORK['DEFAULT_THROTTLE_RATES']))"
        )

        result = subprocess.run(
            [sys.executable, "-c", code],
            cwd=settings.BASE_DIR,
            capture_output=True,
            text=True,
            check=True,
        )

        self.assertEqual(
            json.loads(result.stdout),
            {"login": "5/min", "register": "10/hour", "password_reset": "5/hour"},
        )
