
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status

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


class StaffAPITests(APITestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username="testadmin",
            password="AdminPassword123!",
            role="ADMIN",
        )

        self.advisor = User.objects.create_user(
            username="testadvisorstaff",
            password="AdvisorPassword123!",
            role="ADVISOR",
        )

        self.technician = User.objects.create_user(
            username="testtechnician",
            password="TechnicianPassword123!",
            role="TECHNICIAN",
        )

        self.other_admin = User.objects.create_user(
            username="anotheradmin",
            password="AnotherPassword123!",
            role="ADMIN",
        )

        self.client.force_authenticate(user=self.admin)

    def test_admin_can_list_only_advisor_and_technician(self):
        response = self.client.get("/api/auth/staff/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        usernames = [user["username"] for user in response.data]

        self.assertIn("testadvisorstaff", usernames)
        self.assertIn("testtechnician", usernames)
        self.assertNotIn("testadmin", usernames)
        self.assertNotIn("anotheradmin", usernames)

    def test_admin_cannot_create_another_admin(self):
        response = self.client.post(
            "/api/auth/staff/",
            {
                "username": "newadmin",
                "password": "StrongPassword123!XYZ",
                "role": "ADMIN",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertFalse(
            User.objects.filter(username="newadmin").exists()
        )

    def test_admin_cannot_change_staff_role_to_admin(self):
        response = self.client.patch(
            f"/api/auth/staff/{self.advisor.id}/",
            {"role": "ADMIN"},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.advisor.refresh_from_db()
        self.assertEqual(self.advisor.role, "ADVISOR")

    def test_admin_cannot_access_another_admin_account(self):
        response = self.client.get(
            f"/api/auth/staff/{self.other_admin.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_advisor_cannot_access_staff_management(self):
        self.client.force_authenticate(user=self.advisor)

        response = self.client.get("/api/auth/staff/")

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_staff_password_is_saved_as_hash(self):
        response = self.client.post(
            "/api/auth/staff/",
            {
                "username": "newtechnician",
                "password": "StrongPassword123!XYZ",
                "role": "TECHNICIAN",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        new_user = User.objects.get(username="newtechnician")

        self.assertNotEqual(
            new_user.password,
            "StrongPassword123!XYZ",
        )

        self.assertTrue(
            new_user.check_password("StrongPassword123!XYZ")
        )
    
    def test_admin_cannot_delete_staff_account(self):
        response = self.client.delete(
            f"/api/auth/staff/{self.advisor.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )

        self.assertTrue(
            User.objects.filter(id=self.advisor.id).exists()
        )

