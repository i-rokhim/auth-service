from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import (
    OpenApiExample,
    OpenApiResponse,
    extend_schema,
    extend_schema_view,
    inline_serializer,
)
from rest_framework import generics, serializers, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from config.openapi import THROTTLED, UNAUTHORIZED, DetailSerializer
from users.serializers import UserSerializer

from .serializers import (
    ChangePasswordSerializer,
    LoginSerializer,
    LogoutSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    RegisterSerializer,
)

LoginResponse = inline_serializer(
    name="LoginResponse",
    fields={
        "access": serializers.CharField(),
        "refresh": serializers.CharField(),
        "user": UserSerializer(),
    },
)

# Respons pendaftaran selalu sama, baik email baru maupun sudah terdaftar
# (keputusan F9.4).
REGISTER_MESSAGE = (
    "Registration received. If you already have an account, we have emailed you."
)


def error_response(description, *examples):
    """Respons 400: pesan error dikelompokkan per kolom."""
    return OpenApiResponse(
        response=OpenApiTypes.OBJECT,
        description=description,
        examples=list(examples),
    )


@extend_schema_view(
    post=extend_schema(
        tags=["Autentikasi"],
        summary="Daftar akun baru",
        description=(
            "Membuat akun dengan role user bila email belum terdaftar. Respons "
            "selalu sama, baik email baru maupun sudah terdaftar, supaya tidak "
            "bisa dipakai menebak email yang terdaftar. Bila email sudah "
            "terdaftar, tidak ada akun baru dan pemiliknya dikirimi email "
            "pemberitahuan. Email disimpan huruf kecil. Dibatasi 10 permintaan "
            "per jam per alamat IP."
        ),
        examples=[
            OpenApiExample(
                "Contoh permintaan",
                value={
                    "email": "budi@example.com",
                    "name": "Budi",
                    "password": "Kata-Sandi-Kuat-2026",
                },
                request_only=True,
            ),
        ],
        responses={
            201: OpenApiResponse(
                response=DetailSerializer,
                description=(
                    "Pendaftaran diterima. Pesannya sama untuk email baru dan "
                    "email yang sudah terdaftar."
                ),
                examples=[
                    OpenApiExample(
                        "Pendaftaran diterima",
                        value={"detail": REGISTER_MESSAGE},
                    ),
                ],
            ),
            400: error_response(
                "Data tidak valid. Pesan dikelompokkan per kolom.",
                OpenApiExample(
                    "Format email salah",
                    value={"email": ["Enter a valid email address."]},
                ),
                OpenApiExample(
                    "Password lemah",
                    value={
                        "password": [
                            "This password is too common.",
                            "This password is entirely numeric.",
                        ]
                    },
                ),
            ),
            429: THROTTLED,
        },
    )
)
class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = (AllowAny,)
    authentication_classes = ()
    throttle_scope = "register"

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"detail": REGISTER_MESSAGE}, status=status.HTTP_201_CREATED)


@extend_schema_view(
    post=extend_schema(
        tags=["Autentikasi"],
        summary="Masuk",
        description=(
            "Mengembalikan access token (berlaku 15 menit), refresh token "
            "(berlaku 7 hari), dan data user. Email tidak membedakan huruf "
            "besar dan kecil. Dibatasi 5 permintaan per menit per alamat IP, "
            "termasuk yang berhasil."
        ),
        examples=[
            OpenApiExample(
                "Contoh permintaan",
                value={"email": "budi@example.com", "password": "Kata-Sandi-Kuat-2026"},
                request_only=True,
            ),
        ],
        responses={
            200: OpenApiResponse(
                response=LoginResponse,
                description="Berhasil masuk.",
                examples=[
                    OpenApiExample(
                        "Berhasil masuk",
                        value={
                            "access": "contoh-access-token",
                            "refresh": "contoh-refresh-token",
                            "user": {
                                "id": 1,
                                "email": "budi@example.com",
                                "name": "Budi",
                                "role": "user",
                            },
                        },
                    ),
                ],
            ),
            401: OpenApiResponse(
                response=DetailSerializer,
                description=(
                    "Email atau password salah, atau akun nonaktif. "
                    "Pesannya sama untuk ketiganya."
                ),
                examples=[
                    OpenApiExample(
                        "Gagal masuk",
                        value={
                            "detail": "No active account found with the given credentials"
                        },
                    ),
                ],
            ),
            429: THROTTLED,
        },
    )
)
class LoginView(TokenObtainPairView):
    serializer_class = LoginSerializer
    throttle_scope = "login"


class LogoutView(generics.GenericAPIView):
    serializer_class = LogoutSerializer
    permission_classes = (IsAuthenticated,)

    @extend_schema(
        tags=["Autentikasi"],
        summary="Keluar",
        description=(
            "Mencabut refresh token milik user yang sedang masuk. Access token "
            "yang sudah beredar tetap berlaku sampai habis (15 menit)."
        ),
        examples=[
            OpenApiExample(
                "Contoh permintaan",
                value={"refresh": "contoh-refresh-token"},
                request_only=True,
            ),
        ],
        responses={
            204: OpenApiResponse(
                description="Refresh token dicabut. Tanpa isi respons."
            ),
            400: error_response(
                "Refresh token tidak valid, sudah dicabut, atau milik user lain. "
                "Pesannya sama untuk ketiganya.",
                OpenApiExample(
                    "Refresh token ditolak",
                    value={"refresh": ["Token is invalid or has been revoked."]},
                ),
            ),
            401: UNAUTHORIZED,
        },
    )
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ChangePasswordView(generics.GenericAPIView):
    serializer_class = ChangePasswordSerializer
    permission_classes = (IsAuthenticated,)

    @extend_schema(
        tags=["Password"],
        summary="Ganti password",
        description=(
            "Wajib password lama. Password baru harus lolos validator dan "
            "paling panjang 128 karakter. Setelah berhasil, semua refresh "
            "token user dicabut, jadi semua sesi harus masuk lagi."
        ),
        examples=[
            OpenApiExample(
                "Contoh permintaan",
                value={
                    "old_password": "Kata-Sandi-Kuat-2026",
                    "new_password": "Kata-Sandi-Baru-2026",
                },
                request_only=True,
            ),
        ],
        responses={
            204: OpenApiResponse(description="Password diganti. Tanpa isi respons."),
            400: error_response(
                "Data tidak valid. Pesan dikelompokkan per kolom.",
                OpenApiExample(
                    "Password lama salah",
                    value={"old_password": ["Wrong password."]},
                ),
                OpenApiExample(
                    "Password baru lemah",
                    value={
                        "new_password": [
                            "This password is too common.",
                            "This password is entirely numeric.",
                        ]
                    },
                ),
            ),
            401: UNAUTHORIZED,
        },
    )
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(status=status.HTTP_204_NO_CONTENT)


class PasswordResetRequestView(generics.GenericAPIView):
    serializer_class = PasswordResetRequestSerializer
    permission_classes = (AllowAny,)
    authentication_classes = ()
    throttle_scope = "password_reset"

    @extend_schema(
        tags=["Password"],
        summary="Minta tautan reset password",
        description=(
            "Mengirim email berisi tautan reset (berlaku 1 jam) bila email "
            "terdaftar. Respons selalu sama, baik email terdaftar maupun "
            "tidak, supaya tidak bisa dipakai menebak email yang terdaftar. "
            "Dibatasi 5 permintaan per jam per alamat IP."
        ),
        examples=[
            OpenApiExample(
                "Contoh permintaan",
                value={"email": "budi@example.com"},
                request_only=True,
            ),
        ],
        responses={
            200: OpenApiResponse(
                response=DetailSerializer,
                description="Permintaan diterima.",
                examples=[
                    OpenApiExample(
                        "Permintaan diterima",
                        value={
                            "detail": (
                                "If the email is registered, a reset link has "
                                "been sent."
                            )
                        },
                    ),
                ],
            ),
            400: error_response(
                "Email kosong atau formatnya salah.",
                OpenApiExample(
                    "Format email salah",
                    value={"email": ["Enter a valid email address."]},
                ),
            ),
            429: THROTTLED,
        },
    )
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {"detail": "If the email is registered, a reset link has been sent."}
        )


class PasswordResetConfirmView(generics.GenericAPIView):
    serializer_class = PasswordResetConfirmSerializer
    permission_classes = (AllowAny,)
    authentication_classes = ()

    @extend_schema(
        tags=["Password"],
        summary="Atur password baru lewat tautan reset",
        description=(
            "uid dan token berasal dari tautan di email. Tautan hanya berlaku "
            "sekali dan selama 1 jam. Tautan diperiksa lebih dulu daripada "
            "kekuatan password. Setelah berhasil, semua refresh token user "
            "dicabut."
        ),
        examples=[
            OpenApiExample(
                "Contoh permintaan",
                value={
                    "uid": "MTQ",
                    "token": "contoh-token-dari-email",
                    "new_password": "Kata-Sandi-Baru-2026",
                },
                request_only=True,
            ),
        ],
        responses={
            200: OpenApiResponse(
                response=DetailSerializer,
                description="Password diatur ulang.",
                examples=[
                    OpenApiExample(
                        "Password diatur ulang",
                        value={"detail": "Password has been reset."},
                    ),
                ],
            ),
            400: error_response(
                "Tautan tidak valid, kedaluwarsa, atau sudah dipakai, atau "
                "password baru tidak lolos validator.",
                OpenApiExample(
                    "Tautan tidak valid",
                    value={"detail": "Invalid or expired reset link."},
                ),
                OpenApiExample(
                    "Password baru lemah",
                    value={
                        "new_password": [
                            "This password is too common.",
                            "This password is entirely numeric.",
                        ]
                    },
                ),
            ),
        },
    )
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"detail": "Password has been reset."})


@extend_schema_view(
    post=extend_schema(
        tags=["Autentikasi"],
        summary="Tukar refresh token dengan access token baru",
        description=(
            "Access token baru berlaku 15 menit. Refresh token yang dikirim "
            "tetap berlaku sampai kedaluwarsa (7 hari) atau dicabut lewat "
            "logout, ganti password, atau reset password."
        ),
        examples=[
            OpenApiExample(
                "Contoh permintaan",
                value={"refresh": "contoh-refresh-token"},
                request_only=True,
            ),
        ],
        responses={
            200: OpenApiResponse(
                response=inline_serializer(
                    name="RefreshResponse",
                    fields={"access": serializers.CharField()},
                ),
                description="Access token baru.",
                examples=[
                    OpenApiExample(
                        "Access token baru",
                        value={"access": "contoh-access-token"},
                    ),
                ],
            ),
            400: error_response(
                "Kolom refresh tidak dikirim atau kosong. Pesan dikelompokkan "
                "per kolom.",
                OpenApiExample(
                    "Refresh token tidak dikirim",
                    value={"refresh": ["This field is required."]},
                ),
            ),
            401: OpenApiResponse(
                response=inline_serializer(
                    name="RefreshError",
                    fields={
                        "detail": serializers.CharField(),
                        "code": serializers.CharField(),
                    },
                ),
                description=(
                    "Refresh token tidak valid, kedaluwarsa, atau sudah dicabut."
                ),
                examples=[
                    OpenApiExample(
                        "Token sudah dicabut",
                        value={
                            "detail": "Token is blacklisted",
                            "code": "token_not_valid",
                        },
                    ),
                ],
            ),
        },
    )
)
class RefreshView(TokenRefreshView):
    pass
