from datetime import UTC, datetime, timedelta

import jwt
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken

from users.models import User

PASSWORD = "Kata-Sandi-Kuat-2026"
NEW_PASSWORD = "Kata-Sandi-Baru-2026"
WRONG_KEY = "kunci-palsu-yang-sengaja-dibuat-cukup-panjang-2026"


def expired_access_token(user):
    token = AccessToken.for_user(user)
    token.set_exp(
        from_time=datetime.now(tz=UTC) - timedelta(hours=1),
        lifetime=timedelta(minutes=15),
    )
    return token


def forged_payload(user):
    now = datetime.now(tz=UTC)
    return {
        "token_type": "access",
        "exp": int((now + timedelta(minutes=15)).timestamp()),
        "iat": int(now.timestamp()),
        "jti": "0123456789abcdef0123456789abcdef",
        "user_id": user.pk,
    }


class TokenSecurityTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="budi@example.com",
            password=PASSWORD,
            name="Budi",
        )

    def use_access_token(self, token):
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def is_blacklisted(self, token):
        return BlacklistedToken.objects.filter(token__jti=token["jti"]).exists()


class ExpiredAccessTokenTests(TokenSecurityTestCase):
    def setUp(self):
        super().setUp()
        self.use_access_token(expired_access_token(self.user))

    def test_profile_get_is_rejected(self):
        response = self.client.get(reverse("profile"))

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_profile_patch_is_rejected_and_changes_nothing(self):
        response = self.client.patch(
            reverse("profile"),
            {"name": "Nama Baru"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.user.refresh_from_db()
        self.assertEqual(self.user.name, "Budi")

    def test_change_password_is_rejected_and_changes_nothing(self):
        response = self.client.post(
            reverse("password-change"),
            {"old_password": PASSWORD, "new_password": NEW_PASSWORD},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(PASSWORD))

    def test_logout_is_rejected_and_keeps_refresh_token_valid(self):
        refresh = RefreshToken.for_user(self.user)

        response = self.client.post(
            reverse("logout"),
            {"refresh": str(refresh)},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertFalse(self.is_blacklisted(refresh))


class ForgedTokenTests(TokenSecurityTestCase):
    def test_token_signed_with_another_key_is_rejected(self):
        forged = jwt.encode(forged_payload(self.user), WRONG_KEY, algorithm="HS256")
        self.use_access_token(forged)

        response = self.client.get(reverse("profile"))

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_unsigned_token_is_rejected(self):
        unsigned = jwt.encode(forged_payload(self.user), None, algorithm="none")
        self.use_access_token(unsigned)

        response = self.client.get(reverse("profile"))

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_refresh_token_cannot_be_used_as_access_token(self):
        self.use_access_token(RefreshToken.for_user(self.user))

        response = self.client.get(reverse("profile"))

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class DeactivatedUserTests(TokenSecurityTestCase):
    def setUp(self):
        super().setUp()
        self.access = AccessToken.for_user(self.user)
        self.refresh = RefreshToken.for_user(self.user)
        self.user.is_active = False
        self.user.save()

    def test_access_token_of_deactivated_user_is_rejected(self):
        self.use_access_token(self.access)

        response = self.client.get(reverse("profile"))

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_refresh_token_of_deactivated_user_is_rejected(self):
        response = self.client.post(
            reverse("token-refresh"),
            {"refresh": str(self.refresh)},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
