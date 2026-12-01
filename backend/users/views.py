from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import (
    OpenApiExample,
    OpenApiResponse,
    extend_schema,
    extend_schema_view,
)
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from config.openapi import UNAUTHORIZED

from .serializers import ProfileSerializer


@extend_schema_view(
    get=extend_schema(
        tags=["Profil"],
        summary="Lihat profil sendiri",
        description=(
            "Mengembalikan data user pemilik access token. Password tidak "
            "pernah ada di respons."
        ),
        responses={
            200: OpenApiResponse(
                response=ProfileSerializer,
                description="Profil user.",
                examples=[
                    OpenApiExample(
                        "Profil",
                        value={
                            "id": 1,
                            "email": "budi@example.com",
                            "name": "Budi",
                            "role": "user",
                        },
                    ),
                ],
            ),
            401: UNAUTHORIZED,
        },
    ),
    patch=extend_schema(
        tags=["Profil"],
        summary="Ubah nama",
        description=(
            "Hanya name yang bisa diubah. Email dan role yang ikut dikirim "
            "diabaikan, bukan ditolak, jadi role tidak bisa dinaikkan lewat "
            "endpoint ini. Respons berbentuk sama dengan GET."
        ),
        examples=[
            OpenApiExample(
                "Contoh permintaan",
                value={"name": "Budi Baru"},
                request_only=True,
            ),
        ],
        responses={
            200: OpenApiResponse(
                response=ProfileSerializer,
                description="Profil setelah diubah.",
                examples=[
                    OpenApiExample(
                        "Profil setelah diubah",
                        value={
                            "id": 1,
                            "email": "budi@example.com",
                            "name": "Budi Baru",
                            "role": "user",
                        },
                    ),
                ],
            ),
            400: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Nama tidak valid. Pesan dikelompokkan per kolom.",
                examples=[
                    OpenApiExample(
                        "Nama kosong",
                        value={"name": ["This field may not be blank."]},
                    ),
                    OpenApiExample(
                        "Nama terlalu panjang",
                        value={
                            "name": [
                                "Ensure this field has no more than 150 characters."
                            ]
                        },
                    ),
                ],
            ),
            401: UNAUTHORIZED,
        },
    ),
)
class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = ProfileSerializer
    permission_classes = (IsAuthenticated,)
    http_method_names = ("get", "patch", "head", "options")

    def get_object(self):
        return self.request.user
