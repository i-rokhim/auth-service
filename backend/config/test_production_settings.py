"""
Tes pengaturan production dan penonaktifan /admin/ di production (T7.2, G6).

Tes dijalankan dengan pengaturan development. Modul production dimuat ulang
di tiap tes dengan environment variable palsu yang dipasang sementara.
"""

import importlib
import os
import sys
from unittest import mock

from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import clear_url_caches, set_urlconf

import config.urls as project_urls

PRODUCTION_MODULE = "config.settings.production"

BASE_ENV = {
    "DJANGO_SECRET_KEY": "test-secret-key",
    "DATABASE_URL": "postgres://user:pass@db.example.com:5432/authdb?sslmode=require",
    "DJANGO_FRONTEND_URL": "https://app.example.com",
    "BREVO_API_KEY": "test-brevo-key",
    "DJANGO_DEFAULT_FROM_EMAIL": "noreply@example.com",
}


def load_production(**extra_env):
    env = {**BASE_ENV, **extra_env}
    with mock.patch.dict(os.environ, env):
        sys.modules.pop(PRODUCTION_MODULE, None)
        return importlib.import_module(PRODUCTION_MODULE)


class ProductionSettingsTests(SimpleTestCase):
    def load(self, **extra_env):
        self.addCleanup(sys.modules.pop, PRODUCTION_MODULE, None)
        return load_production(**extra_env)

    def test_debug_is_off(self):
        self.assertFalse(self.load().DEBUG)

    def test_admin_is_disabled(self):
        self.assertFalse(self.load().ADMIN_ENABLED)

    def test_database_comes_from_database_url(self):
        database = self.load().DATABASES["default"]
        self.assertEqual(database["ENGINE"], "django.db.backends.postgresql")
        self.assertEqual(database["NAME"], "authdb")
        self.assertEqual(database["HOST"], "db.example.com")
        self.assertTrue(database["CONN_HEALTH_CHECKS"])

    def test_whitenoise_follows_security_middleware(self):
        middleware = self.load().MIDDLEWARE
        security = middleware.index("django.middleware.security.SecurityMiddleware")
        self.assertEqual(
            middleware[security + 1], "whitenoise.middleware.WhiteNoiseMiddleware"
        )
        self.assertEqual(middleware[0], "corsheaders.middleware.CorsMiddleware")

    def test_static_files_use_whitenoise_storage(self):
        storages = self.load().STORAGES
        self.assertEqual(
            storages["staticfiles"]["BACKEND"],
            "whitenoise.storage.CompressedStaticFilesStorage",
        )

    def test_proxy_https_header_is_trusted(self):
        self.assertEqual(
            self.load().SECURE_PROXY_SSL_HEADER,
            ("HTTP_X_FORWARDED_PROTO", "https"),
        )

    def test_https_redirect_is_on_by_default(self):
        self.assertTrue(self.load().SECURE_SSL_REDIRECT)

    def test_https_redirect_can_be_turned_off(self):
        module = self.load(DJANGO_SECURE_SSL_REDIRECT="False")
        self.assertFalse(module.SECURE_SSL_REDIRECT)

    def test_cookies_are_secure(self):
        module = self.load()
        self.assertTrue(module.SESSION_COOKIE_SECURE)
        self.assertTrue(module.CSRF_COOKIE_SECURE)

    def test_allowed_hosts_come_from_environment(self):
        module = self.load(DJANGO_ALLOWED_HOSTS="api.example.com,auth.example.com")
        self.assertEqual(module.ALLOWED_HOSTS, ["api.example.com", "auth.example.com"])

    def test_frontend_url_comes_from_environment(self):
        module = self.load(DJANGO_FRONTEND_URL="https://web.example.com")
        self.assertEqual(module.FRONTEND_URL, "https://web.example.com")

    def test_frontend_url_trailing_slash_is_removed(self):
        module = self.load(DJANGO_FRONTEND_URL="https://web.example.com/")
        self.assertEqual(module.FRONTEND_URL, "https://web.example.com")

    def test_email_is_sent_through_brevo_api(self):
        module = self.load()
        self.assertEqual(module.EMAIL_BACKEND, "anymail.backends.brevo.EmailBackend")
        self.assertIn("anymail", module.INSTALLED_APPS)

    def test_brevo_api_key_comes_from_environment(self):
        module = self.load(BREVO_API_KEY="kunci-palsu-lain")
        self.assertEqual(module.ANYMAIL["BREVO_API_KEY"], "kunci-palsu-lain")

    def test_default_from_email_uses_verified_address(self):
        module = self.load(DJANGO_DEFAULT_FROM_EMAIL="pengirim@example.com")
        self.assertEqual(
            module.DEFAULT_FROM_EMAIL, "Auth Service <pengirim@example.com>"
        )

    def test_cache_is_shared_database_cache(self):
        cache = self.load().CACHES["default"]
        self.assertEqual(
            cache["BACKEND"], "django.core.cache.backends.db.DatabaseCache"
        )
        self.assertEqual(cache["LOCATION"], "throttle_cache")

    def test_throttling_trusts_one_proxy(self):
        self.assertEqual(self.load().REST_FRAMEWORK["NUM_PROXIES"], 1)

    def test_throttle_rates_are_kept(self):
        rates = self.load().REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]
        for scope in ("login", "register", "password_reset"):
            self.assertIn(scope, rates)

    def test_missing_required_variable_is_refused(self):
        self.addCleanup(sys.modules.pop, PRODUCTION_MODULE, None)
        for name in (
            "DJANGO_SECRET_KEY",
            "DATABASE_URL",
            "DJANGO_FRONTEND_URL",
            "BREVO_API_KEY",
            "DJANGO_DEFAULT_FROM_EMAIL",
        ):
            with self.subTest(name=name), mock.patch.dict(os.environ, BASE_ENV):
                os.environ.pop(name)
                sys.modules.pop(PRODUCTION_MODULE, None)
                with self.assertRaises(KeyError):
                    importlib.import_module(PRODUCTION_MODULE)


class AdminRouteTests(TestCase):
    def set_admin(self, enabled):
        self.addCleanup(self.reset_urls)
        with override_settings(ADMIN_ENABLED=enabled):
            importlib.reload(project_urls)
        clear_url_caches()
        set_urlconf(None)

    def reset_urls(self):
        importlib.reload(project_urls)
        clear_url_caches()
        set_urlconf(None)

    def test_admin_login_page_exists_by_default(self):
        response = self.client.get("/admin/login/")
        self.assertEqual(response.status_code, 200)

    def test_admin_is_gone_when_disabled(self):
        self.set_admin(False)
        self.assertEqual(self.client.get("/admin/login/").status_code, 404)
        self.assertEqual(self.client.get("/admin/").status_code, 404)

    def test_api_still_works_when_admin_is_disabled(self):
        self.set_admin(False)
        response = self.client.get("/api/v1/auth/profile/")
        self.assertEqual(response.status_code, 401)
