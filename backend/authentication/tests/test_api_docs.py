from django.test import TestCase
from django.urls import reverse
from drf_spectacular.generators import SchemaGenerator

BASE = "/api/v1/auth"

# Kode respons yang didokumentasikan untuk tiap operasi.
EXPECTED_RESPONSES = {
    (f"{BASE}/register/", "post"): {"201", "400", "429"},
    (f"{BASE}/login/", "post"): {"200", "401", "429"},
    (f"{BASE}/token/refresh/", "post"): {"200", "400", "401"},
    (f"{BASE}/logout/", "post"): {"204", "400", "401"},
    (f"{BASE}/password/change/", "post"): {"204", "400", "401"},
    (f"{BASE}/password/reset/request/", "post"): {"200", "400", "429"},
    (f"{BASE}/password/reset/confirm/", "post"): {"200", "400"},
    (f"{BASE}/profile/", "get"): {"200", "401"},
    (f"{BASE}/profile/", "patch"): {"200", "400", "401"},
}

# Operasi yang butuh access token harus ditandai di dokumentasi.
PROTECTED = {
    (f"{BASE}/logout/", "post"),
    (f"{BASE}/password/change/", "post"),
    (f"{BASE}/profile/", "get"),
    (f"{BASE}/profile/", "patch"),
}

HTTP_METHODS = {"get", "post", "put", "patch", "delete"}


class ApiDocsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.schema = SchemaGenerator().get_schema(request=None, public=True)

    def operations(self):
        return {
            (path, method): operation
            for path, item in self.schema["paths"].items()
            for method, operation in item.items()
            if method in HTTP_METHODS
        }

    def test_schema_endpoint_returns_200(self):
        response = self.client.get(reverse("schema"))

        self.assertEqual(response.status_code, 200)

    def test_docs_page_returns_200(self):
        response = self.client.get(reverse("docs"))

        self.assertEqual(response.status_code, 200)

    def test_every_endpoint_is_documented_and_nothing_extra(self):
        self.assertEqual(set(self.operations()), set(EXPECTED_RESPONSES))

    def test_documented_response_codes_match_reality(self):
        for key, expected in EXPECTED_RESPONSES.items():
            with self.subTest(operation=key):
                actual = set(self.operations()[key]["responses"])
                self.assertEqual(actual, expected)

    def test_refresh_without_token_returns_the_documented_400(self):
        response = self.client.post(
            reverse("token-refresh"), {}, content_type="application/json"
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("refresh", response.json())

    def test_profile_has_no_put_operation(self):
        item = self.schema["paths"][f"{BASE}/profile/"]

        self.assertNotIn("put", item)

    def test_every_operation_has_summary_and_tag(self):
        for key, operation in self.operations().items():
            with self.subTest(operation=key):
                self.assertTrue(operation.get("summary"))
                self.assertTrue(operation.get("tags"))

    def test_every_operation_has_a_request_or_response_example(self):
        for key, operation in self.operations().items():
            with self.subTest(operation=key):
                responses = operation["responses"].values()
                has_example = any(
                    "examples" in media or "example" in media
                    for response in responses
                    for media in response.get("content", {}).values()
                )
                self.assertTrue(has_example)

    def test_only_protected_operations_require_a_token(self):
        for key, operation in self.operations().items():
            with self.subTest(operation=key):
                requires_token = any(operation.get("security", []))
                self.assertEqual(requires_token, key in PROTECTED)
