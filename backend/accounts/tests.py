
from django.test import TestCase, Client
from django.contrib.auth import get_user_model


User = get_user_model()


class AuthenticationTests(TestCase):

    def setUp(self):
        self.client = Client(enforce_csrf_checks=True)

        self.user = User.objects.create_user(
            username="testadvisor",
            password="TestPassword123!",
            role="ADVISOR",
        )

    def test_csrf_endpoint(self):
        response = self.client.get("/api/auth/csrf/")

        self.assertEqual(response.status_code, 200)
        self.assertIn("csrftoken", response.cookies)

    def test_login_without_csrf_fails(self):
        response = self.client.post(
            "/api/auth/login/",
            {
                "username": "testadvisor",
                "password": "TestPassword123!",
            },
        )

        self.assertEqual(response.status_code, 403)

    def test_login_with_csrf_succeeds(self):
        csrf_response = self.client.get("/api/auth/csrf/")
        csrf_token = csrf_response.cookies["csrftoken"].value

        response = self.client.post(
            "/api/auth/login/",
            {
                "username": "testadvisor",
                "password": "TestPassword123!",
            },
            HTTP_X_CSRFTOKEN=csrf_token,
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])

    def test_current_user_requires_login(self):
        response = self.client.get("/api/auth/me/")

        self.assertEqual(response.status_code, 403)

    def test_new_login_invalidates_previous_session(self):

        # First browser session
        first_client = Client(enforce_csrf_checks=True)

        csrf_response = first_client.get("/api/auth/csrf/")
        first_token = csrf_response.cookies["csrftoken"].value

        first_login = first_client.post(
            "/api/auth/login/",
            {
                "username": "testadvisor",
                "password": "TestPassword123!",
            },
            HTTP_X_CSRFTOKEN=first_token,
        )

        self.assertEqual(first_login.status_code, 200)

        # Second browser session
        second_client = Client(enforce_csrf_checks=True)

        csrf_response = second_client.get("/api/auth/csrf/")
        second_token = csrf_response.cookies["csrftoken"].value

        second_login = second_client.post(
            "/api/auth/login/",
            {
                "username": "testadvisor",
                "password": "TestPassword123!",
            },
            HTTP_X_CSRFTOKEN=second_token,
        )

        self.assertEqual(second_login.status_code, 200)

        # First session should no longer be authenticated
        first_response = first_client.get("/api/auth/me/")

        self.assertEqual(first_response.status_code, 403)

        # Second session should remain authenticated
        second_response = second_client.get("/api/auth/me/")

        self.assertEqual(second_response.status_code, 200)