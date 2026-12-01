
from django.test import TestCase
from django.contrib.auth import get_user_model

from rest_framework.test import APITestCase
from rest_framework import status

from .models import (
    WorkshopSettings,
    AuditLog,
    Customer,
    ServiceCategory,
    ServiceItem,
    ServiceItemPrice,
)
from django.core.exceptions import ValidationError

User = get_user_model()


class WorkshopSettingsAPITests(APITestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username="workshopadmin",
            password="AdminPassword123!",
            role="ADMIN",
        )

        self.advisor = User.objects.create_user(
            username="workshopadvisor",
            password="AdvisorPassword123!",
            role="ADVISOR",
        )

        self.url = "/api/workshop/settings/"

    def test_admin_can_view_workshop_settings(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data["workshop_name"],
            "ServiceBay Workshop",
        )

    def test_admin_can_update_workshop_settings(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            self.url,
            {
                "workshop_name": "My ServiceBay Workshop",
                "phone": "9876543210",
                "tax_percentage": "18.00",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        settings = WorkshopSettings.objects.get(pk=1)

        self.assertEqual(
            settings.workshop_name,
            "My ServiceBay Workshop",
        )

    def test_advisor_cannot_access_workshop_settings(self):
        self.client.force_authenticate(user=self.advisor)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_invalid_working_hours_are_rejected(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            self.url,
            {
                "opening_time": "18:00",
                "closing_time": "09:00",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )


class AuditLogAPITests(APITestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username="auditadmin",
            password="AdminPassword123!",
            role="ADMIN",
        )

        self.advisor = User.objects.create_user(
            username="auditadvisor",
            password="AdvisorPassword123!",
            role="ADVISOR",
        )

        self.technician = User.objects.create_user(
            username="audittechnician",
            password="TechnicianPassword123!",
            role="TECHNICIAN",
        )

        self.url = "/api/workshop/audit-logs/"

        self.audit_log = AuditLog.objects.create(
            actor=self.admin,
            action=AuditLog.Action.STAFF_CREATED,
            target_type="Staff",
            target_id="10",
            description="Created staff account: teststaff",
        )

    def test_admin_can_view_audit_logs(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(len(response.data), 1)

        self.assertEqual(
            response.data[0]["action"],
            "STAFF_CREATED",
        )

        self.assertEqual(
            response.data[0]["actor_username"],
            "auditadmin",
        )

    def test_advisor_cannot_view_audit_logs(self):
        self.client.force_authenticate(user=self.advisor)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_technician_cannot_view_audit_logs(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_audit_logs_cannot_be_created_through_api(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            self.url,
            {
                "action": "LOGIN",
                "description": "Fake audit record",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )

    def test_audit_logs_cannot_be_updated_through_api(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            f"{self.url}{self.audit_log.id}/",
            {"description": "Changed description"},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_audit_logs_cannot_be_deleted_through_api(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.delete(
            f"{self.url}{self.audit_log.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

        self.assertTrue(
            AuditLog.objects.filter(
                id=self.audit_log.id
            ).exists()
        )

    
    def test_existing_audit_log_cannot_be_modified(self):
        self.audit_log.description = "Modified audit record"

        with self.assertRaises(ValueError):
            self.audit_log.save()

    def test_existing_audit_log_cannot_be_deleted(self):
        with self.assertRaises(ValueError):
            self.audit_log.delete()

        self.assertTrue(
            AuditLog.objects.filter(id=self.audit_log.id).exists()
        )

    
    def test_audit_logs_cannot_be_bulk_updated(self):
        with self.assertRaises(ValueError):
            AuditLog.objects.filter(
                id=self.audit_log.id
            ).update(
                description="Modified using bulk update"
            )

        self.audit_log.refresh_from_db()

        self.assertEqual(
            self.audit_log.description,
            "Created staff account: teststaff",
        )

    def test_audit_logs_cannot_be_bulk_deleted(self):
        with self.assertRaises(ValueError):
            AuditLog.objects.filter(
                id=self.audit_log.id
            ).delete()

        self.assertTrue(
            AuditLog.objects.filter(
                id=self.audit_log.id
            ).exists()
        )

class CustomerAPITests(APITestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username="customeradmin",
            password="AdminPassword123!",
            role="ADMIN",
        )

        self.advisor = User.objects.create_user(
            username="customeradvisor",
            password="AdvisorPassword123!",
            role="ADVISOR",
        )

        self.technician = User.objects.create_user(
            username="customertechnician",
            password="TechnicianPassword123!",
            role="TECHNICIAN",
        )

        self.url = "/api/workshop/customers/"

        self.customer = Customer.objects.create(
            name="Test Customer",
            phone="9876543210",
            email="customer@example.com",
            address="Malappuram, Kerala",
        )

    def test_admin_can_view_customers(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["name"], "Test Customer")

    def test_advisor_can_view_customers(self):
        self.client.force_authenticate(user=self.advisor)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_admin_can_create_customer(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            self.url,
            {
                "name": "New Customer",
                "phone": "9123456780",
                "email": "newcustomer@example.com",
                "address": "Kozhikode, Kerala",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        self.assertTrue(
            Customer.objects.filter(name="New Customer").exists()
        )

    def test_advisor_can_create_customer(self):
        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            self.url,
            {
                "name": "Advisor Customer",
                "phone": "9988776655",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_technician_cannot_view_customers(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_technician_cannot_create_customer(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.post(
            self.url,
            {
                "name": "Unauthorized Customer",
                "phone": "9876543210",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_unauthenticated_user_cannot_view_customers(self):
        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_admin_can_update_customer(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            f"{self.url}{self.customer.id}/",
            {
                "name": "Updated Customer",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.customer.refresh_from_db()

        self.assertEqual(self.customer.name, "Updated Customer")

    def test_customer_cannot_be_deleted_through_api(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.delete(
            f"{self.url}{self.customer.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )

        self.assertTrue(
            Customer.objects.filter(id=self.customer.id).exists()
        )


class ServiceItemAPITests(APITestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username="serviceadmin",
            password="AdminPassword123!",
            role="ADMIN",
        )

        self.advisor = User.objects.create_user(
            username="serviceadvisor",
            password="AdvisorPassword123!",
            role="ADVISOR",
        )

        self.technician = User.objects.create_user(
            username="servicetechnician",
            password="TechnicianPassword123!",
            role="TECHNICIAN",
        )

        self.category = ServiceCategory.objects.create(
            name="General Service",
            sort_order=1,
        )

        self.url = "/api/workshop/service-items/"

        self.service_item = ServiceItem.objects.create(
            category=self.category,
            code="OIL001",
            name="Engine Oil Change",
            sac_code="998714",
            tax_percentage="18.00",
            standard_hours="1.50",
        )

        self.price = ServiceItemPrice.objects.create(
            service_item=self.service_item,
            vehicle_segment="HATCHBACK",
            labour_rate="500.00",
        )

    def test_admin_can_view_service_items(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]["name"],
            "Engine Oil Change",
        )

    def test_admin_can_create_service_item_with_vehicle_prices(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            self.url,
            {
                "category": self.category.id,
                "code": "BRAKE001",
                "name": "Brake Pad Replacement",
                "malayalam_name": "ബ്രേക്ക് പാഡ് മാറ്റൽ",
                "sac_code": "998714",
                "tax_percentage": "18.00",
                "standard_hours": "2.00",
                "requires_parts": True,
                "is_common": True,
                "sort_order": 2,
                "is_active": True,
                "vehicle_prices": [
                    {
                        "vehicle_segment": "HATCHBACK",
                        "labour_rate": "500.00",
                    },
                    {
                        "vehicle_segment": "SEDAN",
                        "labour_rate": "600.00",
                    },
                    {
                        "vehicle_segment": "SUV",
                        "labour_rate": "800.00",
                    },
                    {
                        "vehicle_segment": "MUV",
                        "labour_rate": "900.00",
                    },
                    {
                        "vehicle_segment": "COMMERCIAL",
                        "labour_rate": "1200.00",
                    },
                ],
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        created_item = ServiceItem.objects.get(
            code="BRAKE001"
        )

        self.assertEqual(
            created_item.vehicle_prices.count(),
            5,
        )

    def test_admin_can_update_service_item(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            f"{self.url}{self.service_item.id}/",
            {
                "name": "Engine Oil and Filter Change",
                "vehicle_prices": [
                    {
                        "vehicle_segment": "HATCHBACK",
                        "labour_rate": "650.00",
                    },
                ],
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.service_item.refresh_from_db()
        self.price.refresh_from_db()

        self.assertEqual(
            self.service_item.name,
            "Engine Oil and Filter Change",
        )

        self.assertEqual(
            self.price.labour_rate,
            650.00,
        )

    def test_advisor_cannot_view_service_items(self):
        self.client.force_authenticate(user=self.advisor)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_technician_cannot_view_service_items(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_advisor_cannot_create_service_item(self):
        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            self.url,
            {
                "category": self.category.id,
                "code": "TEST001",
                "name": "Test Service",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_admin_can_soft_delete_service_item(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.delete(
            f"{self.url}{self.service_item.id}/delete/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT,
        )

        self.service_item.refresh_from_db()

        self.assertTrue(self.service_item.is_deleted)
        self.assertFalse(self.service_item.is_active)

    def test_deleted_service_item_does_not_appear_in_list(self):
        self.service_item.is_deleted = True
        self.service_item.save()

        self.client.force_authenticate(user=self.admin)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)



