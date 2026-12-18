from typing import ClassVar

from django.conf import settings
from django.contrib.auth import password_validation
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.mail import send_mail
from django.db import IntegrityError, transaction
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from rest_framework import serializers
from rest_framework.exceptions import APIException, AuthenticationFailed
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.token_blacklist.models import (
    BlacklistedToken,
    OutstandingToken,
)
from rest_framework_simplejwt.tokens import RefreshToken

from users.models import User
from users.serializers import UserSerializer

# Password yang sangat panjang membuat proses hashing menyita waktu server.
MAX_PASSWORD_LENGTH = 128


def password_field():
    # Password dipakai persis seperti yang diketik, spasi di awal dan akhir
    # tidak dipangkas (ASVS 6.2.8).
    return serializers.CharField(
        write_only=True,
        max_length=MAX_PASSWORD_LENGTH,
        trim_whitespace=False,
        style={"input_type": "password"},
    )


class InvalidResetLink(APIException):
    status_code = 400
    default_detail = "Invalid or expired reset link."
    default_code = "invalid_reset_link"


def revoke_all_refresh_tokens(user):
    """Mencabut semua refresh token milik user (keputusan 3.5)."""
    for token in OutstandingToken.objects.filter(user=user):
        BlacklistedToken.objects.get_or_create(token=token)


def send_reset_email(user):
    """Mengirim email berisi tautan reset password (uid dan token)."""
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    link = f"{settings.FRONTEND_URL}/reset-password.html?uid={uid}&token={token}"
    send_mail(
        "Atur ulang password Auth Service",
        f"Halo {user.name},\n\n"
        "Kami menerima permintaan untuk mengatur ulang password akun Anda. "
        f"Buka tautan berikut dalam 1 jam:\n\n{link}\n\n"
        "Jika Anda tidak memintanya, abaikan email ini.",
        None,
        [user.email],
    )


def send_existing_account_email(user):
    """Memberi tahu pemilik akun bahwa ada yang mencoba mendaftar dengan emailnya."""
    send_mail(
        "Percobaan mendaftar di Auth Service",
        f"Halo {user.name},\n\n"
        "Seseorang mencoba mendaftar di Auth Service memakai email ini, tetapi "
        "akun dengan email ini sudah ada, jadi tidak ada akun baru yang dibuat.\n\n"
        f"Jika itu Anda, masuk saja di {settings.FRONTEND_URL}. Jika lupa "
        "password, gunakan tautan lupa password di halaman masuk.\n\n"
        "Jika bukan Anda, abaikan email ini.",
        None,
        [user.email],
    )


class RegisterSerializer(serializers.ModelSerializer):
    password = password_field()

    class Meta:
        model = User
        fields = ("email", "name", "password")
        # Aturan unik bawaan model dimatikan: pesan "sudah terdaftar" akan
        # membocorkan email mana yang punya akun (keputusan F9.4).
        extra_kwargs: ClassVar[dict] = {"email": {"validators": []}}

    def validate_email(self, value):
        # Email disimpan huruf kecil.
        return value.lower()

    def validate(self, attrs):
        user = User(email=attrs["email"], name=attrs["name"])
        try:
            password_validation.validate_password(attrs["password"], user)
        except DjangoValidationError as error:
            raise serializers.ValidationError(
                {"password": list(error.messages)}
            ) from error
        return attrs

    def save(self, **kwargs):
        """Membuat akun bila email baru; bila sudah ada, memberi tahu pemiliknya.

        Hasilnya tidak mengembalikan apa pun supaya view tidak bisa
        membedakan kedua kasus itu.
        """
        email = self.validated_data["email"]
        existing = User.objects.filter(email__iexact=email).first()
        if existing is None:
            try:
                with transaction.atomic():
                    User.objects.create_user(**self.validated_data)
                return
            except IntegrityError:
                # Pendaftaran lain dengan email sama baru saja selesai.
                existing = User.objects.filter(email__iexact=email).first()
        if existing is not None and existing.is_active:
            send_existing_account_email(existing)


class LoginSerializer(TokenObtainPairSerializer):
    """Login dengan email dan password; hasilnya ditambah data user."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Kolom password bawaan simplejwt memangkas spasi di awal dan akhir.
        # Diganti supaya password dibandingkan persis seperti yang diketik
        # (ASVS 6.2.8). Tanpa max_length: password terlalu panjang ditangani
        # di validate() sebagai login gagal.
        self.fields["password"] = serializers.CharField(
            write_only=True,
            trim_whitespace=False,
            style={"input_type": "password"},
        )

    def validate(self, attrs):
        # Email disimpan huruf kecil, jadi dicocokkan dengan huruf kecil juga.
        attrs[self.username_field] = attrs[self.username_field].lower()
        # Password terlalu panjang tidak mungkin benar dan tidak perlu di-hash.
        if len(attrs["password"]) > MAX_PASSWORD_LENGTH:
            raise AuthenticationFailed(
                self.error_messages["no_active_account"],
                "no_active_account",
            )
        data = super().validate(attrs)
        data["user"] = UserSerializer(self.user).data
        return data


class LogoutSerializer(serializers.Serializer):
    """Mencabut refresh token milik user yang sedang login."""

    refresh = serializers.CharField()

    def validate(self, attrs):
        message = {"refresh": ["Token is invalid or has been revoked."]}
        try:
            token = RefreshToken(attrs["refresh"])
        except TokenError as error:
            raise serializers.ValidationError(message) from error
        if str(token["user_id"]) != str(self.context["request"].user.pk):
            raise serializers.ValidationError(message)
        self.token = token
        return attrs

    def save(self, **kwargs):
        self.token.blacklist()


class ChangePasswordSerializer(serializers.Serializer):
    """Ganti password user yang sedang login (T3.2, US-06)."""

    old_password = password_field()
    new_password = password_field()

    def validate_old_password(self, value):
        user = self.context["request"].user
        if not user.check_password(value):
            raise serializers.ValidationError("Wrong password.")
        return value

    def validate(self, attrs):
        user = self.context["request"].user
        try:
            password_validation.validate_password(attrs["new_password"], user)
        except DjangoValidationError as error:
            raise serializers.ValidationError(
                {"new_password": list(error.messages)}
            ) from error
        return attrs

    def save(self, **kwargs):
        user = self.context["request"].user
        with transaction.atomic():
            user.set_password(self.validated_data["new_password"])
            user.save(update_fields=["password"])
            revoke_all_refresh_tokens(user)
        return user


class PasswordResetRequestSerializer(serializers.Serializer):
    """Langkah 1 reset password: kirim tautan reset ke email (T3.5, US-07)."""

    email = serializers.EmailField()

    def save(self, **kwargs):
        email = self.validated_data["email"]
        for user in User.objects.filter(email__iexact=email, is_active=True):
            send_reset_email(user)


class PasswordResetConfirmSerializer(serializers.Serializer):
    """Langkah 2 reset password: atur password baru lewat tautan (T3.6, US-07)."""

    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = password_field()

    def validate(self, attrs):
        try:
            pk = force_str(urlsafe_base64_decode(attrs["uid"]))
            user = User.objects.get(pk=pk, is_active=True)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist) as error:
            raise InvalidResetLink from error
        if not default_token_generator.check_token(user, attrs["token"]):
            raise InvalidResetLink
        try:
            password_validation.validate_password(attrs["new_password"], user)
        except DjangoValidationError as error:
            raise serializers.ValidationError(
                {"new_password": list(error.messages)}
            ) from error
        self.user = user
        return attrs

    def save(self, **kwargs):
        with transaction.atomic():
            self.user.set_password(self.validated_data["new_password"])
            self.user.save(update_fields=["password"])
            revoke_all_refresh_tokens(self.user)
        return self.user
