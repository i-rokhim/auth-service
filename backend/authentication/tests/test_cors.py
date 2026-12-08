import importlib
import os
import sys
from unittest import mock

from django.test import SimpleTestCase, TestCase
from django.urls import reverse

ALLOWED_ORIGINS = (
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
)
FOREIGN_ORIGIN = "https://jahat.example.com"
LOGIN_BODY = '{"email": "tidakada@example.com", "password": "salah-banget"}'


class CorsDevelopmentTests(TestCase):
    def preflight(self, origin):
        return self.client.options(
            reverse("login"),
            HTTP_ORIGIN=origin,
            HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST",
            HTTP_ACCESS_CONTROL_REQUEST_HEADERS="authorization,content-type",
        )

    def post_login(self, origin):
        return self.client.post(
            reverse("login"),
            LOGIN_BODY,
            content_type="application/json",
            HTTP_ORIGIN=origin,
        )

    def test_allowed_origins_get_the_allow_origin_header(self):
        for origin in ALLOWED_ORIGINS:
            with self.subTest(origin=origin):
                response = self.preflight(origin)

                self.assertEqual(
                    response.headers["Access-Control-Allow-Origin"],
                    origin,
                )

    def test_preflight_allows_post_and_authorization_header(self):
        response = self.preflight(ALLOWED_ORIGINS[0])

        self.assertIn("POST", response.headers["Access-Control-Allow-Methods"])
        allowed_headers = response.headers["Access-Control-Allow-Headers"]
        self.assertIn("authorization", allowed_headers)
        self.assertIn("content-type", allowed_headers)

    def test_foreign_origin_gets_no_cors_headers_on_preflight(self):
        response = self.preflight(FOREIGN_ORIGIN)

        self.assertNotIn("Access-Control-Allow-Origin", response.headers)

    def test_foreign_origin_gets_no_cors_headers_on_real_request(self):
        response = self.post_login(FOREIGN_ORIGIN)

        self.assertEqual(response.status_code, 401)
        self.assertNotIn("Access-Control-Allow-Origin", response.headers)

    def test_error_responses_carry_cors_headers_for_allowed_origin(self):
        response = self.post_login(ALLOWED_ORIGINS[0])

        self.assertEqual(response.status_code, 401)
        self.assertEqual(
            response.headers["Access-Control-Allow-Origin"],
            ALLOWED_ORIGINS[0],
        )

    def test_credentials_are_not_allowed(self):
        response = self.preflight(ALLOWED_ORIGINS[0])

        self.assertNotIn("Access-Control-Allow-Credentials", response.headers)

    def test_response_varies_by_origin(self):
        response = self.post_login(ALLOWED_ORIGINS[0])

        self.assertIn("origin", response.headers["Vary"].lower())


class ProductionSettingsTests(SimpleTestCase):
    def load(self, remove=(), **env):
        """Memuat production.py dengan environment variable yang diatur tes."""
        values = {
            "DJANGO_SECRET_KEY": "kunci-hanya-untuk-tes",
            "DATABASE_URL": "postgres://pengguna:sandi@db.contoh.com:5432/authdb",
            "DJANGO_FRONTEND_URL": "https://app.contoh.pages.dev",
            "BREVO_API_KEY": "kunci-brevo-hanya-untuk-tes",
            "DJANGO_DEFAULT_FROM_EMAIL": "noreply@contoh.com",
        }
        values.update(env)
        patcher = mock.patch.dict(os.environ, values)
        patcher.start()
        self.addCleanup(patcher.stop)
        for name in remove:
            os.environ.pop(name, None)
        sys.modules.pop("config.settings.production", None)
        self.addCleanup(sys.modules.pop, "config.settings.production", None)
        return importlib.import_module("config.settings.production")

    def test_cors_origins_are_read_and_cleaned(self):
        module = self.load(
            DJANGO_CORS_ALLOWED_ORIGINS=(
                "https://app.contoh.pages.dev,  https://admin.contoh.com ,"
            ),
        )

        self.assertEqual(
            module.CORS_ALLOWED_ORIGINS,
            ["https://app.contoh.pages.dev", "https://admin.contoh.com"],
        )

    def test_cors_origins_default_to_none_allowed(self):
        module = self.load(remove=("DJANGO_CORS_ALLOWED_ORIGINS",))

        self.assertEqual(module.CORS_ALLOWED_ORIGINS, [])

    def test_blank_cors_origins_mean_none_allowed(self):
        module = self.load(DJANGO_CORS_ALLOWED_ORIGINS="  ,  ")

        self.assertEqual(module.CORS_ALLOWED_ORIGINS, [])

    def test_allowed_hosts_are_read_from_environment(self):
        module = self.load(DJANGO_ALLOWED_HOSTS="api.contoh.com,admin.contoh.com")

        self.assertEqual(
            module.ALLOWED_HOSTS,
            ["api.contoh.com", "admin.contoh.com"],
        )

    def test_allowed_hosts_default_to_empty(self):
        module = self.load(remove=("DJANGO_ALLOWED_HOSTS",))

        self.assertEqual(module.ALLOWED_HOSTS, [])

    def test_debug_is_off_and_secret_key_comes_from_environment(self):
        module = self.load(DJANGO_SECRET_KEY="rahasia-uji")

        self.assertIs(module.DEBUG, False)
        self.assertEqual(module.SECRET_KEY, "rahasia-uji")

    def test_missing_secret_key_stops_startup(self):
        with self.assertRaises(KeyError):
            self.load(remove=("DJANGO_SECRET_KEY",))
