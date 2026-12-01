from drf_spectacular.utils import OpenApiExample, OpenApiResponse, inline_serializer
from rest_framework import serializers

# Bentuk respons {"detail": "..."} yang dipakai banyak endpoint.
DetailSerializer = inline_serializer(
    name="Detail",
    fields={"detail": serializers.CharField()},
)

UNAUTHORIZED = OpenApiResponse(
    response=DetailSerializer,
    description="Access token tidak ada atau tidak valid.",
    examples=[
        OpenApiExample(
            "Tanpa token",
            value={"detail": "Authentication credentials were not provided."},
        ),
    ],
)

THROTTLED = OpenApiResponse(
    response=DetailSerializer,
    description="Terlalu banyak permintaan. Coba lagi setelah beberapa saat.",
    examples=[
        OpenApiExample(
            "Terlalu banyak permintaan",
            value={
                "detail": "Request was throttled. Expected available in 52 seconds."
            },
        ),
    ],
)
