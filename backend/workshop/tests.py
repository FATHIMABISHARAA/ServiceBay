
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework.test import APITestCase
from rest_framework import status
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
import base64
from io import BytesIO
from PIL import Image
from django.db import connection, DatabaseError, transaction
from decimal import Decimal
from django.urls import reverse
from datetime import timedelta
from django.utils import timezone
from .models import (
    WorkshopSettings,
    AuditLog,
    Customer,
    Vehicle,
    JobCard,
    JobComplaint,
    JobPhoto,

    ServiceCategory,
    ServiceItem,
    ServiceItemPrice,
    Part,
    VehicleMake,
    VehicleModel,
    ComplaintCategory,
    ComplaintItem,
    ComplaintServiceMap,
    ServicePartKit,
    ServicePackage,
    ServicePackageItem,
    JobWorkItem,
    JobPartItem,
    ConsentLog,
    Estimate,
    EstimateDecisionLog,
    EstimateItemDecisionLog,
    EstimateComplaint,

    EstimateItem,
    ConsentRequest,
    ConsentRequestItem,
    FinalBill,
    FinalBillItem,
    FinancialYearSequence,
)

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

    def test_admin_can_soft_delete_customer(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.delete(
            f"{self.url}{self.customer.id}/delete/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT,
        )

        self.customer.refresh_from_db()

        self.assertTrue(self.customer.is_deleted)
        self.assertFalse(self.customer.is_active)


    def test_deleted_customer_does_not_appear_in_list(self):
        self.customer.is_deleted = True
        self.customer.is_active = False
        self.customer.save()

        self.client.force_authenticate(user=self.admin)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)
    def test_customer_creator_is_recorded(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            self.url,
            {
                "name": "Creator Test Customer",
                "phone": "9000011111",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        customer = Customer.objects.get(
            name="Creator Test Customer"
        )

        self.assertEqual(customer.created_by, self.admin)

    def test_customer_search_by_name_and_phone(self):
        Customer.objects.create(
            name="Fathima Bishara",
            phone="9123456780",
        )

        self.client.force_authenticate(user=self.admin)

        name_response = self.client.get(
            self.url,
            {"search": "Fathima"},
        )

        self.assertEqual(name_response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(name_response.data), 1)
        self.assertEqual(
            name_response.data[0]["name"],
            "Fathima Bishara",
        )

        phone_response = self.client.get(
            self.url,
            {"search": "9123456780"},
        )

        self.assertEqual(phone_response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(phone_response.data), 1)
        self.assertEqual(
            phone_response.data[0]["name"],
            "Fathima Bishara",
        )

    def test_customer_search_by_whatsapp_alternate_phone_and_code(self):
        Customer.objects.create(
            code="CUST-SEARCH-01",
            name="Search Fields Customer",
            phone="9000000001",
            whatsapp_number="9000000002",
            alternate_phone="9000000003",
        )

        self.client.force_authenticate(user=self.admin)

        for search_term in (
            "9000000002",
            "9000000003",
            "CUST-SEARCH-01",
        ):
            with self.subTest(search=search_term):
                response = self.client.get(
                    self.url,
                    {"search": search_term},
                )

                self.assertEqual(
                    response.status_code,
                    status.HTTP_200_OK,
                )
                self.assertEqual(len(response.data), 1)
                self.assertEqual(
                    response.data[0]["name"],
                    "Search Fields Customer",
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

    def test_advisor_can_view_service_items(self):
        self.client.force_authenticate(user=self.advisor)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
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

class PartAPITests(APITestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username="partadmin",
            password="AdminPassword123!",
            role="ADMIN",
        )

        self.advisor = User.objects.create_user(
            username="partadvisor",
            password="AdvisorPassword123!",
            role="ADVISOR",
        )

        self.technician = User.objects.create_user(
            username="parttechnician",
            password="TechnicianPassword123!",
            role="TECHNICIAN",
        )

        self.url = "/api/workshop/parts/"

        self.part = Part.objects.create(
            code="OILFILTER001",
            name="Engine Oil Filter",
            part_number="OF-1001",
            hsn_code="84212300",
            unit_of_measure="Piece",
            selling_price="350.00",
            tax_rate="18.00",
            created_by=self.admin,
        )

    def test_admin_can_view_parts(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]["name"],
            "Engine Oil Filter",
        )

    def test_admin_can_create_part(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            self.url,
            {
                "code": "BRAKEPAD001",
                "name": "Front Brake Pad",
                "part_number": "BP-2001",
                "hsn_code": "87083000",
                "unit_of_measure": "Set",
                "selling_price": "1200.00",
                "tax_rate": "18.00",
                "is_active": True,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        created_part = Part.objects.get(
            code="BRAKEPAD001"
        )

        self.assertEqual(
            created_part.selling_price,
            1200.00,
        )

        self.assertEqual(
            created_part.created_by,
            self.admin,
        )

    def test_admin_can_update_part(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            f"{self.url}{self.part.id}/",
            {
                "selling_price": "400.00",
                "is_active": False,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.part.refresh_from_db()

        self.assertEqual(
            self.part.selling_price,
            400.00,
        )

        self.assertFalse(self.part.is_active)

    def test_advisor_can_view_parts(self):
        self.client.force_authenticate(user=self.advisor)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

    def test_technician_cannot_view_parts(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_advisor_cannot_create_part(self):
        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            self.url,
            {
                "code": "TEST001",
                "name": "Test Part",
                "unit_of_measure": "Piece",
                "selling_price": "100.00",
                "tax_rate": "18.00",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_deleted_part_is_not_visible(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.delete(
            f"{self.url}{self.part.id}/delete/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT,
        )

        self.part.refresh_from_db()

        self.assertTrue(self.part.is_deleted)
        self.assertFalse(self.part.is_active)

        list_response = self.client.get(self.url)

        self.assertEqual(
            list_response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(len(list_response.data), 0)

    def test_part_is_not_permanently_deleted(self):
        self.client.force_authenticate(user=self.admin)

        self.client.delete(
            f"{self.url}{self.part.id}/delete/"
        )

        self.assertTrue(
            Part.objects.filter(
                id=self.part.id
            ).exists()
        )
class VehicleMakeAPITests(APITestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username="vehiclemakeadmin",
            password="AdminPassword123!",
            role="ADMIN",
        )

        self.advisor = User.objects.create_user(
            username="vehiclemakeadvisor",
            password="AdvisorPassword123!",
            role="ADVISOR",
        )

        self.technician = User.objects.create_user(
            username="vehiclemaketechnician",
            password="TechnicianPassword123!",
            role="TECHNICIAN",
        )

        self.url = "/api/workshop/vehicle-makes/"

        self.make = VehicleMake.objects.create(
            name="Hyundai",
            created_by=self.admin,
        )

    def test_admin_can_view_vehicle_makes(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["name"], "Hyundai")

    def test_admin_can_create_vehicle_make(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            self.url,
            {
                "name": "Toyota",
                "is_active": True,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        make = VehicleMake.objects.get(name="Toyota")

        self.assertEqual(make.created_by, self.admin)

    def test_admin_can_update_vehicle_make(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            f"{self.url}{self.make.id}/",
            {
                "name": "Hyundai Motors",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.make.refresh_from_db()

        self.assertEqual(self.make.name, "Hyundai Motors")

    def test_advisor_cannot_view_vehicle_makes(self):
        self.client.force_authenticate(user=self.advisor)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_technician_cannot_view_vehicle_makes(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_admin_can_soft_delete_vehicle_make(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.delete(
            f"{self.url}{self.make.id}/delete/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT,
        )

        self.make.refresh_from_db()

        self.assertTrue(self.make.is_deleted)
        self.assertFalse(self.make.is_active)

    def test_deleted_vehicle_make_does_not_appear_in_list(self):
        self.make.is_deleted = True
        self.make.save()

        self.client.force_authenticate(user=self.admin)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(len(response.data), 0)

    def test_vehicle_make_is_not_permanently_deleted(self):
        self.client.force_authenticate(user=self.admin)

        self.client.delete(
            f"{self.url}{self.make.id}/delete/"
        )

        self.assertTrue(
            VehicleMake.objects.filter(
                id=self.make.id
            ).exists()
        )
class VehicleModelAPITests(APITestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username="vehiclemodeladmin",
            password="AdminPassword123!",
            role="ADMIN",
        )

        self.advisor = User.objects.create_user(
            username="vehiclemodeladvisor",
            password="AdvisorPassword123!",
            role="ADVISOR",
        )

        self.technician = User.objects.create_user(
            username="vehiclemodeltechnician",
            password="TechnicianPassword123!",
            role="TECHNICIAN",
        )

        self.make = VehicleMake.objects.create(
            name="Hyundai",
            created_by=self.admin,
        )

        self.vehicle_model = VehicleModel.objects.create(
            make=self.make,
            name="i20",
            vehicle_segment="HATCHBACK",
            created_by=self.admin,
        )

        self.url = "/api/workshop/vehicle-models/"

    def test_admin_can_view_vehicle_models(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["name"], "i20")
        self.assertEqual(response.data[0]["make_name"], "Hyundai")

    def test_admin_can_create_vehicle_model(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            self.url,
            {
                "make": self.make.id,
                "name": "Creta",
                "vehicle_segment": "SUV",
                "is_active": True,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        vehicle_model = VehicleModel.objects.get(
            make=self.make,
            name="Creta",
        )

        self.assertEqual(
            vehicle_model.vehicle_segment,
            "SUV",
        )

        self.assertEqual(
            vehicle_model.created_by,
            self.admin,
        )

    def test_admin_can_update_vehicle_model(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            f"{self.url}{self.vehicle_model.id}/",
            {
                "name": "i20 N Line",
                "vehicle_segment": "HATCHBACK",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.vehicle_model.refresh_from_db()

        self.assertEqual(
            self.vehicle_model.name,
            "i20 N Line",
        )

    def test_advisor_can_view_vehicle_models(self):
        self.client.force_authenticate(user=self.advisor)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

    def test_technician_cannot_view_vehicle_models(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_advisor_cannot_create_vehicle_model(self):
        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            self.url,
            {
                "make": self.make.id,
                "name": "Venue",
                "vehicle_segment": "SUV",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_admin_can_soft_delete_vehicle_model(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.delete(
            f"{self.url}{self.vehicle_model.id}/delete/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT,
        )

        self.vehicle_model.refresh_from_db()

        self.assertTrue(self.vehicle_model.is_deleted)
        self.assertFalse(self.vehicle_model.is_active)

    def test_deleted_vehicle_model_does_not_appear_in_list(self):
        self.vehicle_model.is_deleted = True
        self.vehicle_model.save()

        self.client.force_authenticate(user=self.admin)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(len(response.data), 0)

    def test_vehicle_model_is_not_permanently_deleted(self):
        self.client.force_authenticate(user=self.admin)

        self.client.delete(
            f"{self.url}{self.vehicle_model.id}/delete/"
        )

        self.assertTrue(
            VehicleModel.objects.filter(
                id=self.vehicle_model.id
            ).exists()
        )

class ComplaintCategoryAPITests(APITestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username="complaintadmin",
            password="AdminPassword123!",
            role="ADMIN",
        )

        self.advisor = User.objects.create_user(
            username="complaintadvisor",
            password="AdminPassword123!",
            role="ADVISOR",
        )

        self.url = "/api/workshop/complaint-categories/"

    def test_admin_can_create_complaint_category(self):
        self.client.force_authenticate(user=self.admin)

        data = {
            "name": "Engine",
            "sort_order": 1,
            "is_active": True,
        }

        response = self.client.post(self.url, data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(ComplaintCategory.objects.count(), 1)

        category = ComplaintCategory.objects.first()
        self.assertEqual(category.name, "Engine")
        self.assertEqual(category.created_by, self.admin)

    def test_admin_can_list_complaint_categories(self):
        ComplaintCategory.objects.create(
            name="Engine",
            created_by=self.admin,
        )

        self.client.force_authenticate(user=self.admin)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_advisor_cannot_create_complaint_category(self):
        self.client.force_authenticate(user=self.advisor)

        data = {
            "name": "Electrical",
            "sort_order": 2,
            "is_active": True,
        }

        response = self.client.post(self.url, data)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_update_complaint_category(self):
        category = ComplaintCategory.objects.create(
            name="Engine",
            created_by=self.admin,
        )

        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            f"{self.url}{category.id}/",
            {"name": "Engine Problems"},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        category.refresh_from_db()
        self.assertEqual(category.name, "Engine Problems")

    def test_admin_can_soft_delete_complaint_category(self):
        category = ComplaintCategory.objects.create(
            name="Engine",
            created_by=self.admin,
        )

        self.client.force_authenticate(user=self.admin)

        response = self.client.delete(
            f"{self.url}{category.id}/delete/"
        )

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        category.refresh_from_db()
        self.assertTrue(category.is_deleted)
        self.assertFalse(category.is_active)

    def test_deleted_categories_are_not_listed(self):
        ComplaintCategory.objects.create(
            name="Engine",
            is_deleted=True,
            is_active=False,
            created_by=self.admin,
        )

        self.client.force_authenticate(user=self.admin)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

class ComplaintItemAPITests(APITestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username="itemadmin",
            password="AdminPassword123!",
            role="ADMIN",
        )

        self.advisor = User.objects.create_user(
            username="itemadvisor",
            password="AdminPassword123!",
            role="ADVISOR",
        )

        self.category = ComplaintCategory.objects.create(
            name="Engine",
            created_by=self.admin,
        )

        self.url = "/api/workshop/complaint-items/"

    def test_admin_can_create_complaint_item(self):
        self.client.force_authenticate(user=self.admin)

        data = {
            "category": self.category.id,
            "name": "Engine Noise",
            "malayalam_name": "എഞ്ചിൻ ശബ്ദം",
            "is_active": True,
        }

        response = self.client.post(self.url, data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(ComplaintItem.objects.count(), 1)

        item = ComplaintItem.objects.first()
        self.assertEqual(item.name, "Engine Noise")
        self.assertEqual(item.created_by, self.admin)

    def test_admin_can_list_complaint_items(self):
        ComplaintItem.objects.create(
            category=self.category,
            name="Engine Noise",
            created_by=self.admin,
        )

        self.client.force_authenticate(user=self.admin)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_advisor_cannot_create_complaint_item(self):
        self.client.force_authenticate(user=self.advisor)

        data = {
            "category": self.category.id,
            "name": "Engine Noise",
        }

        response = self.client.post(self.url, data)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_update_complaint_item(self):
        item = ComplaintItem.objects.create(
            category=self.category,
            name="Engine Noise",
            created_by=self.admin,
        )

        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            f"{self.url}{item.id}/",
            {"name": "Abnormal Engine Noise"},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        item.refresh_from_db()
        self.assertEqual(item.name, "Abnormal Engine Noise")

    def test_admin_can_soft_delete_complaint_item(self):
        item = ComplaintItem.objects.create(
            category=self.category,
            name="Engine Noise",
            created_by=self.admin,
        )

        self.client.force_authenticate(user=self.admin)

        response = self.client.delete(
            f"{self.url}{item.id}/delete/"
        )

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        item.refresh_from_db()
        self.assertTrue(item.is_deleted)
        self.assertFalse(item.is_active)

    def test_deleted_complaint_items_are_not_listed(self):
        ComplaintItem.objects.create(
            category=self.category,
            name="Engine Noise",
            is_deleted=True,
            is_active=False,
            created_by=self.admin,
        )

        self.client.force_authenticate(user=self.admin)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

class ComplaintServiceMapAPITests(APITestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username="mappingadmin",
            password="AdminPassword123!",
            role="ADMIN",
        )

        self.advisor = User.objects.create_user(
            username="mappingadvisor",
            password="AdminPassword123!",
            role="ADVISOR",
        )

        self.category = ComplaintCategory.objects.create(
            name="Engine",
            created_by=self.admin,
        )

        self.complaint = ComplaintItem.objects.create(
            category=self.category,
            name="Engine Noise",
            created_by=self.admin,
        )

        self.service_category = ServiceCategory.objects.create(
            name="General Service",
            created_by=self.admin,
        )

        self.service = ServiceItem.objects.create(
            category=self.service_category,
            code="ENG001",
            name="Engine Inspection",
            created_by=self.admin,
        )

        self.url = "/api/workshop/complaint-service-maps/"

    def test_admin_can_create_complaint_service_mapping(self):
        self.client.force_authenticate(user=self.admin)

        data = {
            "complaint_item": self.complaint.id,
            "service_item": self.service.id,
            "mapping_type": "AUTO_ADD",
            "is_active": True,
        }

        response = self.client.post(self.url, data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(ComplaintServiceMap.objects.count(), 1)

        mapping = ComplaintServiceMap.objects.first()
        self.assertEqual(mapping.mapping_type, "AUTO_ADD")
        self.assertEqual(mapping.created_by, self.admin)

    def test_admin_can_list_complaint_service_mappings(self):
        ComplaintServiceMap.objects.create(
            complaint_item=self.complaint,
            service_item=self.service,
            mapping_type="SUGGEST",
            created_by=self.admin,
        )

        self.client.force_authenticate(user=self.admin)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_advisor_cannot_create_complaint_service_mapping(self):
        self.client.force_authenticate(user=self.advisor)

        data = {
            "complaint_item": self.complaint.id,
            "service_item": self.service.id,
            "mapping_type": "SUGGEST",
        }

        response = self.client.post(self.url, data)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_update_complaint_service_mapping(self):
        mapping = ComplaintServiceMap.objects.create(
            complaint_item=self.complaint,
            service_item=self.service,
            mapping_type="SUGGEST",
            created_by=self.admin,
        )

        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            f"{self.url}{mapping.id}/",
            {"mapping_type": "AUTO_ADD"},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        mapping.refresh_from_db()
        self.assertEqual(mapping.mapping_type, "AUTO_ADD")

    def test_admin_can_soft_delete_complaint_service_mapping(self):
        mapping = ComplaintServiceMap.objects.create(
            complaint_item=self.complaint,
            service_item=self.service,
            created_by=self.admin,
        )

        self.client.force_authenticate(user=self.admin)

        response = self.client.delete(
            f"{self.url}{mapping.id}/delete/"
        )

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        mapping.refresh_from_db()
        self.assertTrue(mapping.is_deleted)
        self.assertFalse(mapping.is_active)

    def test_deleted_mappings_are_not_listed(self):
        ComplaintServiceMap.objects.create(
            complaint_item=self.complaint,
            service_item=self.service,
            is_deleted=True,
            is_active=False,
            created_by=self.admin,
        )

        self.client.force_authenticate(user=self.admin)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    def test_invalid_mapping_type_is_rejected(self):
        self.client.force_authenticate(user=self.admin)

        data = {
            "complaint_item": self.complaint.id,
            "service_item": self.service.id,
            "mapping_type": "INVALID",
        }

        response = self.client.post(self.url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class ServicePartKitAPITests(APITestCase):

    def setUp(self):

        self.admin = User.objects.create_user(
            username="kitadmin",
            password="TestPass123!",
            role="ADMIN",
        )

        self.client.force_authenticate(user=self.admin)

        self.category = ServiceCategory.objects.create(
            name="Engine Services",
        )

        self.service_item = ServiceItem.objects.create(
            category=self.category,
            code="ENG001",
            name="Engine Oil Change",
        )

        self.part = Part.objects.create(
            code="OIL001",
            name="Engine Oil",
            selling_price=750,
        )

        self.list_url = "/api/workshop/service-part-kits/"

    def test_create_service_part_kit(self):

        response = self.client.post(
            self.list_url,
            {
                "service_item": self.service_item.id,
                "part": self.part.id,
                "quantity": "3.00",
                "is_optional": False,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(ServicePartKit.objects.count(), 1)

    def test_list_service_part_kits(self):

        ServicePartKit.objects.create(
            service_item=self.service_item,
            part=self.part,
            quantity=2,
        )

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_update_service_part_kit(self):

        kit = ServicePartKit.objects.create(
            service_item=self.service_item,
            part=self.part,
            quantity=2,
        )

        response = self.client.patch(
            f"{self.list_url}{kit.id}/",
            {"quantity": "4.00"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        kit.refresh_from_db()
        self.assertEqual(str(kit.quantity), "4.00")

    def test_soft_delete_service_part_kit(self):

        kit = ServicePartKit.objects.create(
            service_item=self.service_item,
            part=self.part,
        )

        response = self.client.delete(
            f"{self.list_url}{kit.id}/delete/"
        )

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        kit.refresh_from_db()
        self.assertTrue(kit.is_deleted)
        self.assertFalse(kit.is_active)

    def test_duplicate_service_part_kit_rejected(self):

        ServicePartKit.objects.create(
            service_item=self.service_item,
            part=self.part,
        )

        response = self.client.post(
            self.list_url,
            {
                "service_item": self.service_item.id,
                "part": self.part.id,
                "quantity": "1.00",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_inactive_part_rejected(self):

        self.part.is_active = False
        self.part.save()

        response = self.client.post(
            self.list_url,
            {
                "service_item": self.service_item.id,
                "part": self.part.id,
                "quantity": "1.00",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class ServicePackageAPITests(APITestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username="packageadmin",
            password="testpass123",
            role="ADMIN",
        )
        self.client.force_authenticate(user=self.admin)

    def test_create_service_package(self):
        data = {
            "name": "Basic Service Package",
            "description": "Basic vehicle maintenance",
        }

        response = self.client.post(
            "/api/workshop/service-packages/",
            data,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            response.data["name"],
            "Basic Service Package",
        )

    def test_list_service_packages(self):
        ServicePackage.objects.create(
            name="Basic Package",
            created_by=self.admin,
        )

        response = self.client.get(
            "/api/workshop/service-packages/"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)


    def test_advisor_can_list_active_service_packages(self):
        ServicePackage.objects.create(
            name="Advisor Package",
            created_by=self.admin,
        )

        advisor = User.objects.create_user(
            username="packageadvisor",
            password="testpass123",
            role="ADVISOR",
        )

        self.client.force_authenticate(user=advisor)

        response = self.client.get(
            "/api/workshop/service-packages/"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["name"], "Advisor Package")

    def test_advisor_cannot_create_service_package(self):
        advisor = User.objects.create_user(
            username="packageadvisorcreate",
            password="testpass123",
            role="ADVISOR",
        )

        self.client.force_authenticate(user=advisor)

        response = self.client.post(
            "/api/workshop/service-packages/",
            {"name": "Unauthorized Package"},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )
    def test_update_service_package(self):
        package = ServicePackage.objects.create(
            name="Basic Package",
            created_by=self.admin,
        )

        response = self.client.patch(
            f"/api/workshop/service-packages/{package.id}/",
            {"name": "Premium Package"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "Premium Package")

    def test_soft_delete_service_package(self):
        package = ServicePackage.objects.create(
            name="Basic Package",
            created_by=self.admin,
        )

        response = self.client.delete(
            f"/api/workshop/service-packages/{package.id}/delete/"
        )

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        package.refresh_from_db()

        self.assertTrue(package.is_deleted)
        self.assertFalse(package.is_active)

    def test_duplicate_service_package_name_rejected(self):
        ServicePackage.objects.create(
            name="Basic Package",
            created_by=self.admin,
        )

        response = self.client.post(
            "/api/workshop/service-packages/",
            {"name": "basic package"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class ServicePackageItemAPITests(APITestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username="packageitemadmin",
            password="testpass123",
            role="ADMIN",
        )
        self.client.force_authenticate(user=self.admin)

        self.category = ServiceCategory.objects.create(
            name="Package Test Category",
        )

        self.service_item = ServiceItem.objects.create(
            category=self.category,
            code="PKG001",
            name="Package Test Service",
        )

        self.package = ServicePackage.objects.create(
            name="Package Item Test",
            created_by=self.admin,
        )

    def test_create_service_package_item(self):
        data = {
            "service_package": self.package.id,
            "service_item": self.service_item.id,
            "quantity": "1.00",
        }

        response = self.client.post(
            "/api/workshop/service-package-items/",
            data,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["quantity"], "1.00")

    def test_list_service_package_items(self):
        ServicePackageItem.objects.create(
            service_package=self.package,
            service_item=self.service_item,
            created_by=self.admin,
        )

        response = self.client.get(
            "/api/workshop/service-package-items/"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_advisor_can_list_active_service_package_items(self):
        ServicePackageItem.objects.create(
            service_package=self.package,
            service_item=self.service_item,
            created_by=self.admin,
        )

        advisor = User.objects.create_user(
            username="packageitemadvisor",
            password="testpass123",
            role="ADVISOR",
        )

        self.client.force_authenticate(user=advisor)

        response = self.client.get(
            "/api/workshop/service-package-items/"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_advisor_cannot_create_service_package_item(self):
        advisor = User.objects.create_user(
            username="packageitemadvisorcreate",
            password="testpass123",
            role="ADVISOR",
        )

        self.client.force_authenticate(user=advisor)

        response = self.client.post(
            "/api/workshop/service-package-items/",
            {
                "service_package": self.package.id,
                "service_item": self.service_item.id,
                "quantity": "1.00",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )
    def test_update_service_package_item(self):
        package_item = ServicePackageItem.objects.create(
            service_package=self.package,
            service_item=self.service_item,
            created_by=self.admin,
        )

        response = self.client.patch(
            f"/api/workshop/service-package-items/{package_item.id}/",
            {"quantity": "2.00"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["quantity"], "2.00")

    def test_soft_delete_service_package_item(self):
        package_item = ServicePackageItem.objects.create(
            service_package=self.package,
            service_item=self.service_item,
            created_by=self.admin,
        )

        response = self.client.delete(
            f"/api/workshop/service-package-items/{package_item.id}/delete/"
        )

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        package_item.refresh_from_db()

        self.assertTrue(package_item.is_deleted)
        self.assertFalse(package_item.is_active)

    def test_duplicate_service_item_rejected(self):
        ServicePackageItem.objects.create(
            service_package=self.package,
            service_item=self.service_item,
            created_by=self.admin,
        )

        response = self.client.post(
            "/api/workshop/service-package-items/",
            {
                "service_package": self.package.id,
                "service_item": self.service_item.id,
                "quantity": "1.00",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_inactive_service_item_rejected(self):
        self.service_item.is_active = False
        self.service_item.save()

        response = self.client.post(
            "/api/workshop/service-package-items/",
            {
                "service_package": self.package.id,
                "service_item": self.service_item.id,
                "quantity": "1.00",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class VehicleAPITests(APITestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username="vehicleadmin",
            password="AdminPassword123!",
            role="ADMIN",
        )

        self.advisor = User.objects.create_user(
            username="vehicleadvisor",
            password="AdvisorPassword123!",
            role="ADVISOR",
        )

        self.technician = User.objects.create_user(
            username="vehicletechnician",
            password="TechnicianPassword123!",
            role="TECHNICIAN",
        )

        self.url = "/api/workshop/vehicles/"

        self.customer = Customer.objects.create(
            name="Vehicle Test Customer",
            phone="9876500001",
        )

        self.make = VehicleMake.objects.create(
            name="Maruti Suzuki",
        )

        self.vehicle_model = VehicleModel.objects.create(
            make=self.make,
            name="Swift",
            vehicle_segment="HATCHBACK",
        )

        self.vehicle = Vehicle.objects.create(
            customer=self.customer,
            vehicle_model=self.vehicle_model,
            registration_number="KL 10 AB 1234",
        )

    def test_admin_can_view_vehicles(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_advisor_can_view_vehicles(self):
        self.client.force_authenticate(user=self.advisor)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_admin_can_create_vehicle(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            self.url,
            {
                "customer": self.customer.id,
                "vehicle_model": self.vehicle_model.id,
                "registration_number": "KL 11 CD 5678",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            response.data["registration_number"],
            "KL11CD5678",
        )

    def test_advisor_can_create_vehicle(self):
        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            self.url,
            {
                "customer": self.customer.id,
                "vehicle_model": self.vehicle_model.id,
                "registration_number": "KL 12 EF 9012",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)


    def test_technician_cannot_view_vehicles(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_technician_cannot_create_vehicle(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.post(
            self.url,
            {
                "customer": self.customer.id,
                "vehicle_model": self.vehicle_model.id,
                "registration_number": "KL 13 GH 1234",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_unauthenticated_user_cannot_view_vehicles(self):
        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_admin_can_update_vehicle(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            f"{self.url}{self.vehicle.id}/",
            {
                "registration_number": "KL 10 XY 9999",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.vehicle.refresh_from_db()

        self.assertEqual(
            self.vehicle.registration_number,
            "KL10XY9999",
        )

    def test_admin_can_soft_delete_vehicle(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.delete(
            f"{self.url}{self.vehicle.id}/delete/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT,
        )

        self.vehicle.refresh_from_db()

        self.assertTrue(self.vehicle.is_deleted)
        self.assertFalse(self.vehicle.is_active)

    def test_deleted_vehicle_does_not_appear_in_list(self):
        self.vehicle.is_deleted = True
        self.vehicle.is_active = False
        self.vehicle.save()

        self.client.force_authenticate(user=self.admin)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(len(response.data), 0)

    def test_vehicle_creator_is_recorded(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            self.url,
            {
                "customer": self.customer.id,
                "vehicle_model": self.vehicle_model.id,
                "registration_number": "KL 14 JK 5678",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        vehicle = Vehicle.objects.get(
            registration_number="KL14JK5678"
        )

        self.assertEqual(vehicle.created_by, self.admin)


    def test_vehicle_segment_is_returned_from_vehicle_model(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.get(
            f"{self.url}{self.vehicle.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            response.data["vehicle_segment"],
            "HATCHBACK",
        )
        self.assertEqual(
            response.data["vehicle_model_name"],
            "Swift",
        )
        self.assertEqual(
            response.data["make_name"],
            "Maruti Suzuki",
        )

    def test_vehicle_search_by_registration_number_normalized(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.get(
            self.url,
            {"search": "KL 10 AB 1234"},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]["registration_number"],
            "KL10AB1234",
        )

    def test_vehicle_search_by_customer_make_and_model(self):
        self.client.force_authenticate(user=self.admin)

        search_cases = (
            ("Vehicle Test Customer", 1),
            ("9876500001", 1),
            ("Maruti", 1),
            ("Swift", 1),
            ("Nonexistent", 0),
        )

        for search_term, expected_count in search_cases:
            with self.subTest(search=search_term):
                response = self.client.get(
                    self.url,
                    {"search": search_term},
                )

                self.assertEqual(
                    response.status_code,
                    status.HTTP_200_OK,
                )
                self.assertEqual(
                    len(response.data),
                    expected_count,
                )

class JobCardAPITests(APITestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username="jobadmin",
            password="AdminPassword123!",
            role="ADMIN",
        )

        self.advisor = User.objects.create_user(
            username="jobadvisor",
            password="AdminPassword123!",
            role="ADVISOR",
        )

        self.technician = User.objects.create_user(
            username="jobtechnician",
            password="AdminPassword123!",
            role="TECHNICIAN",
        )

        self.customer = Customer.objects.create(
            name="Job Test Customer",
            phone="9876500001",
        )

        self.make = VehicleMake.objects.create(
            name="Maruti Suzuki",
        )

        self.vehicle_model = VehicleModel.objects.create(
            make=self.make,
            name="Swift",
            vehicle_segment="HATCHBACK",
        )

        self.vehicle = Vehicle.objects.create(
            customer=self.customer,
            vehicle_model=self.vehicle_model,
            registration_number="KL 10 AB 1234",
        )

        self.url = "/api/workshop/job-cards/"

        self.data = {
            "customer": self.customer.id,
            "vehicle": self.vehicle.id,
            "odometer_reading": 25000,
            "fuel_level": "Half",
            "advisor_notes": "Vehicle received for service.",
        }

    def test_admin_can_create_job_card(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            self.url,
            self.data,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            response.data["job_card_number"].startswith("JC/")
        )
        self.assertEqual(response.data["status"], "RECEIVED")
        self.assertEqual(
            response.data["created_by"],
            self.admin.id,
        )

    def test_advisor_can_create_job_card(self):
        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            self.url,
            self.data,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_advisor_can_save_job_card_accessory_checklist(self):
        self.client.force_authenticate(user=self.advisor)

        accessories = {
            "stereo": True,
            "speakers": True,
            "spare_wheel": False,
            "jack": True,
            "tool_kit": True,
            "floor_mats": False,
            "mirrors": True,
            "wheel_caps": True,
            "documents": False,
            "first_aid_kit": True,
        }

        payload = {
            **self.data,
            "accessory_checklist": accessories,
        }

        response = self.client.post(
            self.url,
            payload,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            response.data["accessory_checklist"],
            accessories,
        )

        from .models import JobCard

        job_card = JobCard.objects.get(id=response.data["id"])

        self.assertEqual(
            job_card.accessory_checklist,
            accessories,
        )

    def test_admin_can_list_job_cards(self):
        from .models import JobCard

        job_card = JobCard.objects.create(
            customer=self.customer,
            vehicle=self.vehicle,
            odometer_reading=25000,
            created_by=self.admin,
        )

        self.client.force_authenticate(user=self.admin)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_admin_can_retrieve_job_card(self):
        from .models import JobCard

        job_card = JobCard.objects.create(
            customer=self.customer,
            vehicle=self.vehicle,
            odometer_reading=25000,
            created_by=self.admin,
        )

        self.client.force_authenticate(user=self.admin)

        response = self.client.get(
            f"{self.url}{job_card.id}/"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data["job_card_number"],
            job_card.job_card_number,
        )
        self.assertEqual(
            response.data["customer_phone"],
            "9876500001",
        )

    def test_job_card_saves_selected_master_complaint(self):
        from .models import (
            ComplaintCategory,
            ComplaintItem,
            JobComplaint,
        )

        category = ComplaintCategory.objects.create(
            name="Engine Complaints",
        )

        complaint = ComplaintItem.objects.create(
            category=category,
            name="Engine noise",
            malayalam_name="എഞ്ചിൻ ശബ്ദം",
        )

        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            self.url,
            {
                **self.data,
                "complaint_entries": [
                    {"complaint_item": complaint.id},
                ],
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
            response.data,
        )

        saved = JobComplaint.objects.get(
            complaint_item=complaint,
        )

        self.assertEqual(saved.complaint_name, "Engine noise")
        self.assertEqual(saved.malayalam_name, "എഞ്ചിൻ ശബ്ദം")
        self.assertFalse(saved.is_custom)
        self.assertEqual(saved.created_by, self.admin)

    def test_job_card_saves_custom_complaint(self):
        from .models import JobComplaint

        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            self.url,
            {
                **self.data,
                "complaint_entries": [
                    {
                        "custom_text": "Unusual noise from front wheel",
                    },
                ],
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
            response.data,
        )

        saved = JobComplaint.objects.get()

        self.assertEqual(
            saved.complaint_name,
            "Unusual noise from front wheel",
        )
        self.assertTrue(saved.is_custom)
        self.assertIsNone(saved.complaint_item)

    def test_job_card_retrieves_saved_complaints(self):
        from .models import (
            ComplaintCategory,
            ComplaintItem,
            JobCard,
            JobComplaint,
        )

        category = ComplaintCategory.objects.create(
            name="Brake Complaints",
        )

        complaint = ComplaintItem.objects.create(
            category=category,
            name="Brake noise",
        )

        job_card = JobCard.objects.create(
            customer=self.customer,
            vehicle=self.vehicle,
            odometer_reading=25000,
            created_by=self.admin,
        )

        JobComplaint.objects.create(
            job_card=job_card,
            complaint_item=complaint,
            complaint_name=complaint.name,
            malayalam_name=complaint.malayalam_name,
            is_custom=False,
            created_by=self.admin,
        )

        self.client.force_authenticate(user=self.admin)

        response = self.client.get(
            f"{self.url}{job_card.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(len(response.data["complaints"]), 1)
        self.assertEqual(
            response.data["complaints"][0]["complaint_name"],
            "Brake noise",
        )

    def test_job_card_rejects_inactive_complaint(self):
        from .models import (
            ComplaintCategory,
            ComplaintItem,
            JobCard,
        )

        category = ComplaintCategory.objects.create(
            name="Suspension Complaints",
        )

        complaint = ComplaintItem.objects.create(
            category=category,
            name="Suspension noise",
            is_active=False,
        )

        self.client.force_authenticate(user=self.admin)

        existing_count = JobCard.objects.count()

        response = self.client.post(
            self.url,
            {
                **self.data,
                "complaint_entries": [
                    {"complaint_item": complaint.id},
                ],
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertEqual(
            JobCard.objects.count(),
            existing_count,
        )

    def test_job_card_rejects_vehicle_of_another_customer(self):
        another_customer = Customer.objects.create(
            name="Another Customer",
            phone="9876500002",
        )

        another_vehicle = Vehicle.objects.create(
            customer=another_customer,
            vehicle_model=self.vehicle_model,
            registration_number="KL 10 CD 5678",
        )

        self.client.force_authenticate(user=self.admin)

        data = {
            **self.data,
            "vehicle": another_vehicle.id,
        }

        response = self.client.post(
            self.url,
            data,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("vehicle", response.data)

    def test_job_card_rejects_inactive_customer(self):
        self.customer.is_active = False
        self.customer.save()

        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            self.url,
            self.data,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("customer", response.data)

    def test_job_card_rejects_inactive_vehicle(self):
        self.vehicle.is_active = False
        self.vehicle.save()

        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            self.url,
            self.data,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("vehicle", response.data)

    def test_technician_cannot_access_job_cards(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_technician_cannot_create_job_card(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.post(
            self.url,
            self.data,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_update_job_card(self):
        from .models import JobCard

        job_card = JobCard.objects.create(
            customer=self.customer,
            vehicle=self.vehicle,
            odometer_reading=25000,
            created_by=self.admin,
        )

        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            f"{self.url}{job_card.id}/",
            {"odometer_reading": 26000},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["odometer_reading"], 26000)

    def test_unauthenticated_user_cannot_access_job_cards(self):
        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

class JobPhotoAPITests(APITestCase):

    def setUp(self):
        User = get_user_model()

        self.admin = User.objects.create_user(
            username="photo_admin",
            password="testpass123",
            role="ADMIN",
        )

        self.customer = Customer.objects.create(
            name="Photo Test Customer",
            phone="9876543210",
        )

        self.make = VehicleMake.objects.create(name="Test Make")

        self.vehicle_model = VehicleModel.objects.create(
            make=self.make,
            name="Test Model",
            vehicle_segment="HATCHBACK",
        )

        self.vehicle = Vehicle.objects.create(
            customer=self.customer,
            vehicle_model=self.vehicle_model,
            registration_number="KL10AB1234",
        )

        self.job_card = JobCard.objects.create(
            job_card_number="JC-PHOTO-001",
            customer=self.customer,
            vehicle=self.vehicle,
            odometer_reading=10000,
            created_by=self.admin,
        )

        self.client.force_authenticate(user=self.admin)

        self.url = (
            f"/api/workshop/job-cards/{self.job_card.id}/photos/"
        )

    def make_image(self):
        image_buffer = BytesIO()

        Image.new(
            "RGB",
            (100, 100),
            color="white",
        ).save(image_buffer, format="PNG")

        image_buffer.seek(0)

        return SimpleUploadedFile(
            "vehicle.png",
            image_buffer.getvalue(),
            content_type="image/png",
        )

    def test_admin_can_upload_photo(self):
        response = self.client.post(
            self.url,
            {
                "photo": self.make_image(),
                "photo_type": "FRONT",
                "caption": "Front view",
            },
            format="multipart",
        )
        print("PHOTO UPLOAD ERROR:", response.data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(JobPhoto.objects.count(), 1)

    def test_duplicate_required_angle_is_rejected(self):
        JobPhoto.objects.create(
            job_card=self.job_card,
            photo=self.make_image(),
            photo_type="FRONT",
        )

        response = self.client.post(
            self.url,
            {
                "photo": self.make_image(),
                "photo_type": "FRONT",
            },
            format="multipart",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_multiple_damage_photos_are_allowed(self):
        for _ in range(2):
            response = self.client.post(
                self.url,
                {
                    "photo": self.make_image(),
                    "photo_type": "DAMAGE",
                },
                format="multipart",
            )
            print("DAMAGE UPLOAD ERROR:", response.data)
            self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        self.assertEqual(
            JobPhoto.objects.filter(
                job_card=self.job_card,
                photo_type="DAMAGE",
            ).count(),
            2,
        )

    def test_admin_can_list_job_photos(self):
        JobPhoto.objects.create(
            job_card=self.job_card,
            photo=self.make_image(),
            photo_type="FRONT",
        )

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)


class WorksheetAPITests(APITestCase):


    def setUp(self):
        self.admin = User.objects.create_user(
            username="worksheetadmin",
            password="AdminPassword123!",
            role="ADMIN",
        )

        self.advisor = User.objects.create_user(
            username="worksheetadvisor",
            password="AdminPassword123!",
            role="ADVISOR",
            max_discount_percentage="10.00",
        )

        self.customer = Customer.objects.create(
            name="Worksheet Customer",
            phone="9876500011",
        )

        self.make = VehicleMake.objects.create(
            name="Worksheet Make",
        )

        self.vehicle_model = VehicleModel.objects.create(
            make=self.make,
            name="Worksheet Model",
            vehicle_segment="HATCHBACK",
        )

        self.vehicle = Vehicle.objects.create(
            customer=self.customer,
            vehicle_model=self.vehicle_model,
            registration_number="KL10XY1234",
        )

        self.job_card = JobCard.objects.create(
            customer=self.customer,
            vehicle=self.vehicle,
            odometer_reading=15000,
            created_by=self.admin,
        )

        self.category = ServiceCategory.objects.create(
            name="Worksheet Services",
        )

        self.service_item = ServiceItem.objects.create(
            category=self.category,
            code="WORK001",
            name="Engine Oil Change",
            tax_percentage="18.00",
        )

        self.service_price = ServiceItemPrice.objects.create(
            service_item=self.service_item,
            vehicle_segment="HATCHBACK",
            labour_rate="500.00",
        )

        self.part = Part.objects.create(
            code="WORKPART001",
            name="Oil Filter",
            unit_of_measure="Piece",
            selling_price="350.00",
            tax_rate="18.00",
            created_by=self.admin,
        )

        self.work_url = (
            f"/api/workshop/job-cards/{self.job_card.id}/work-items/"
        )

        self.part_url = (
            f"/api/workshop/job-cards/{self.job_card.id}/part-items/"
        )

    def test_advisor_can_add_service_work_item(self):
        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            self.work_url,
            {
                "service_item": self.service_item.id,
                "quantity": "1.00",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        item = JobWorkItem.objects.get(job_card=self.job_card)

        self.assertEqual(item.labour_rate, 500)
        self.assertEqual(item.consent_status, "PENDING")

    def test_service_labour_rate_is_snapshotted(self):
        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            self.work_url,
            {
                "service_item": self.service_item.id,
                "quantity": "1.00",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        self.service_price.labour_rate = "700.00"
        self.service_price.save()

        item = JobWorkItem.objects.get(job_card=self.job_card)

        self.assertEqual(item.labour_rate, 500)

    def test_advisor_cannot_exceed_discount_limit_for_service(self):
        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            self.work_url,
            {
                "service_item": self.service_item.id,
                "quantity": "1.00",
                "discount_amount": "60.00",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertEqual(JobWorkItem.objects.count(), 0)

    def test_advisor_can_apply_discount_within_limit(self):
        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            self.work_url,
            {
                "service_item": self.service_item.id,
                "quantity": "1.00",
                "discount_amount": "50.00",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_admin_can_apply_higher_service_discount(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            self.work_url,
            {
                "service_item": self.service_item.id,
                "quantity": "1.00",
                "discount_amount": "100.00",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_advisor_can_add_part(self):
        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            self.part_url,
            {
                "part": self.part.id,
                "quantity": "1.00",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        item = JobPartItem.objects.get(job_card=self.job_card)

        self.assertEqual(item.unit_price, 350)
        self.assertEqual(item.consent_status, "PENDING")

    def test_part_selling_price_is_snapshotted(self):
        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            self.part_url,
            {
                "part": self.part.id,
                "quantity": "1.00",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        self.part.selling_price = "450.00"
        self.part.save()

        item = JobPartItem.objects.get(job_card=self.job_card)

        self.assertEqual(item.unit_price, 350)

    def test_advisor_cannot_exceed_discount_limit_for_part(self):
        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            self.part_url,
            {
                "part": self.part.id,
                "quantity": "1.00",
                "discount_amount": "40.00",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertEqual(JobPartItem.objects.count(), 0)

    def test_completed_job_card_rejects_work_item(self):
        self.job_card.status = JobCard.Status.COMPLETED
        self.job_card.save()

        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            self.work_url,
            {
                "service_item": self.service_item.id,
                "quantity": "1.00",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_cancelled_job_card_rejects_part_item(self):
        self.job_card.status = JobCard.Status.CANCELLED
        self.job_card.save()

        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            self.part_url,
            {
                "part": self.part.id,
                "quantity": "1.00",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_changing_approved_work_quantity_requires_reconsent(self):
        self.client.force_authenticate(user=self.advisor)

        item = self.create_work_item()

        # First approve the work item.
        consent_response = self.client.post(
            self.get_consent_url("work", item.id),
            {
                "decision": "APPROVED",
                "notes": "Customer approved.",
                "consent_channel": "PHONE",
                "consenting_person": "Test Customer",
            },
            format="json",
        )

        self.assertEqual(
            consent_response.status_code,
            status.HTTP_200_OK,
        )

        item.refresh_from_db()
        self.assertEqual(item.consent_status, "APPROVED")

        # Change its quantity.
        update_response = self.client.patch(
            f"{self.work_url}{item.id}/",
            {"quantity": "3.00"},
            format="json",
        )

        self.assertEqual(
            update_response.status_code,
            status.HTTP_200_OK,
        )

        item.refresh_from_db()

        self.assertEqual(item.quantity, Decimal("3.00"))
        self.assertEqual(item.consent_status, "PENDING")

        reconsent_log = ConsentLog.objects.filter(
            work_item=item,
            event_type=ConsentLog.EventType.RECONSENT_REQUIRED,
        ).latest("recorded_at")
        self.assertIsNone(reconsent_log.decision)

        self.assertEqual(
            reconsent_log.notes,
            "Approved work item pricing changed. "
            "Fresh customer consent is required.",
        )


    def test_consent_rounds_progress_from_one_to_three(self):
        self.client.force_authenticate(user=self.advisor)

        item = self.create_work_item()

        # Round 1: Initial advisor consent.
        first_response = self.client.post(
            self.get_consent_url("work", item.id),
            {
                "decision": "APPROVED",
                "consent_channel": "PHONE",
                "consenting_person": "Test Customer",
            },
            format="json",
        )

        self.assertEqual(first_response.status_code, status.HTTP_200_OK)

        first_log = ConsentLog.objects.filter(
            work_item=item,
            event_type=ConsentLog.EventType.DECISION,
        ).order_by("-id").first()

        self.assertEqual(first_log.consent_round, 1)

        # Change approved work pricing to require Round 2 consent.
        update_response = self.client.patch(
            f"{self.work_url}{item.id}/",
            {"quantity": "3.00"},
            format="json",
        )

        self.assertEqual(update_response.status_code, status.HTTP_200_OK)

        reconsent_log = ConsentLog.objects.filter(
            work_item=item,
            event_type=ConsentLog.EventType.RECONSENT_REQUIRED,
        ).order_by("-id").first()

        self.assertEqual(reconsent_log.consent_round, 2)

        # Create a public consent request. It must reuse Round 2.
        request_response = self.client.post(
            f"/api/workshop/job-cards/{self.job_card.id}/consent-requests/"
        )

        self.assertEqual(
            request_response.status_code,
            status.HTTP_201_CREATED,
        )

        consent_request = ConsentRequest.objects.get(
            id=request_response.data["consent_request_id"]
        )

        self.assertEqual(consent_request.consent_round, 2)

        snapshot = ConsentRequestItem.objects.get(
            consent_request=consent_request,
            item_type=ConsentRequestItem.ItemType.WORK,
        )

        # Customer approves the item through the public link.
        self.client.force_authenticate(user=None)

        public_url = reverse(
            "public-consent-detail",
            kwargs={"token": consent_request.token},
        )

        public_response = self.client.post(
            public_url,
            {
                "customer_name": "Test Customer",
                "approved_item_ids": [snapshot.id],
            },
            format="json",
        )

        self.assertEqual(public_response.status_code, status.HTTP_200_OK)
        self.assertEqual(public_response.data["consent_round"], 2)

        item.refresh_from_db()
        self.assertEqual(item.consent_status, "APPROVED")

        second_log = ConsentLog.objects.filter(
            work_item=item,
            event_type=ConsentLog.EventType.DECISION,
        ).order_by("-id").first()

        self.assertEqual(second_log.consent_round, 2)

        # Change approved pricing again. This must create Round 3.
        self.client.force_authenticate(user=self.advisor)

        second_update_response = self.client.patch(
            f"{self.work_url}{item.id}/",
            {"quantity": "4.00"},
            format="json",
        )

        self.assertEqual(
            second_update_response.status_code,
            status.HTTP_200_OK,
        )

        third_log = ConsentLog.objects.filter(
            work_item=item,
            event_type=ConsentLog.EventType.RECONSENT_REQUIRED,
        ).order_by("-id").first()

        self.assertEqual(third_log.consent_round, 3)



    def test_changing_approved_work_discount_requires_reconsent(self):
        self.client.force_authenticate(user=self.advisor)

        item = self.create_work_item()

        consent_response = self.client.post(
            self.get_consent_url("work", item.id),
            {
                "decision": "APPROVED",
                "notes": "Customer approved.",
                "consent_channel": "PHONE",
                "consenting_person": "Test Customer",
            },
            format="json",
        )

        self.assertEqual(
            consent_response.status_code,
            status.HTTP_200_OK,
        )

        update_response = self.client.patch(
            f"{self.work_url}{item.id}/",
            {"discount_amount": "40.00"},
            format="json",
        )

        self.assertEqual(
            update_response.status_code,
            status.HTTP_200_OK,
        )

        item.refresh_from_db()

        self.assertEqual(item.discount_amount, Decimal("40.00"))
        self.assertEqual(item.consent_status, "PENDING")

        self.assertTrue(
            ConsentLog.objects.filter(
                work_item=item,
                event_type=ConsentLog.EventType.RECONSENT_REQUIRED,
            ).exists()
        )


    def test_changing_approved_work_resets_linked_part_consent(self):
        self.client.force_authenticate(user=self.advisor)

        work_item = self.create_work_item()

        part_response = self.client.post(
            self.part_url,
            {
                "part": self.part.id,
                "work_item": work_item.id,
                "quantity": "1.00",
            },
            format="json",
        )

        self.assertEqual(
            part_response.status_code,
            status.HTTP_201_CREATED,
        )

        part_item = JobPartItem.objects.get(
            job_card=self.job_card,
            work_item=work_item,
        )

        # Approve the parent work item.
        consent_response = self.client.post(
            self.get_consent_url("work", work_item.id),
            {
                "decision": "APPROVED",
                "notes": "Customer approved work and linked part.",
                "consent_channel": "PHONE",
                "consenting_person": "Test Customer",

            },
            format="json",
        )

        self.assertEqual(
            consent_response.status_code,
            status.HTTP_200_OK,
        )

        work_item.refresh_from_db()
        part_item.refresh_from_db()

        self.assertEqual(work_item.consent_status, "APPROVED")
        self.assertEqual(part_item.consent_status, "APPROVED")

        # Change parent work quantity.
        update_response = self.client.patch(
            f"{self.work_url}{work_item.id}/",
            {"quantity": "3.00"},
            format="json",
        )

        self.assertEqual(
            update_response.status_code,
            status.HTTP_200_OK,
        )

        work_item.refresh_from_db()
        part_item.refresh_from_db()

        self.assertEqual(work_item.consent_status, "PENDING")
        self.assertEqual(part_item.consent_status, "PENDING")

        part_reconsent_log = ConsentLog.objects.get(
            part_item=part_item,
            event_type=ConsentLog.EventType.RECONSENT_REQUIRED,
        )

        self.assertIsNone(part_reconsent_log.decision)

    def test_reconsent_resets_selected_optional_kit_part(self):
        self.client.force_authenticate(user=self.advisor)

        work_item, _, part_item = self.create_optional_kit_part()

        part_item.is_selected = True
        part_item.save(update_fields=["is_selected"])

        consent_response = self.client.post(
            self.get_consent_url("work", work_item.id),
            {
                "decision": "APPROVED",
                "notes": "Customer approved.",
                "consent_channel": "PHONE",
                "consenting_person": "Test Customer",
            },
            format="json",
        )

        self.assertEqual(
            consent_response.status_code,
            status.HTTP_200_OK,
        )

        update_response = self.client.patch(
            f"{self.work_url}{work_item.id}/",
            {"quantity": "2.00"},
            format="json",
        )

        self.assertEqual(
            update_response.status_code,
            status.HTTP_200_OK,
        )

        work_item.refresh_from_db()
        part_item.refresh_from_db()

        self.assertEqual(work_item.consent_status, "PENDING")
        self.assertEqual(part_item.consent_status, "PENDING")

        self.assertTrue(
            ConsentLog.objects.filter(
                part_item=part_item,
                event_type=ConsentLog.EventType.RECONSENT_REQUIRED,
                decision=None,
            ).exists()
        )

    def test_reconsent_skips_unselected_optional_kit_part(self):
        self.client.force_authenticate(user=self.advisor)

        work_item, _, part_item = self.create_optional_kit_part()

        consent_response = self.client.post(
            self.get_consent_url("work", work_item.id),
            {
                "decision": "APPROVED",
                "notes": "Customer approved.",
                "consent_channel": "PHONE",
                "consenting_person": "Test Customer",
            },
            format="json",
        )

        self.assertEqual(
            consent_response.status_code,
            status.HTTP_200_OK,
        )

        update_response = self.client.patch(
            f"{self.work_url}{work_item.id}/",
            {"quantity": "2.00"},
            format="json",
        )

        self.assertEqual(
            update_response.status_code,
            status.HTTP_200_OK,
        )

        work_item.refresh_from_db()
        part_item.refresh_from_db()

        self.assertEqual(work_item.consent_status, "PENDING")
        self.assertFalse(part_item.is_selected)
        self.assertEqual(part_item.consent_status, "PENDING")

        self.assertFalse(
            ConsentLog.objects.filter(
                part_item=part_item,
                event_type=ConsentLog.EventType.RECONSENT_REQUIRED,
            ).exists()
        )


    def test_updating_pending_work_does_not_create_reconsent_log(self):
        self.client.force_authenticate(user=self.advisor)

        item = self.create_work_item()

        initial_log_count = ConsentLog.objects.filter(
            work_item=item,
            event_type=ConsentLog.EventType.RECONSENT_REQUIRED,
        ).count()

        response = self.client.patch(
            f"{self.work_url}{item.id}/",
            {"quantity": "3.00"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        item.refresh_from_db()

        self.assertEqual(item.consent_status, "PENDING")

        final_log_count = ConsentLog.objects.filter(
            work_item=item,
            event_type=ConsentLog.EventType.RECONSENT_REQUIRED,
        ).count()

        self.assertEqual(final_log_count, initial_log_count)

    def create_work_item(self):
        response = self.client.post(
            self.work_url,
            {
                "service_item": self.service_item.id,
                "quantity": "2.00",
                "discount_amount": "50.00",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        return JobWorkItem.objects.get(job_card=self.job_card)

    def create_part_item(self):
        response = self.client.post(
            self.part_url,
            {
                "part": self.part.id,
                "quantity": "2.00",
                "discount_amount": "30.00",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        return JobPartItem.objects.get(job_card=self.job_card)

    def get_consent_url(self, item_type, item_id):
        return (
            f"/api/workshop/job-cards/{self.job_card.id}/"
            f"{item_type}/{item_id}/consent/"
        )

    def create_public_consent_request(self):
        self.client.force_authenticate(user=self.advisor)

        work_item = self.create_work_item()
        part_item = self.create_part_item()

        response = self.client.post(
            f"/api/workshop/job-cards/{self.job_card.id}/consent-requests/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        consent_request = ConsentRequest.objects.get(
            id=response.data["consent_request_id"]
        )

        return consent_request, work_item, part_item


    def test_completed_consent_link_can_be_reopened_read_only(self):
        consent_request, work_item, part_item = (
            self.create_public_consent_request()
        )

        work_snapshot = ConsentRequestItem.objects.get(
            consent_request=consent_request,
            item_type=ConsentRequestItem.ItemType.WORK,
        )

        part_snapshot = ConsentRequestItem.objects.get(
            consent_request=consent_request,
            item_type=ConsentRequestItem.ItemType.PART,
        )

        url = reverse(
            "public-consent-detail",
            kwargs={"token": consent_request.token},
        )

        self.client.force_authenticate(user=None)

        post_response = self.client.post(
            url,
            {
                "customer_name": "Test Customer",
                "approved_item_ids": [work_snapshot.id],
            },
            format="json",
        )

        self.assertEqual(
            post_response.status_code,
            status.HTTP_200_OK,
        )

        # Reopen the same public link after completion.
        get_response = self.client.get(url)

        self.assertEqual(
            get_response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            get_response.data["consent_request"]["status"],
            ConsentRequest.Status.COMPLETED,
        )

        returned_items = {
            item["id"]: item
            for item in get_response.data["items"]
        }

        self.assertEqual(
            returned_items[work_snapshot.id]["consent_status"],
            JobWorkItem.ConsentStatus.APPROVED,
        )

        self.assertEqual(
            returned_items[part_snapshot.id]["consent_status"],
            JobPartItem.ConsentStatus.DECLINED,
        )

        self.assertEqual(
            len(get_response.data["pending_items"]),
            0,
        )


    def test_new_consent_request_cancels_previous_pending_request(self):
        first_request, work_item, part_item = (
            self.create_public_consent_request()
        )

        # Create another request while the first is still pending.
        second_response = self.client.post(
            f"/api/workshop/job-cards/{self.job_card.id}/consent-requests/"
        )

        self.assertEqual(
            second_response.status_code,
            status.HTTP_201_CREATED,
        )

        second_request = ConsentRequest.objects.get(
            id=second_response.data["consent_request_id"]
        )

        first_request.refresh_from_db()

        self.assertEqual(
            first_request.status,
            ConsentRequest.Status.CANCELLED,
        )

        self.assertEqual(
            second_request.status,
            ConsentRequest.Status.PENDING,
        )

        self.assertNotEqual(first_request.token, second_request.token)

        # Only the latest link should remain usable.
        self.client.force_authenticate(user=None)

        first_url = reverse(
            "public-consent-detail",
            kwargs={"token": first_request.token},
        )

        second_url = reverse(
            "public-consent-detail",
            kwargs={"token": second_request.token},
        )

        first_get = self.client.get(first_url)
        second_get = self.client.get(second_url)

        self.assertEqual(first_get.status_code, status.HTTP_410_GONE)
        self.assertEqual(second_get.status_code, status.HTTP_200_OK)


    def test_expired_consent_request_link_returns_gone(self):
        consent_request, work_item, part_item = (
            self.create_public_consent_request()
        )

        consent_request.expires_at = timezone.now() - timedelta(days=1)
        consent_request.save(update_fields=["expires_at"])

        self.client.force_authenticate(user=None)

        url = reverse(
            "public-consent-detail",
            kwargs={"token": consent_request.token},
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_410_GONE)

        consent_request.refresh_from_db()

        self.assertEqual(
            consent_request.status,
            ConsentRequest.Status.EXPIRED,
        )

    def test_public_consent_link_shows_pending_items_and_totals(self):
        consent_request, work_item, part_item = (
            self.create_public_consent_request()
        )

        self.client.force_authenticate(user=None)

        url = reverse(
            "public-consent-detail",
            kwargs={"token": consent_request.token},
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertEqual(
            response.data["customer"]["name"],
            self.customer.name,
        )

        self.assertEqual(
            response.data["vehicle"]["registration_number"],
            self.vehicle.registration_number,
        )

        self.assertEqual(len(response.data["pending_items"]), 2)

        self.assertEqual(
            response.data["totals"]["current_approved_total"],
            "0.00",
        )

        self.assertEqual(
            response.data["totals"]["pending_total"],
            "1911.60",
        )

        self.assertEqual(
            response.data["totals"]["revised_total_if_all_approved"],
            "1911.60",
        )


    def test_customer_can_approve_selected_items_and_decline_unselected_items(self):
        consent_request, work_item, part_item = (
            self.create_public_consent_request()
        )

        work_snapshot = ConsentRequestItem.objects.get(
            consent_request=consent_request,
            item_type=ConsentRequestItem.ItemType.WORK,
        )

        url = reverse(
            "public-consent-detail",
            kwargs={"token": consent_request.token},
        )

        self.client.force_authenticate(user=None)

        response = self.client.post(
            url,
            {
                "customer_name": "Worksheet Customer",
                "approved_item_ids": [work_snapshot.id],
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        work_item.refresh_from_db()
        part_item.refresh_from_db()
        consent_request.refresh_from_db()

        self.assertEqual(
            work_item.consent_status,
            JobWorkItem.ConsentStatus.APPROVED,
        )

        self.assertEqual(
            part_item.consent_status,
            JobPartItem.ConsentStatus.DECLINED,
        )

        self.assertEqual(
            consent_request.status,
            ConsentRequest.Status.COMPLETED,
        )

        self.assertEqual(response.data["approved_items"], 1)
        self.assertEqual(response.data["declined_items"], 1)

        self.assertEqual(
            response.data["consent_round"],
            consent_request.consent_round,
        )

        work_log = ConsentLog.objects.get(work_item=work_item)
        part_log = ConsentLog.objects.get(part_item=part_item)

        for log in [work_log, part_log]:
            self.assertEqual(
                log.consent_channel,
                ConsentLog.ConsentChannel.ONLINE,
            )

            self.assertEqual(
                log.consenting_person,
                "Worksheet Customer",
            )

            self.assertEqual(
                log.customer_ip,
                "127.0.0.1",
            )

            self.assertEqual(
                log.consent_round,
                consent_request.consent_round,
            )

        self.assertEqual(
            work_log.decision,
            ConsentLog.ConsentDecision.APPROVED,
        )

        self.assertEqual(
            part_log.decision,
            ConsentLog.ConsentDecision.DECLINED,
        )

    def test_public_consent_approves_linked_part_without_duplicate_snapshot(self):
        self.client.force_authenticate(user=self.advisor)

        work_item = self.create_work_item()

        part_response = self.client.post(
            self.part_url,
            {
                "part": self.part.id,
                "work_item": work_item.id,
                "quantity": "1.00",
            },
            format="json",
        )

        self.assertEqual(
            part_response.status_code,
            status.HTTP_201_CREATED,
        )

        part_item = JobPartItem.objects.get(
            job_card=self.job_card,
            work_item=work_item,
        )

        request_response = self.client.post(
            f"/api/workshop/job-cards/{self.job_card.id}/consent-requests/"
        )

        self.assertEqual(
            request_response.status_code,
            status.HTTP_201_CREATED,
        )

        consent_request = ConsentRequest.objects.get(
            id=request_response.data["consent_request_id"]
        )

        # Only the parent work item should appear in the request.
        snapshots = ConsentRequestItem.objects.filter(
            consent_request=consent_request
        )

        self.assertEqual(snapshots.count(), 1)

        work_snapshot = snapshots.get(
            item_type=ConsentRequestItem.ItemType.WORK
        )

        self.assertFalse(
            snapshots.filter(
                item_type=ConsentRequestItem.ItemType.PART
            ).exists()
        )

        self.client.force_authenticate(user=None)

        url = reverse(
            "public-consent-detail",
            kwargs={"token": consent_request.token},
        )

        response = self.client.post(
            url,
            {
                "customer_name": "Worksheet Customer",
                "approved_item_ids": [work_snapshot.id],
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        work_item.refresh_from_db()
        part_item.refresh_from_db()

        self.assertEqual(
            work_item.consent_status,
            JobWorkItem.ConsentStatus.APPROVED,
        )

        self.assertEqual(
            part_item.consent_status,
            JobPartItem.ConsentStatus.APPROVED,
        )

        work_log = ConsentLog.objects.get(work_item=work_item)
        part_log = ConsentLog.objects.get(part_item=part_item)

        self.assertEqual(
            work_log.decision,
            ConsentLog.ConsentDecision.APPROVED,
        )

        self.assertEqual(
            part_log.decision,
            ConsentLog.ConsentDecision.APPROVED,
        )

        self.assertEqual(
            work_log.consent_round,
            part_log.consent_round,
        )

    def test_public_consent_declining_work_also_declines_linked_part(self):
        self.client.force_authenticate(user=self.advisor)

        work_item = self.create_work_item()

        part_response = self.client.post(
            self.part_url,
            {
                "part": self.part.id,
                "work_item": work_item.id,
                "quantity": "1.00",
            },
            format="json",
        )

        self.assertEqual(
            part_response.status_code,
            status.HTTP_201_CREATED,
        )

        part_item = JobPartItem.objects.get(
            job_card=self.job_card,
            work_item=work_item,
        )

        request_response = self.client.post(
            f"/api/workshop/job-cards/{self.job_card.id}/consent-requests/"
        )

        self.assertEqual(
            request_response.status_code,
            status.HTTP_201_CREATED,
        )

        consent_request = ConsentRequest.objects.get(
            id=request_response.data["consent_request_id"]
        )

        self.client.force_authenticate(user=None)

        url = reverse(
            "public-consent-detail",
            kwargs={"token": consent_request.token},
        )

        response = self.client.post(
            url,
            {
                "customer_name": "Worksheet Customer",
                "approved_item_ids": [],
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        work_item.refresh_from_db()
        part_item.refresh_from_db()

        self.assertEqual(
            work_item.consent_status,
            JobWorkItem.ConsentStatus.DECLINED,
        )

        self.assertEqual(
            part_item.consent_status,
            JobPartItem.ConsentStatus.DECLINED,
        )

        work_log = ConsentLog.objects.get(work_item=work_item)
        part_log = ConsentLog.objects.get(part_item=part_item)

        self.assertEqual(
            work_log.decision,
            ConsentLog.ConsentDecision.DECLINED,
        )

        self.assertEqual(
            part_log.decision,
            ConsentLog.ConsentDecision.DECLINED,
        )

        self.assertEqual(
            work_log.consent_round,
            part_log.consent_round,
        )

    def test_completed_public_consent_request_cannot_be_submitted_again(self):
        consent_request, work_item, part_item = (
            self.create_public_consent_request()
        )

        work_snapshot = ConsentRequestItem.objects.get(
            consent_request=consent_request,
            item_type=ConsentRequestItem.ItemType.WORK,
        )

        url = reverse(
            "public-consent-detail",
            kwargs={"token": consent_request.token},
        )

        self.client.force_authenticate(user=None)

        first_response = self.client.post(
            url,
            {
                "customer_name": "Worksheet Customer",
                "approved_item_ids": [work_snapshot.id],
            },
            format="json",
        )

        self.assertEqual(
            first_response.status_code,
            status.HTTP_200_OK,
        )

        second_response = self.client.post(
            url,
            {
                "customer_name": "Worksheet Customer",
                "approved_item_ids": [],
            },
            format="json",
        )

        self.assertEqual(
            second_response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_advisor_can_approve_work_item(self):
        self.client.force_authenticate(user=self.advisor)
        item = self.create_work_item()

        response = self.client.post(
            self.get_consent_url("work", item.id),
            {
                "decision": "APPROVED",
                "notes": "Customer approved the service.",
                "consent_channel": "PHONE",
                "consenting_person": "Test Customer",
            },
            format="json",
        )
        print("CONSENT RESPONSE:", response.status_code, response.data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        item.refresh_from_db()
        self.assertEqual(item.consent_status, "APPROVED")

        log = ConsentLog.objects.get(work_item=item)
        self.assertEqual(log.decision, "APPROVED")
        self.assertEqual(log.recorded_by, self.advisor)
        self.assertEqual(log.quantity, item.quantity)
        self.assertEqual(log.unit_price, item.labour_rate)
        self.assertEqual(log.discount_amount, item.discount_amount)

    def test_advisor_can_approve_part_item(self):
        self.client.force_authenticate(user=self.advisor)
        item = self.create_part_item()

        response = self.client.post(
            self.get_consent_url("part", item.id),
            {
                "decision": "APPROVED",
                "consent_channel": "PHONE",
                "consenting_person": "Test Customer",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        item.refresh_from_db()
        self.assertEqual(item.consent_status, "APPROVED")

        self.assertTrue(
            ConsentLog.objects.filter(
                part_item=item,
                decision="APPROVED",
            ).exists()
        )

    def test_advisor_can_decline_work_item(self):
        self.client.force_authenticate(user=self.advisor)
        item = self.create_work_item()

        response = self.client.post(
            self.get_consent_url("work", item.id),
            {
                "decision": "DECLINED",
                "consent_channel": "PHONE",
                "consenting_person": "Test Customer",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        item.refresh_from_db()
        self.assertEqual(item.consent_status, "DECLINED")

    def test_advisor_can_defer_part_item(self):
        self.client.force_authenticate(user=self.advisor)
        item = self.create_part_item()

        response = self.client.post(
            self.get_consent_url("part", item.id),
            {
                "decision": "DEFERRED",
                "notes": "Customer will decide later.",
                 "consent_channel": "PHONE",
                "consenting_person": "Test Customer",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        item.refresh_from_db()
        self.assertEqual(item.consent_status, "DEFERRED")

    def test_already_decided_item_cannot_be_decided_again(self):
        self.client.force_authenticate(user=self.advisor)
        item = self.create_work_item()

        url = self.get_consent_url("work", item.id)

        first_response = self.client.post(
            url,
            {
                "decision": "APPROVED",
                "consent_channel": "PHONE",
                "consenting_person": "Test Customer",
            },
            format="json",
        )

        self.assertEqual(
            first_response.status_code,
            status.HTTP_200_OK,
        )

        second_response = self.client.post(
            url,
            {
                "decision": "DECLINED",
                "consent_channel": "PHONE",
                "consenting_person": "Test Customer",
            },
            format="json",
        )

        self.assertEqual(
            second_response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertEqual(
            ConsentLog.objects.filter(work_item=item).count(),
            1,
        )

    def test_technician_cannot_make_consent_decision(self):
        # Create the work item as an advisor first.
        self.client.force_authenticate(user=self.advisor)
        item = self.create_work_item()

        # Now authenticate as technician.
        technician = User.objects.create_user(
            username="consenttechnician",
            password="AdminPassword123!",
            role="TECHNICIAN",
        )

        self.client.force_authenticate(user=technician)

        response = self.client.post(
            self.get_consent_url("work", item.id),
            {"decision": "APPROVED"},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

        item.refresh_from_db()
        self.assertEqual(item.consent_status, "PENDING")
        self.assertEqual(ConsentLog.objects.count(), 0)


    def test_invalid_consent_decision_is_rejected(self):
        self.client.force_authenticate(user=self.advisor)
        item = self.create_work_item()

        response = self.client.post(
            self.get_consent_url("work", item.id),
            {"decision": "INVALID"},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        item.refresh_from_db()
        self.assertEqual(item.consent_status, "PENDING")
        self.assertEqual(ConsentLog.objects.count(), 0)

    def test_cannot_decide_item_using_another_job_card_url(self):
        self.client.force_authenticate(user=self.advisor)
        item = self.create_work_item()

        another_job_card = JobCard.objects.create(
            customer=self.customer,
            vehicle=self.vehicle,
            odometer_reading=16000,
            created_by=self.admin,
        )

        url = (
            f"/api/workshop/job-cards/{another_job_card.id}/"
            f"work/{item.id}/consent/"
        )

        response = self.client.post(
            url,
            {
                "decision": "APPROVED",
                "consent_channel": "PHONE",
                "consenting_person": "Test Customer",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

        item.refresh_from_db()
        self.assertEqual(item.consent_status, "PENDING")

    def test_consent_log_cannot_be_modified_or_deleted(self):
        self.client.force_authenticate(user=self.advisor)
        item = self.create_work_item()

        response = self.client.post(
            self.get_consent_url("work", item.id),
            {
                "decision": "APPROVED",
                "consent_channel": "PHONE",
                "consenting_person": "Test Customer",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        log = ConsentLog.objects.get(work_item=item)

        # Instance update must fail.
        log.notes = "Modified consent"
        with self.assertRaises(ValueError):
            log.save()

        # QuerySet update must fail.
        with self.assertRaises(ValueError):
            ConsentLog.objects.filter(pk=log.pk).update(
                notes="Modified consent"
            )

        # Instance delete must fail.
        with self.assertRaises(ValueError):
            log.delete()

        # QuerySet delete must fail.
        with self.assertRaises(ValueError):
            ConsentLog.objects.filter(pk=log.pk).delete()

        self.assertTrue(
            ConsentLog.objects.filter(pk=log.pk).exists()
        )

    def test_database_prevents_consent_log_update(self):
        self.client.force_authenticate(user=self.advisor)
        item = self.create_work_item()

        response = self.client.post(
            self.get_consent_url("work", item.id),
            {
                "decision": "APPROVED",
                "consent_channel": "PHONE",
                "consenting_person": "Test Customer",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        log = ConsentLog.objects.get(work_item=item)

        with self.assertRaises(DatabaseError):
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        UPDATE workshop_consentlog
                        SET notes = %s
                        WHERE id = %s
                        """,
                        ["Modified directly in SQL", log.id],
                    )

        log.refresh_from_db()
        self.assertNotEqual(log.notes, "Modified directly in SQL")

    def test_database_prevents_consent_log_delete(self):
        self.client.force_authenticate(user=self.advisor)
        item = self.create_work_item()

        response = self.client.post(
            self.get_consent_url("work", item.id),
            {
                "decision": "APPROVED",
                "consent_channel": "PHONE",
                "consenting_person": "Test Customer",

            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        log = ConsentLog.objects.get(work_item=item)

        with self.assertRaises(DatabaseError):
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        DELETE FROM workshop_consentlog
                        WHERE id = %s
                        """,
                        [log.id],
                    )

        self.assertTrue(
            ConsentLog.objects.filter(pk=log.id).exists()
        )


    def test_generate_estimate_includes_pending_and_approved_items(self):
        self.client.force_authenticate(user=self.advisor)

        # Approved work item
        approved_work_item = JobWorkItem.objects.create(
            job_card=self.job_card,
            service_item=self.service_item,
            quantity="2.00",
            labour_rate="500.00",
            discount_amount="50.00",
            tax_percentage="18.00",
            consent_status=JobWorkItem.ConsentStatus.APPROVED,
        )

        # Pending work item - must also be included
        pending_work_item = JobWorkItem.objects.create(
            job_card=self.job_card,
            service_item=self.service_item,
            quantity="1.00",
            labour_rate="500.00",
            discount_amount="0.00",
            tax_percentage="18.00",
            consent_status=JobWorkItem.ConsentStatus.PENDING,
        )

        # Approved part item
        approved_part_item = JobPartItem.objects.create(
            job_card=self.job_card,
            part=self.part,
            quantity="2.00",
            unit_price="350.00",
            discount_amount="30.00",
            tax_percentage="18.00",
            consent_status=JobPartItem.ConsentStatus.APPROVED,
        )

        # Pending part item - must also be included
        pending_part_item = JobPartItem.objects.create(
            job_card=self.job_card,
            part=self.part,
            quantity="1.00",
            unit_price="350.00",
            discount_amount="0.00",
            tax_percentage="18.00",
            consent_status=JobPartItem.ConsentStatus.PENDING,
        )

        response = self.client.post(
            f"/api/workshop/job-cards/{self.job_card.id}/generate-estimate/"
        )

        self.assertEqual(response.status_code, 201)

        self.assertEqual(response.data["subtotal"], "2550.00")
        self.assertEqual(response.data["discount_total"], "80.00")
        self.assertEqual(response.data["tax_total"], "444.60")
        self.assertEqual(response.data["grand_total"], "2914.60")

        self.assertEqual(len(response.data["items"]), 4)

        self.assertEqual(
            Estimate.objects.filter(job_card=self.job_card).count(),
            1,
        )

        estimate_items = list(
            EstimateItem.objects.filter(
                estimate__job_card=self.job_card
            ).order_by("id")
        )

        self.assertEqual(len(estimate_items), 4)

        work_estimate_items = [
            item for item in estimate_items
            if item.item_type == "WORK"
        ]

        part_estimate_items = [
            item for item in estimate_items
            if item.item_type == "PART"
        ]

        self.assertEqual(
            {item.job_work_item_id for item in work_estimate_items},
            {approved_work_item.id, pending_work_item.id},
        )

        self.assertEqual(
            {item.job_part_item_id for item in part_estimate_items},
            {approved_part_item.id, pending_part_item.id},
        )

        self.assertTrue(
            all(item.job_part_item_id is None for item in work_estimate_items)
        )

        self.assertTrue(
            all(item.job_work_item_id is None for item in part_estimate_items)
        )

    def test_generate_estimate_saves_complaint_snapshots(self):
        self.client.force_authenticate(user=self.advisor)

        # Create a master complaint.
        complaint_category = ComplaintCategory.objects.create(
            name="Engine Problems",
        )

        complaint_item = ComplaintItem.objects.create(
            category=complaint_category,
            name="Abnormal Engine Noise",
            malayalam_name="എഞ്ചിൻ ശബ്ദം",
            created_by=self.admin,
        )

        # Save the selected master complaint on the job card.
        JobComplaint.objects.create(
            job_card=self.job_card,
            complaint_item=complaint_item,
            complaint_name=complaint_item.name,
            malayalam_name=complaint_item.malayalam_name,
            is_custom=False,
            created_by=self.advisor,
        )

        # Save a custom complaint.
        JobComplaint.objects.create(
            job_card=self.job_card,
            complaint_name="Steering vibration",
            malayalam_name="",
            is_custom=True,
            created_by=self.advisor,
        )

        # An approved item is required to generate an estimate.
        JobWorkItem.objects.create(
            job_card=self.job_card,
            service_item=self.service_item,
            quantity="1.00",
            labour_rate="500.00",
            discount_amount="0.00",
            tax_percentage="18.00",
            consent_status=JobWorkItem.ConsentStatus.APPROVED,
        )

        response = self.client.post(
            f"/api/workshop/job-cards/{self.job_card.id}/generate-estimate/"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        estimate = Estimate.objects.get(job_card=self.job_card)

        snapshots = EstimateComplaint.objects.filter(
            estimate=estimate
        ).order_by("id")

        self.assertEqual(snapshots.count(), 2)

        master_snapshot = snapshots.get(is_custom=False)
        self.assertEqual(
            master_snapshot.complaint_name,
            "Abnormal Engine Noise",
        )
        self.assertEqual(
            master_snapshot.malayalam_name,
            "എഞ്ചിൻ ശബ്ദം",
        )

        custom_snapshot = snapshots.get(is_custom=True)
        self.assertEqual(
            custom_snapshot.complaint_name,
            "Steering vibration",
        )

        self.assertEqual(len(response.data["complaints"]), 2)


    def test_estimate_complaint_snapshot_is_independent(self):
        self.client.force_authenticate(user=self.advisor)

        complaint = JobComplaint.objects.create(
            job_card=self.job_card,
            complaint_name="Abnormal Engine Noise",
            malayalam_name="എഞ്ചിൻ ശബ്ദം",
            is_custom=True,
            created_by=self.advisor,
        )

        JobWorkItem.objects.create(
            job_card=self.job_card,
            service_item=self.service_item,
            quantity="1.00",
            labour_rate="500.00",
            discount_amount="0.00",
            tax_percentage="18.00",
            consent_status=JobWorkItem.ConsentStatus.APPROVED,
        )

        response = self.client.post(
            f"/api/workshop/job-cards/{self.job_card.id}/generate-estimate/"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        estimate = Estimate.objects.get(job_card=self.job_card)

        snapshot = EstimateComplaint.objects.get(
            estimate=estimate
        )

        # Change the original job-card complaint.
        complaint.complaint_name = "Updated Engine Noise"
        complaint.malayalam_name = "പുതുക്കിയ എഞ്ചിൻ ശബ്ദം"
        complaint.save()

        # The estimate snapshot must remain unchanged.
        snapshot.refresh_from_db()

        self.assertEqual(
            snapshot.complaint_name,
            "Abnormal Engine Noise",
        )
        self.assertEqual(
            snapshot.malayalam_name,
            "എഞ്ചിൻ ശബ്ദം",
        )

    def test_generate_estimate_includes_pending_items_without_prior_approval(self):
        self.client.force_authenticate(user=self.advisor)

        work_item = JobWorkItem.objects.create(
            job_card=self.job_card,
            service_item=self.service_item,
            quantity="1.00",
            labour_rate="500.00",
            discount_amount="0.00",
            tax_percentage="18.00",
            consent_status=JobWorkItem.ConsentStatus.PENDING,
        )

        response = self.client.post(
            f"/api/workshop/job-cards/{self.job_card.id}/generate-estimate/"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        estimate = Estimate.objects.get(job_card=self.job_card)

        self.assertEqual(estimate.items.count(), 1)

        estimate_item = estimate.items.get()

        self.assertEqual(
            estimate_item.job_work_item,
            work_item,
        )
        self.assertEqual(
            estimate_item.item_type,
            "WORK",
        )
        self.assertEqual(
            work_item.consent_status,
            JobWorkItem.ConsentStatus.PENDING,
        )
        self.assertEqual(
            estimate_item.decision_logs.count(),
            0,
        )

    def test_generate_estimate_creates_next_version_and_supersedes_previous(self):
        self.client.force_authenticate(user=self.advisor)

        estimate_statuses = [
            Estimate.Status.DRAFT,
            Estimate.Status.SENT,
            Estimate.Status.APPROVED,
            Estimate.Status.DECLINED,
        ]

        for index, estimate_status in enumerate(estimate_statuses, start=1):
            with self.subTest(estimate_status=estimate_status):

                job_card = JobCard.objects.create(
                    customer=self.customer,
                    vehicle=self.vehicle,
                    odometer_reading=15000 + index,
                    created_by=self.admin,
                )

                previous_estimate = Estimate.objects.create(
                    estimate_number=f"EST-DUP-{index:03d}",
                    version=1,
                    job_card=job_card,
                    created_by=self.advisor,
                    status=estimate_status,
                )

                JobWorkItem.objects.create(
                    job_card=job_card,
                    service_item=self.service_item,
                    quantity="1.00",
                    labour_rate="500.00",
                    discount_amount="0.00",
                    tax_percentage="18.00",
                    consent_status=JobWorkItem.ConsentStatus.APPROVED,
                )

                response = self.client.post(
                    reverse(
                        "generate-estimate",
                        kwargs={"job_card_id": job_card.id},
                    )
                )

                self.assertEqual(
                    response.status_code,
                    status.HTTP_201_CREATED,
                    response.data,
                )

                previous_estimate.refresh_from_db()

                self.assertEqual(
                    previous_estimate.status,
                    Estimate.Status.SUPERSEDED,
                )

                self.assertEqual(response.data["version"], 2)

                self.assertEqual(
                    response.data["status"],
                    Estimate.Status.DRAFT,
                )

                self.assertEqual(
                    Estimate.objects.filter(job_card=job_card).count(),
                    2,
                )

                self.assertTrue(
                    Estimate.objects.filter(
                        job_card=job_card,
                        version=1,
                    ).exists()
                )

                self.assertTrue(
                    Estimate.objects.filter(
                        job_card=job_card,
                        version=2,
                    ).exists()
                )

    def test_estimate_item_cannot_be_modified(self):
        estimate = Estimate.objects.create(
            estimate_number="EST-IMM-001",
            job_card=self.job_card,
            created_by=self.advisor,
        )

        item = EstimateItem.objects.create(
            estimate=estimate,
            item_type=EstimateItem.ItemType.WORK,
            description="General Service",
            quantity="1.00",
            unit_price="500.00",
            discount_amount="0.00",
            tax_percentage="18.00",
            tax_amount="90.00",
            line_total="590.00",
        )

        item.description = "Modified Service"

        with self.assertRaises(ValidationError):
            item.save()


    def test_estimate_item_cannot_be_deleted(self):
        estimate = Estimate.objects.create(
            estimate_number="EST-IMM-002",
            job_card=self.job_card,
            created_by=self.advisor,
        )

        item = EstimateItem.objects.create(
            estimate=estimate,
            item_type=EstimateItem.ItemType.WORK,
            description="General Service",
            quantity="1.00",
            unit_price="500.00",
            discount_amount="0.00",
            tax_percentage="18.00",
            tax_amount="90.00",
            line_total="590.00",
        )

        with self.assertRaises(ValidationError):
            item.delete()



    def test_estimate_item_database_trigger_blocks_update(self):
        estimate = Estimate.objects.create(
            estimate_number="EST-DB-001",
            job_card=self.job_card,
            created_by=self.advisor,
        )

        item = EstimateItem.objects.create(
            estimate=estimate,
            item_type=EstimateItem.ItemType.WORK,
            description="General Service",
            quantity="1.00",
            unit_price="500.00",
            discount_amount="0.00",
            tax_percentage="18.00",
            tax_amount="90.00",
            line_total="590.00",
        )

        with self.assertRaises(Exception):
            with transaction.atomic():
                EstimateItem.objects.filter(pk=item.pk).update(
                    description="Modified Service"
                )

        item.refresh_from_db()
        self.assertEqual(item.description, "General Service")



    def test_estimate_item_database_trigger_blocks_delete(self):
        estimate = Estimate.objects.create(
            estimate_number="EST-DB-002",
            job_card=self.job_card,
            created_by=self.advisor,
        )

        item = EstimateItem.objects.create(
            estimate=estimate,
            item_type=EstimateItem.ItemType.WORK,
            description="General Service",
            quantity="1.00",
            unit_price="500.00",
            discount_amount="0.00",
            tax_percentage="18.00",
            tax_amount="90.00",
            line_total="590.00",
        )

        with self.assertRaises(Exception):
            with transaction.atomic():
                EstimateItem.objects.filter(pk=item.pk).delete()

        self.assertTrue(
            EstimateItem.objects.filter(pk=item.pk).exists()
        )


    def test_estimate_can_transition_from_draft_to_sent(self):
        estimate = Estimate.objects.create(
            estimate_number="EST-STATUS-001",
            job_card=self.job_card,
            created_by=self.advisor,
        )

        estimate.status = Estimate.Status.SENT
        estimate.save()

        estimate.refresh_from_db()

        self.assertEqual(
            estimate.status,
            Estimate.Status.SENT,
        )


    def test_estimate_can_transition_from_sent_to_approved(self):
        estimate = Estimate.objects.create(
            estimate_number="EST-STATUS-002",
            job_card=self.job_card,
            created_by=self.advisor,
            status=Estimate.Status.SENT,
        )

        estimate.status = Estimate.Status.APPROVED
        estimate.save()

        estimate.refresh_from_db()

        self.assertEqual(
            estimate.status,
            Estimate.Status.APPROVED,
        )


    def test_estimate_cannot_transition_from_approved_to_declined(self):
        estimate = Estimate.objects.create(
            estimate_number="EST-STATUS-003",
            job_card=self.job_card,
            created_by=self.advisor,
            status=Estimate.Status.APPROVED,
        )

        estimate.status = Estimate.Status.DECLINED

        with self.assertRaises(ValidationError):
            estimate.save()

        estimate.refresh_from_db()

        self.assertEqual(
            estimate.status,
            Estimate.Status.APPROVED,
        )


    def test_estimate_database_trigger_blocks_total_update(self):
        estimate = Estimate.objects.create(
            estimate_number="EST-DB-001",
            job_card=self.job_card,
            created_by=self.advisor,
        )

        with self.assertRaises(Exception):
            with transaction.atomic():
                Estimate.objects.filter(pk=estimate.pk).update(
                    grand_total=9999
                )

        estimate.refresh_from_db()
        self.assertEqual(estimate.grand_total, Decimal("0.00"))


    def test_estimate_database_trigger_blocks_invalid_status_transition(self):
        estimate = Estimate.objects.create(
            estimate_number="EST-DB-002",
            job_card=self.job_card,
            created_by=self.advisor,
            status=Estimate.Status.APPROVED,
        )

        with self.assertRaises(Exception):
            with transaction.atomic():
                Estimate.objects.filter(pk=estimate.pk).update(
                    status=Estimate.Status.DECLINED
                )

        estimate.refresh_from_db()
        self.assertEqual(estimate.status, Estimate.Status.APPROVED)


    def test_estimate_generation_rejected_for_completed_job_card(self):
        self.client.force_authenticate(user=self.advisor)

        self.job_card.status = JobCard.Status.COMPLETED
        self.job_card.save(update_fields=["status"])

        response = self.client.post(
            reverse(
                "generate-estimate",
                kwargs={"job_card_id": self.job_card.id},
            )
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn(
            "An estimate can only be generated",
            str(response.data),
        )
        self.assertFalse(
            Estimate.objects.filter(job_card=self.job_card).exists()
        )

    def test_estimate_generation_rejected_for_cancelled_job_card(self):
        self.client.force_authenticate(user=self.advisor)

        self.job_card.status = JobCard.Status.CANCELLED
        self.job_card.save(update_fields=["status"])

        response = self.client.post(
            reverse(
                "generate-estimate",
                kwargs={"job_card_id": self.job_card.id},
            )
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn(
            "An estimate can only be generated",
            str(response.data),
        )
        self.assertFalse(
            Estimate.objects.filter(job_card=self.job_card).exists()
        )

    def test_customer_can_view_sent_estimate_using_public_token(self):
        estimate = Estimate.objects.create(
            estimate_number="EST-PUBLIC-001",
            job_card=self.job_card,
            created_by=self.advisor,
            status=Estimate.Status.SENT,
            subtotal="500.00",
            tax_total="90.00",
            grand_total="590.00",
        )

        response = self.client.get(
            reverse(
                "public-estimate-detail",
                kwargs={"public_token": estimate.public_token},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["estimate_number"], "EST-PUBLIC-001")
        self.assertNotIn("created_by", response.data)


    def test_customer_cannot_view_draft_estimate(self):
        estimate = Estimate.objects.create(
            estimate_number="EST-PUBLIC-002",
            job_card=self.job_card,
            created_by=self.advisor,
            status=Estimate.Status.DRAFT,
        )

        response = self.client.get(
            reverse(
                "public-estimate-detail",
                kwargs={"public_token": estimate.public_token},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


    def test_customer_cannot_view_superseded_estimate(self):
        estimate = Estimate.objects.create(
            estimate_number="EST-PUBLIC-SUPERSEDED",
            version=1,
            job_card=self.job_card,
            created_by=self.advisor,
            status=Estimate.Status.SUPERSEDED,
        )

        response = self.client.get(
            reverse(
                "public-estimate-detail",
                kwargs={"public_token": estimate.public_token},
            )
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )



    def test_customer_cannot_approve_superseded_estimate(self):
        estimate = Estimate.objects.create(
            estimate_number="EST-PUBLIC-SUPERSEDED-APPROVE",
            version=1,
            job_card=self.job_card,
            created_by=self.advisor,
            status=Estimate.Status.SUPERSEDED,
        )

        response = self.client.post(
            reverse(
                "public-estimate-detail",
                kwargs={"public_token": estimate.public_token},
            ),
            {"decision": "APPROVED"},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        estimate.refresh_from_db()

        self.assertEqual(
            estimate.status,
            Estimate.Status.SUPERSEDED,
        )

        self.assertFalse(
            EstimateDecisionLog.objects.filter(estimate=estimate).exists()
        )

    def test_public_estimate_rejects_invalid_token(self):
        import uuid

        response = self.client.get(
            reverse(
                "public-estimate-detail",
                kwargs={"public_token": uuid.uuid4()},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    
    def create_public_estimate_with_work_item(self, estimate_number):
        estimate = Estimate.objects.create(
            estimate_number=estimate_number,
            job_card=self.job_card,
            created_by=self.advisor,
            status=Estimate.Status.SENT,
            subtotal=Decimal("500.00"),
            discount_total=Decimal("0.00"),
            tax_total=Decimal("90.00"),
            grand_total=Decimal("590.00"),
        )

        work_item = JobWorkItem.objects.create(
            job_card=self.job_card,
            service_item=self.service_item,
            quantity="1.00",
            labour_rate="500.00",
            discount_amount="0.00",
            tax_percentage="18.00",
            consent_status=JobWorkItem.ConsentStatus.PENDING,
        )

        estimate_item = EstimateItem.objects.create(
            estimate=estimate,
            job_work_item=work_item,
            item_type=EstimateItem.ItemType.WORK,
            description="Engine Oil Change",
            quantity="1.00",
            unit_price="500.00",
            discount_amount="0.00",
            tax_percentage="18.00",
            tax_amount="90.00",
            line_total="590.00",
        )

        return estimate, work_item, estimate_item

    def test_customer_can_approve_sent_estimate_item(self):
        estimate, work_item, estimate_item = (
            self.create_public_estimate_with_work_item(
                "EST-PUBLIC-APPROVE"
            )
        )

        response = self.client.post(
            reverse(
                "public-estimate-detail",
                kwargs={"public_token": estimate.public_token},
            ),
            {
                "item_id": estimate_item.id,
                "decision": "APPROVED",
                "customer_name": "Worksheet Customer",
                "notes": "Please proceed.",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        estimate.refresh_from_db()
        work_item.refresh_from_db()

        self.assertEqual(estimate.status, Estimate.Status.APPROVED)
        self.assertEqual(
            work_item.consent_status,
            JobWorkItem.ConsentStatus.APPROVED,
        )

        self.assertTrue(
            EstimateItemDecisionLog.objects.filter(
                estimate_item=estimate_item,
                decision="APPROVED",
                customer_name="Worksheet Customer",
            ).exists()
        )

        self.assertTrue(
            ConsentLog.objects.filter(
                job_card=self.job_card,
                work_item=work_item,
                decision="APPROVED",
                consent_channel=ConsentLog.ConsentChannel.ONLINE,
                consenting_person="Worksheet Customer",
            ).exists()
        )

    def test_customer_can_decline_sent_estimate_item(self):
        estimate, work_item, estimate_item = (
            self.create_public_estimate_with_work_item(
                "EST-PUBLIC-DECLINE"
            )
        )

        # Set the original estimate snapshot amounts.
        estimate.subtotal = Decimal("500.00")
        estimate.discount_total = Decimal("0.00")
        estimate.tax_total = Decimal("90.00")
        estimate.grand_total = Decimal("590.00")
        # Preserve the original estimate values.
        original_grand_total = estimate.grand_total
        response = self.client.post(
            reverse(
                "public-estimate-detail",
                kwargs={"public_token": estimate.public_token},
            ),
            {
                "item_id": estimate_item.id,
                "decision": "DECLINED",
                "customer_name": "Worksheet Customer",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        estimate.refresh_from_db()
        work_item.refresh_from_db()

        self.assertEqual(estimate.status, Estimate.Status.DECLINED)
        self.assertEqual(
            work_item.consent_status,
            JobWorkItem.ConsentStatus.DECLINED,
        )

        # Original estimate amounts must remain unchanged.
        self.assertEqual(estimate.grand_total, original_grand_total)

        # Declined item must be excluded from revised totals.
        revised_totals = estimate.get_revised_totals()

        self.assertEqual(revised_totals["subtotal"], Decimal("0.00"))
        self.assertEqual(
            revised_totals["discount_total"],
            Decimal("0.00"),
        )
        self.assertEqual(revised_totals["tax_total"], Decimal("0.00"))
        self.assertEqual(revised_totals["grand_total"], Decimal("0.00"))

        # Public estimate GET must return revised totals.
        public_response = self.client.get(
            reverse(
                "public-estimate-detail",
                kwargs={"public_token": estimate.public_token},
            )
        )

        self.assertEqual(
            public_response.status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            public_response.data["grand_total"],
            Decimal("0.00"),
        )
        self.assertEqual(
            public_response.data["original_grand_total"],
            "590.00",
        )

        # Verify the decision was recorded.
        self.assertTrue(
            EstimateItemDecisionLog.objects.filter(
                estimate_item=estimate_item,
                decision="DECLINED",
                customer_name="Worksheet Customer",
            ).exists()
        )

    def test_customer_cannot_decide_estimate_item_twice(self):
        estimate, work_item, estimate_item = (
            self.create_public_estimate_with_work_item(
                "EST-PUBLIC-REPEAT"
            )
        )

        url = reverse(
            "public-estimate-detail",
            kwargs={"public_token": estimate.public_token},
        )

        payload = {
            "item_id": estimate_item.id,
            "decision": "APPROVED",
            "customer_name": "Worksheet Customer",
        }

        first_response = self.client.post(
            url,
            payload,
            format="json",
        )

        payload["decision"] = "DECLINED"

        second_response = self.client.post(
            url,
            payload,
            format="json",
        )

        self.assertEqual(
            first_response.status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            second_response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertEqual(
            EstimateItemDecisionLog.objects.filter(
                estimate_item=estimate_item
            ).count(),
            1,
        )

    def test_customer_cannot_approve_draft_estimate(self):
        estimate = Estimate.objects.create(
            estimate_number="EST-PUBLIC-DRAFT",
            job_card=self.job_card,
            created_by=self.advisor,
            status=Estimate.Status.DRAFT,
        )

        work_item = JobWorkItem.objects.create(
            job_card=self.job_card,
            service_item=self.service_item,
            quantity="1.00",
            labour_rate="500.00",
            consent_status=JobWorkItem.ConsentStatus.PENDING,
        )

        estimate_item = EstimateItem.objects.create(
            estimate=estimate,
            job_work_item=work_item,
            item_type=EstimateItem.ItemType.WORK,
            description="Engine Oil Change",
            quantity="1.00",
            unit_price="500.00",
            discount_amount="0.00",
            tax_percentage="18.00",
            tax_amount="90.00",
            line_total="590.00",
        )

        response = self.client.post(
            reverse(
                "public-estimate-detail",
                kwargs={"public_token": estimate.public_token},
            ),
            {
                "item_id": estimate_item.id,
                "decision": "APPROVED",
                "customer_name": "Worksheet Customer",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        estimate.refresh_from_db()

        self.assertEqual(estimate.status, Estimate.Status.DRAFT)

    def test_customer_cannot_submit_invalid_estimate_item_decision(self):
        estimate, work_item, estimate_item = (
            self.create_public_estimate_with_work_item(
                "EST-PUBLIC-INVALID"
            )
        )

        response = self.client.post(
            reverse(
                "public-estimate-detail",
                kwargs={"public_token": estimate.public_token},
            ),
            {
                "item_id": estimate_item.id,
                "decision": "PENDING",
                "customer_name": "Worksheet Customer",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        estimate.refresh_from_db()

        self.assertEqual(estimate.status, Estimate.Status.SENT)
        self.assertFalse(
            EstimateItemDecisionLog.objects.filter(
                estimate_item=estimate_item
            ).exists()
        )


    def test_staff_can_send_draft_estimate(self):
        estimate = Estimate.objects.create(
            estimate_number="EST-SEND-001",
            job_card=self.job_card,
            created_by=self.advisor,
            status=Estimate.Status.DRAFT,
        )

        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            reverse(
                "estimate-send",
                kwargs={"estimate_id": estimate.id},
            ),
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        estimate.refresh_from_db()
        self.assertEqual(estimate.status, Estimate.Status.SENT)


    def test_staff_cannot_send_estimate_twice(self):
        estimate = Estimate.objects.create(
            estimate_number="EST-SEND-002",
            job_card=self.job_card,
            created_by=self.advisor,
            status=Estimate.Status.SENT,
        )

        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            reverse(
                "estimate-send",
                kwargs={"estimate_id": estimate.id},
            ),
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        estimate.refresh_from_db()
        self.assertEqual(estimate.status, Estimate.Status.SENT)

    def test_customer_can_view_estimate_after_staff_sends_it(self):
        estimate = Estimate.objects.create(
            estimate_number="EST-SEND-PUBLIC-001",
            job_card=self.job_card,
            created_by=self.advisor,
            status=Estimate.Status.DRAFT,
        )

        self.client.force_authenticate(user=self.advisor)

        send_response = self.client.post(
            reverse(
                "estimate-send",
                kwargs={"estimate_id": estimate.id},
            ),
            format="json",
        )

        self.assertEqual(send_response.status_code, status.HTTP_200_OK)

        self.client.force_authenticate(user=None)

        public_response = self.client.get(
            reverse(
                "public-estimate-detail",
                kwargs={"public_token": estimate.public_token},
            )
        )

        self.assertEqual(
            public_response.status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            public_response.data["status"],
            Estimate.Status.SENT,
        )

    def test_estimate_management_shows_revised_total_after_decline(self):
        estimate, work_item, estimate_item = (
            self.create_public_estimate_with_work_item(
                "EST-REVISED-LIST-001"
            )
        )

        decline_response = self.client.post(
            reverse(
                "public-estimate-detail",
                kwargs={"public_token": estimate.public_token},
            ),
            {
                "item_id": estimate_item.id,
                "decision": "DECLINED",
                "customer_name": "Worksheet Customer",
            },
            format="json",
        )

        self.assertEqual(
            decline_response.status_code,
            status.HTTP_200_OK,
        )

        self.client.force_authenticate(user=self.advisor)

        response = self.client.get(reverse("estimate-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

        estimate_data = response.data[0]

        self.assertEqual(
            estimate_data["estimate_number"],
            "EST-REVISED-LIST-001",
        )
        self.assertEqual(estimate_data["original_grand_total"], "590.00")
        self.assertEqual(estimate_data["grand_total"], "0.00")

    def test_staff_can_list_estimates(self):
        Estimate.objects.create(
            estimate_number="EST-LIST-001",
            job_card=self.job_card,
            created_by=self.advisor,
            status=Estimate.Status.DRAFT,
        )

        self.client.force_authenticate(user=self.advisor)

        response = self.client.get(
            reverse("estimate-list")
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]["estimate_number"],
            "EST-LIST-001",
        )

    def test_staff_can_list_all_estimate_versions_including_superseded(self):
        first_estimate = Estimate.objects.create(
            estimate_number="EST-HISTORY-001",
            version=1,
            job_card=self.job_card,
            created_by=self.advisor,
            status=Estimate.Status.SUPERSEDED,
        )

        second_estimate = Estimate.objects.create(
            estimate_number="EST-HISTORY-002",
            version=2,
            job_card=self.job_card,
            created_by=self.advisor,
            status=Estimate.Status.DRAFT,
        )

        self.client.force_authenticate(user=self.advisor)

        response = self.client.get(reverse("estimate-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

        estimates_by_version = {
            item["version"]: item for item in response.data
        }

        self.assertIn(1, estimates_by_version)
        self.assertIn(2, estimates_by_version)

        self.assertEqual(
            estimates_by_version[1]["status"],
            Estimate.Status.SUPERSEDED,
        )

        self.assertEqual(
            estimates_by_version[2]["status"],
            Estimate.Status.DRAFT,
        )

    def test_estimate_pdf_uses_revised_total_for_mixed_decisions(self):
        estimate = Estimate.objects.create(
            estimate_number="EST-PDF-REVISED-001",
            version=1,
            job_card=self.job_card,
            subtotal=Decimal("1000.00"),
            discount_total=Decimal("0.00"),
            tax_total=Decimal("180.00"),
            grand_total=Decimal("1180.00"),
            created_by=self.advisor,
            status=Estimate.Status.SENT,
        )

        approved_item = EstimateItem.objects.create(
            estimate=estimate,
            item_type=EstimateItem.ItemType.WORK,
            description="Approved Service",
            quantity=Decimal("1.00"),
            unit_price=Decimal("500.00"),
            discount_amount=Decimal("0.00"),
            tax_percentage=Decimal("18.00"),
            tax_amount=Decimal("90.00"),
            line_total=Decimal("590.00"),
        )

        declined_item = EstimateItem.objects.create(
            estimate=estimate,
            item_type=EstimateItem.ItemType.WORK,
            description="Declined Service",
            quantity=Decimal("1.00"),
            unit_price=Decimal("500.00"),
            discount_amount=Decimal("0.00"),
            tax_percentage=Decimal("18.00"),
            tax_amount=Decimal("90.00"),
            line_total=Decimal("590.00"),
        )

        EstimateItemDecisionLog.objects.create(
            estimate_item=approved_item,
            decision=EstimateItemDecisionLog.Decision.APPROVED,
            customer_name="Worksheet Customer",
        )

        EstimateItemDecisionLog.objects.create(
            estimate_item=declined_item,
            decision=EstimateItemDecisionLog.Decision.DECLINED,
            customer_name="Worksheet Customer",
        )

        self.client.force_authenticate(user=self.advisor)

        response = self.client.get(
            reverse("estimate-pdf", kwargs={"estimate_id": estimate.id})
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response["Content-Type"], "application/pdf")

        pdf_content = b"".join(response.streaming_content)

        self.assertTrue(pdf_content.startswith(b"%PDF"))
        self.assertIn(b"EST-PDF-REVISED-001", pdf_content)

        revised_totals = estimate.get_revised_totals()

        self.assertEqual(
            revised_totals["grand_total"],
            Decimal("590.00"),
        )
        self.assertEqual(
            estimate.grand_total,
            Decimal("1180.00"),
        )

    def test_advisor_can_download_estimate_pdf(self):
        estimate = Estimate.objects.create(
            estimate_number="EST-PDF-001",
            version=1,
            job_card=self.job_card,
            subtotal="500.00",
            discount_total="0.00",
            tax_total="90.00",
            grand_total="590.00",
            created_by=self.advisor,
        )

        EstimateItem.objects.create(
            estimate=estimate,
            item_type=EstimateItem.ItemType.WORK,
            description="Engine Oil Change",
            quantity="1.00",
            unit_price="500.00",
            discount_amount="0.00",
            tax_percentage="18.00",
            tax_amount="90.00",
            line_total="590.00",
        )

        self.client.force_authenticate(user=self.advisor)

        response = self.client.get(
            reverse("estimate-pdf", kwargs={"estimate_id": estimate.id})
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response["Content-Type"], "application/pdf")

        pdf_content = b"".join(response.streaming_content)

        self.assertTrue(pdf_content.startswith(b"%PDF"))
        self.assertIn(b"EST-PDF-001", pdf_content)

    def test_admin_can_download_estimate_pdf(self):
        estimate = Estimate.objects.create(
            estimate_number="EST-PDF-ADMIN-001",
            job_card=self.job_card,
        )

        self.client.force_authenticate(user=self.admin)

        response = self.client.get(
            reverse("estimate-pdf", kwargs={"estimate_id": estimate.id})
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response["Content-Type"], "application/pdf")

    def test_technician_cannot_download_estimate_pdf(self):
        technician = User.objects.create_user(
            username="pdftechnician",
            password="TechnicianPassword123!",
            role="TECHNICIAN",
        )

        estimate = Estimate.objects.create(
            estimate_number="EST-PDF-TECH-001",
            job_card=self.job_card,
        )

        self.client.force_authenticate(user=technician)

        response = self.client.get(
            reverse("estimate-pdf", kwargs={"estimate_id": estimate.id})
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_superseded_estimate_pdf_remains_downloadable(self):
        estimate = Estimate.objects.create(
            estimate_number="EST-PDF-OLD-001",
            version=1,
            job_card=self.job_card,
            status=Estimate.Status.SUPERSEDED,
        )

        self.client.force_authenticate(user=self.advisor)

        response = self.client.get(
            reverse("estimate-pdf", kwargs={"estimate_id": estimate.id})
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response["Content-Type"], "application/pdf")

        pdf_content = b"".join(response.streaming_content)
        self.assertTrue(pdf_content.startswith(b"%PDF"))

    def test_estimate_pdf_returns_404_for_missing_estimate(self):
        self.client.force_authenticate(user=self.advisor)

        response = self.client.get(
            reverse("estimate-pdf", kwargs={"estimate_id": 999999})
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_unauthenticated_user_cannot_list_estimates(self):
        response = self.client.get(
            reverse("estimate-list")
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def create_optional_kit_part(self, is_optional=True):
        work_item = JobWorkItem.objects.create(
            job_card=self.job_card,
            service_item=self.service_item,
            quantity="1.00",
            labour_rate="500.00",
            tax_percentage="18.00",
            consent_status=JobWorkItem.ConsentStatus.PENDING,
            added_by=self.advisor,
        )

        kit = ServicePartKit.objects.create(
            service_item=self.service_item,
            part=self.part,
            quantity="1.00",
            is_optional=is_optional,
        )

        part_item = JobPartItem.objects.create(
            job_card=self.job_card,
            part=self.part,
            work_item=work_item,
            service_part_kit=kit,
            quantity="1.00",
            unit_price=self.part.selling_price,
            tax_percentage=self.part.tax_rate,
            is_selected=not is_optional,
            consent_status=JobPartItem.ConsentStatus.PENDING,
        )

        return work_item, kit, part_item

    def test_advisor_can_select_optional_kit_part(self):
        self.client.force_authenticate(user=self.advisor)

        _, _, part_item = self.create_optional_kit_part()

        response = self.client.patch(
            reverse(
                "optional-kit-part-selection",
                kwargs={
                    "job_card_id": self.job_card.id,
                    "item_id": part_item.id,
                },
            ),
            {"is_selected": True},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        part_item.refresh_from_db()
        self.assertTrue(part_item.is_selected)

    def test_optional_kit_part_selection_creates_audit_log(self):
        self.client.force_authenticate(user=self.advisor)

        _, _, part_item = self.create_optional_kit_part()

        response = self.client.patch(
            reverse(
                "optional-kit-part-selection",
                kwargs={
                    "job_card_id": self.job_card.id,
                    "item_id": part_item.id,
                },
            ),
            {"is_selected": True},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        audit_log = AuditLog.objects.get(
            action="OPTIONAL_KIT_PART_SELECTION_CHANGED",
            target_type="JobPartItem",
            target_id=str(part_item.id),
        )

        self.assertEqual(audit_log.actor, self.advisor)
        self.assertEqual(
            audit_log.metadata["previous_is_selected"],
            False,
        )
        self.assertEqual(
            audit_log.metadata["is_selected"],
            True,
        )

    def test_advisor_can_deselect_optional_kit_part(self):
        self.client.force_authenticate(user=self.advisor)

        _, _, part_item = self.create_optional_kit_part()
        part_item.is_selected = True
        part_item.save(update_fields=["is_selected"])

        response = self.client.patch(
            reverse(
                "optional-kit-part-selection",
                kwargs={
                    "job_card_id": self.job_card.id,
                    "item_id": part_item.id,
                },
            ),
            {"is_selected": False},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        part_item.refresh_from_db()
        self.assertFalse(part_item.is_selected)

    def test_required_kit_part_selection_cannot_be_changed(self):
        self.client.force_authenticate(user=self.advisor)

        _, _, part_item = self.create_optional_kit_part(
            is_optional=False,
        )

        response = self.client.patch(
            reverse(
                "optional-kit-part-selection",
                kwargs={
                    "job_card_id": self.job_card.id,
                    "item_id": part_item.id,
                },
            ),
            {"is_selected": False},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        part_item.refresh_from_db()
        self.assertTrue(part_item.is_selected)

    def test_optional_part_selection_blocked_after_parent_consent(self):
        self.client.force_authenticate(user=self.advisor)

        work_item, _, part_item = self.create_optional_kit_part()

        work_item.consent_status = JobWorkItem.ConsentStatus.APPROVED
        work_item.save(update_fields=["consent_status"])

        response = self.client.patch(
            reverse(
                "optional-kit-part-selection",
                kwargs={
                    "job_card_id": self.job_card.id,
                    "item_id": part_item.id,
                },
            ),
            {"is_selected": True},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        part_item.refresh_from_db()
        self.assertFalse(part_item.is_selected)

    def test_optional_part_selection_blocked_during_pending_consent_request(self):
        self.client.force_authenticate(user=self.advisor)

        _, _, part_item = self.create_optional_kit_part()

        ConsentRequest.objects.create(
            job_card=self.job_card,
            consent_round=1,
            expires_at=timezone.now() + timedelta(days=7),
            status=ConsentRequest.Status.PENDING,
        )

        response = self.client.patch(
            reverse(
                "optional-kit-part-selection",
                kwargs={
                    "job_card_id": self.job_card.id,
                    "item_id": part_item.id,
                },
            ),
            {"is_selected": True},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        part_item.refresh_from_db()
        self.assertFalse(part_item.is_selected)

    def test_optional_part_selection_rejects_non_boolean_value(self):
        self.client.force_authenticate(user=self.advisor)

        _, _, part_item = self.create_optional_kit_part()

        response = self.client.patch(
            reverse(
                "optional-kit-part-selection",
                kwargs={
                    "job_card_id": self.job_card.id,
                    "item_id": part_item.id,
                },
            ),
            {"is_selected": "true"},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        part_item.refresh_from_db()
        self.assertFalse(part_item.is_selected)

    def test_technician_cannot_change_optional_part_selection(self):
        technician = User.objects.create_user(
            username="kitselectiontechnician",
            password="TechnicianPassword123!",
            role="TECHNICIAN",
        )

        _, _, part_item = self.create_optional_kit_part()

        self.client.force_authenticate(user=technician)

        response = self.client.patch(
            reverse(
                "optional-kit-part-selection",
                kwargs={
                    "job_card_id": self.job_card.id,
                    "item_id": part_item.id,
                },
            ),
            {"is_selected": True},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

        part_item.refresh_from_db()
        self.assertFalse(part_item.is_selected)

    def test_unauthenticated_user_cannot_change_optional_part_selection(self):
        _, _, part_item = self.create_optional_kit_part()

        response = self.client.patch(
            reverse(
                "optional-kit-part-selection",
                kwargs={
                    "job_card_id": self.job_card.id,
                    "item_id": part_item.id,
                },
            ),
            {"is_selected": True},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

        part_item.refresh_from_db()
        self.assertFalse(part_item.is_selected)

    def test_unselected_optional_kit_part_is_excluded_from_consent_request(self):
        self.client.force_authenticate(user=self.advisor)

        _, _, part_item = self.create_optional_kit_part()

        response = self.client.post(
            f"/api/workshop/job-cards/{self.job_card.id}/consent-requests/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        consent_request = ConsentRequest.objects.get(
            id=response.data["consent_request_id"]
        )

        snapshots = ConsentRequestItem.objects.filter(
            consent_request=consent_request
        )

        self.assertEqual(snapshots.count(), 1)
        self.assertTrue(
            snapshots.filter(
                item_type=ConsentRequestItem.ItemType.WORK,
            ).exists()
        )
        self.assertFalse(
            snapshots.filter(part_item=part_item).exists()
        )

    def test_selected_optional_kit_part_inherits_parent_public_consent(self):
        self.client.force_authenticate(user=self.advisor)

        work_item, _, part_item = self.create_optional_kit_part()

        # Select the optional part before requesting consent.
        part_item.is_selected = True
        part_item.save(update_fields=["is_selected"])

        request_response = self.client.post(
            f"/api/workshop/job-cards/{self.job_card.id}/consent-requests/"
        )

        self.assertEqual(
            request_response.status_code,
            status.HTTP_201_CREATED,
        )

        consent_request = ConsentRequest.objects.get(
            id=request_response.data["consent_request_id"]
        )

        # Linked parts inherit the parent's decision, so only
        # the work item should have a separate snapshot.
        snapshots = ConsentRequestItem.objects.filter(
            consent_request=consent_request
        )

        self.assertEqual(snapshots.count(), 1)

        work_snapshot = snapshots.get(
            item_type=ConsentRequestItem.ItemType.WORK
        )

        self.client.force_authenticate(user=None)

        public_url = reverse(
            "public-consent-detail",
            kwargs={"token": consent_request.token},
        )

        public_response = self.client.post(
            public_url,
            {
                "customer_name": "Test Customer",
                "approved_item_ids": [work_snapshot.id],
            },
            format="json",
        )

        self.assertEqual(
            public_response.status_code,
            status.HTTP_200_OK,
        )

        work_item.refresh_from_db()
        part_item.refresh_from_db()

        self.assertEqual(work_item.consent_status, "APPROVED")
        self.assertEqual(part_item.consent_status, "APPROVED")

        self.assertTrue(
            ConsentLog.objects.filter(
                part_item=part_item,
                decision="APPROVED",
            ).exists()
        )

    def test_advisor_declining_work_declines_selected_optional_kit_part(self):
        self.client.force_authenticate(user=self.advisor)

        work_item, _, part_item = self.create_optional_kit_part()

        part_item.is_selected = True
        part_item.save(update_fields=["is_selected"])

        response = self.client.post(
            self.get_consent_url("work", work_item.id),
            {
                "decision": "DECLINED",
                "notes": "Customer declined the service.",
                "consent_channel": "PHONE",
                "consenting_person": "Test Customer",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        work_item.refresh_from_db()
        part_item.refresh_from_db()

        self.assertEqual(work_item.consent_status, "DECLINED")
        self.assertEqual(part_item.consent_status, "DECLINED")

        self.assertTrue(
            ConsentLog.objects.filter(
                part_item=part_item,
                decision="DECLINED",
                consent_channel=ConsentLog.ConsentChannel.PHONE,
            ).exists()
        )

    def test_declined_parent_public_consent_declines_selected_kit_part(self):
        self.client.force_authenticate(user=self.advisor)

        work_item, _, part_item = self.create_optional_kit_part()

        part_item.is_selected = True
        part_item.save(update_fields=["is_selected"])

        request_response = self.client.post(
            f"/api/workshop/job-cards/{self.job_card.id}/consent-requests/"
        )

        self.assertEqual(
            request_response.status_code,
            status.HTTP_201_CREATED,
        )

        consent_request = ConsentRequest.objects.get(
            id=request_response.data["consent_request_id"]
        )

        work_snapshot = ConsentRequestItem.objects.get(
            consent_request=consent_request,
            item_type=ConsentRequestItem.ItemType.WORK,
        )

        self.client.force_authenticate(user=None)

        public_url = reverse(
            "public-consent-detail",
            kwargs={"token": consent_request.token},
        )

        public_response = self.client.post(
            public_url,
            {
                "customer_name": "Test Customer",
                "approved_item_ids": [],
            },
            format="json",
        )

        self.assertEqual(
            public_response.status_code,
            status.HTTP_200_OK,
        )

        work_item.refresh_from_db()
        part_item.refresh_from_db()

        self.assertEqual(work_item.consent_status, "DECLINED")
        self.assertEqual(part_item.consent_status, "DECLINED")

        self.assertTrue(
            ConsentLog.objects.filter(
                part_item=part_item,
                decision="DECLINED",
                consent_channel=ConsentLog.ConsentChannel.ONLINE,
            ).exists()
        )

    def test_cannot_add_service_work_item_before_receiving_is_complete(self):
        self.client.force_authenticate(user=self.advisor)

        self.job_card.receiving_completed = False
        self.job_card.save(update_fields=["receiving_completed"])

        response = self.client.post(
            self.work_url,
            {
                "service_item": self.service_item.id,
                "quantity": "1.00",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertIn(
            "Complete vehicle photos",
            str(response.data),
        )
        self.assertFalse(
            JobWorkItem.objects.filter(
                job_card=self.job_card,
            ).exists()
        )

    def test_cannot_generate_estimate_before_receiving_is_complete(self):
        self.client.force_authenticate(user=self.advisor)

        self.job_card.receiving_completed = False
        self.job_card.save(update_fields=["receiving_completed"])

        response = self.client.post(
            f"/api/workshop/job-cards/{self.job_card.id}/generate-estimate/",
            {},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertIn(
            "Complete vehicle receiving",
            str(response.data),
        )


class ApplyServicePackageAPITests(APITestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username="applypackageadmin",
            password="testpass123",
            role="ADMIN",
        )

        self.advisor = User.objects.create_user(
            username="applypackageadvisor",
            password="testpass123",
            role="ADVISOR",
            max_discount_percentage="10.00",
        )

        self.customer = Customer.objects.create(
            name="Package Application Customer",
            phone="9876500099",
        )

        self.make = VehicleMake.objects.create(
            name="Package Application Make",
        )

        self.vehicle_model = VehicleModel.objects.create(
            make=self.make,
            name="Package Application Model",
            vehicle_segment="HATCHBACK",
        )

        self.vehicle = Vehicle.objects.create(
            customer=self.customer,
            vehicle_model=self.vehicle_model,
            registration_number="KL10PK1234",
        )

        self.job_card = JobCard.objects.create(
            customer=self.customer,
            vehicle=self.vehicle,
            odometer_reading=15000,
            created_by=self.admin,
        )

        self.category = ServiceCategory.objects.create(
            name="Package Application Category",
        )

        self.service_item = ServiceItem.objects.create(
            category=self.category,
            code="APPLY001",
            name="Package Application Service",
            tax_percentage="18.00",
        )

        self.service_price = ServiceItemPrice.objects.create(
            service_item=self.service_item,
            vehicle_segment="HATCHBACK",
            labour_rate="500.00",
        )

        self.package = ServicePackage.objects.create(
            name="Package Application Test",
            created_by=self.admin,
        )

        self.url = (
            f"/api/workshop/job-cards/{self.job_card.id}/"
            "apply-service-package/"
        )

        self.client.force_authenticate(user=self.advisor)

    def test_advisor_can_apply_service_package(self):

        ServicePackageItem.objects.create(
            service_package=self.package,
            service_item=self.service_item,
            quantity="2.00",
            created_by=self.admin,
        )

        response = self.client.post(
            self.url,
            {"service_package": self.package.id},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        self.assertEqual(response.data["applied_count"], 1)

        item = JobWorkItem.objects.get(
            job_card=self.job_card,
            service_item=self.service_item,
        )

        self.assertEqual(item.quantity, 2)
        self.assertEqual(item.labour_rate, 500)
        self.assertEqual(item.tax_percentage, 18)
        self.assertEqual(item.consent_status, "PENDING")

    def test_package_application_rolls_back_if_price_is_missing(self):

        ServicePackageItem.objects.create(
            service_package=self.package,
            service_item=self.service_item,
            quantity="1.00",
            created_by=self.admin,
        )

        second_service = ServiceItem.objects.create(
            category=self.category,
            code="APPLY002",
            name="Service Without Segment Price",
            tax_percentage="18.00",
        )

        ServicePackageItem.objects.create(
            service_package=self.package,
            service_item=second_service,
            quantity="1.00",
            created_by=self.admin,
        )

        response = self.client.post(
            self.url,
            {"service_package": self.package.id},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertEqual(
            JobWorkItem.objects.filter(
                job_card=self.job_card,
            ).count(),
            0,
        )

    def test_cannot_apply_package_without_active_items(self):

        response = self.client.post(
            self.url,
            {"service_package": self.package.id},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertEqual(
            JobWorkItem.objects.filter(
                job_card=self.job_card,
            ).count(),
            0,
        )

    def test_cannot_apply_inactive_package(self):

        self.package.is_active = False
        self.package.save()

        response = self.client.post(
            self.url,
            {"service_package": self.package.id},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

        self.assertEqual(
            JobWorkItem.objects.filter(
                job_card=self.job_card,
            ).count(),
            0,
        )

    def test_same_service_item_can_be_added_twice(self):

        first_response = self.client.post(
            f"/api/workshop/job-cards/{self.job_card.id}/work-items/",
            {
                "service_item": self.service_item.id,
                "quantity": "1.00",
                "discount_amount": "0.00",
            },
            format="json",
        )

        second_response = self.client.post(
            f"/api/workshop/job-cards/{self.job_card.id}/work-items/",
            {
                "service_item": self.service_item.id,
                "quantity": "2.00",
                "discount_amount": "0.00",
            },
            format="json",
        )

        self.assertEqual(
            first_response.status_code,
            status.HTTP_201_CREATED,
        )

        self.assertEqual(
            second_response.status_code,
            status.HTTP_201_CREATED,
        )

        items = JobWorkItem.objects.filter(
            job_card=self.job_card,
            service_item=self.service_item,
        )

        self.assertEqual(items.count(), 2)

    def test_missing_service_package_id_returns_400(self):

        response = self.client.post(
            self.url,
            {},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertIn("service_package", response.data)

        self.assertEqual(
            JobWorkItem.objects.filter(
                job_card=self.job_card,
            ).count(),
            0,
        )


    def test_invalid_service_package_id_returns_404(self):

        response = self.client.post(
            self.url,
            {"service_package": 999999},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

        self.assertEqual(
            JobWorkItem.objects.filter(
                job_card=self.job_card,
            ).count(),
            0,
        )


    def test_technician_cannot_apply_service_package(self):

        technician = User.objects.create_user(
            username="applypackagetechnician",
            password="testpass123",
            role="TECHNICIAN",
        )

        self.client.force_authenticate(user=technician)

        response = self.client.post(
            self.url,
            {"service_package": self.package.id},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

        self.assertEqual(
            JobWorkItem.objects.filter(
                job_card=self.job_card,
            ).count(),
            0,
        )


    def test_cannot_apply_package_to_invalid_job_card_status(self):

        self.job_card.status = "COMPLETED"
        self.job_card.save(update_fields=["status"])

        ServicePackageItem.objects.create(
            service_package=self.package,
            service_item=self.service_item,
            quantity="1.00",
            created_by=self.admin,
        )

        response = self.client.post(
            self.url,
            {"service_package": self.package.id},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertEqual(
            JobWorkItem.objects.filter(
                job_card=self.job_card,
            ).count(),
            0,
        )



class ReceivingCompletionAPITests(APITestCase):

    def setUp(self):
        User = get_user_model()

        self.admin = User.objects.create_user(
            username="receiving_admin",
            password="TestPassword123!",
            role="ADMIN",
        )

        self.customer = Customer.objects.create(
            name="Receiving Test Customer",
            phone="9876500099",
        )

        self.make = VehicleMake.objects.create(
            name="Receiving Test Make",
        )

        self.vehicle_model = VehicleModel.objects.create(
            make=self.make,
            name="Receiving Test Model",
            vehicle_segment="HATCHBACK",
        )

        self.vehicle = Vehicle.objects.create(
            customer=self.customer,
            vehicle_model=self.vehicle_model,
            registration_number="KL10RC1234",
        )

        self.job_card = JobCard.objects.create(
            job_card_number="JC-RECEIVING-001",
            customer=self.customer,
            vehicle=self.vehicle,
            odometer_reading=10000,
            created_by=self.admin,
            receiving_completed=False,
        )

        self.url = (
            f"/api/workshop/job-cards/"
            f"{self.job_card.id}/complete-receiving/"
        )

        self.client.force_authenticate(user=self.admin)

    def make_image(self, filename):
        image_buffer = BytesIO()

        Image.new(
            "RGB",
            (100, 100),
            color="white",
        ).save(image_buffer, format="PNG")

        image_buffer.seek(0)

        return SimpleUploadedFile(
            filename,
            image_buffer.getvalue(),
            content_type="image/png",
        )

    def add_required_receiving_data(self):
        self.job_card.signature = self.make_image(
            "customer-signature.png"
        )
        self.job_card.save(update_fields=["signature"])

        for photo_type in ["FRONT", "REAR", "LEFT", "RIGHT"]:
            JobPhoto.objects.create(
                job_card=self.job_card,
                photo=self.make_image(
                    f"{photo_type.lower()}.png"
                ),
                photo_type=photo_type,
                uploaded_by=self.admin,
            )

        JobComplaint.objects.create(
            job_card=self.job_card,
            complaint_name="Engine noise",
            created_by=self.admin,
        )

    def test_receiving_completion_rejects_missing_requirements(self):
        response = self.client.post(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.job_card.refresh_from_db()

        self.assertFalse(self.job_card.receiving_completed)

        self.assertIn("photos", response.data)
        self.assertIn("signature", response.data)
        self.assertIn("complaints", response.data)

    def test_receiving_completion_succeeds_with_all_requirements(self):
        self.add_required_receiving_data()

        response = self.client.post(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.job_card.refresh_from_db()

        self.assertTrue(self.job_card.receiving_completed)
        self.assertTrue(response.data["receiving_completed"])

    def test_repeated_receiving_completion_is_idempotent(self):
        self.add_required_receiving_data()

        first_response = self.client.post(self.url)
        second_response = self.client.post(self.url)

        self.assertEqual(
            first_response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            second_response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            JobPhoto.objects.filter(
                job_card=self.job_card,
            ).count(),
            4,
        )

        self.assertEqual(
            JobComplaint.objects.filter(
                job_card=self.job_card,
            ).count(),
            1,
        )
class TechnicianWorkflowAPITests(APITestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username="techworkflowadmin",
            password="AdminPassword123!",
            role="ADMIN",
        )

        self.advisor = User.objects.create_user(
            username="techworkflowadvisor",
            password="AdminPassword123!",
            role="ADVISOR",
        )

        self.technician = User.objects.create_user(
            username="techworkflowtechnician",
            password="AdminPassword123!",
            role="TECHNICIAN",
        )

        self.customer = Customer.objects.create(
            name="Technician Test Customer",
            phone="9876500099",
        )

        self.make = VehicleMake.objects.create(
            name="Technician Test Make",
        )

        self.vehicle_model = VehicleModel.objects.create(
            make=self.make,
            name="Technician Test Model",
            vehicle_segment="HATCHBACK",
        )

        self.vehicle = Vehicle.objects.create(
            customer=self.customer,
            vehicle_model=self.vehicle_model,
            registration_number="KL10TECH01",
        )

        self.job_card = JobCard.objects.create(
            customer=self.customer,
            vehicle=self.vehicle,
            odometer_reading=10000,
            created_by=self.admin,
            receiving_completed=True,
        )
        self.category = ServiceCategory.objects.create(
            name="Technician Workflow Services",
        )

        self.service_item = ServiceItem.objects.create(
            category=self.category,
            code="TECHWORK001",
            name="Engine Inspection",
            tax_percentage="18.00",
        )

        ServiceItemPrice.objects.create(
            service_item=self.service_item,
            vehicle_segment="HATCHBACK",
            labour_rate="600.00",
        )

        self.finding_url = (
            f"/api/workshop/technician/job-cards/"
            f"{self.job_card.id}/findings/"
        )

        self.submit_url = (
            f"/api/workshop/technician/job-cards/"
            f"{self.job_card.id}/submit/"
        )

        self.review_url = (
            f"/api/workshop/job-cards/"
            f"{self.job_card.id}/technician-review/"
        )

    def test_technician_can_add_finding_and_submit_inspection(self):
        self.client.force_authenticate(user=self.technician)

        finding_response = self.client.post(
            self.finding_url,
            {
                "description": "Engine oil leakage detected",
            },
            format="json",
        )

        self.assertEqual(
            finding_response.status_code,
            status.HTTP_201_CREATED,
        )

        self.job_card.refresh_from_db()

        self.assertEqual(
            self.job_card.technician_status,
            JobCard.TechnicianStatus.IN_PROGRESS,
        )

        submit_response = self.client.post(
            self.submit_url,
            {},
            format="json",
        )

        self.assertEqual(
            submit_response.status_code,
            status.HTTP_200_OK,
        )

        self.job_card.refresh_from_db()

        self.assertEqual(
            self.job_card.technician_status,
            JobCard.TechnicianStatus.SUBMITTED,
        )
        self.assertEqual(
            self.job_card.technician_submitted_by,
            self.technician,
        )
        self.assertIsNotNone(
            self.job_card.technician_submitted_at,
        )

        self.assertTrue(
            AuditLog.objects.filter(
                actor=self.technician,
                action=AuditLog.Action.TECHNICIAN_WORK_SUBMITTED,
                target_id=str(self.job_card.id),
            ).exists()
        )

    def test_technician_cannot_add_finding_after_submission(self):
        self.client.force_authenticate(user=self.technician)

        self.job_card.technician_status = (
            JobCard.TechnicianStatus.SUBMITTED
        )
        self.job_card.save(update_fields=["technician_status"])

        response = self.client.post(
            self.finding_url,
            {
                "description": "Additional engine noise detected",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

        self.assertEqual(
            JobWorkItem.objects.filter(
                job_card=self.job_card,
                source=JobWorkItem.Source.ADDITIONAL,
            ).count(),
            0,
        )

    def test_advisor_cannot_review_before_technician_submission(self):
        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            self.review_url,
            {},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.job_card.refresh_from_db()

        self.assertEqual(
            self.job_card.technician_status,
            JobCard.TechnicianStatus.NOT_STARTED,
        )

    def test_advisor_cannot_review_while_findings_are_unassigned(self):
        self.client.force_authenticate(user=self.technician)

        finding_response = self.client.post(
            self.finding_url,
            {"description": "Engine oil leakage detected"},
            format="json",
        )
        self.assertEqual(
            finding_response.status_code,
            status.HTTP_201_CREATED,
        )

        self.client.post(self.submit_url, {}, format="json")

        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            self.review_url,
            {},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.job_card.refresh_from_db()
        self.assertEqual(
            self.job_card.technician_status,
            JobCard.TechnicianStatus.SUBMITTED,
        )

    def test_advisor_can_assign_finding_and_complete_review(self):
        self.client.force_authenticate(user=self.technician)

        finding_response = self.client.post(
            self.finding_url,
            {"description": "Engine oil leakage detected"},
            format="json",
        )
        self.assertEqual(
            finding_response.status_code,
            status.HTTP_201_CREATED,
        )

        finding_id = finding_response.data["id"]

        submit_response = self.client.post(
            self.submit_url,
            {},
            format="json",
        )
        self.assertEqual(
            submit_response.status_code,
            status.HTTP_200_OK,
        )

        self.client.force_authenticate(user=self.advisor)

        finding_review_url = (
            f"/api/workshop/job-cards/{self.job_card.id}/"
            f"work-items/{finding_id}/review/"
        )

        assignment_response = self.client.post(
            finding_review_url,
            {"service_item_id": self.service_item.id},
            format="json",
        )

        self.assertEqual(
            assignment_response.status_code,
            status.HTTP_200_OK,
        )

        finding = JobWorkItem.objects.get(pk=finding_id)
        self.assertEqual(finding.service_item, self.service_item)
        self.assertEqual(
            finding.consent_status,
            JobWorkItem.ConsentStatus.PENDING,
        )

        review_response = self.client.post(
            self.review_url,
            {},
            format="json",
        )

        self.assertEqual(
            review_response.status_code,
            status.HTTP_200_OK,
        )

        self.job_card.refresh_from_db()

        self.assertEqual(
            self.job_card.technician_status,
            JobCard.TechnicianStatus.REVIEWED,
        )
        self.assertEqual(
            self.job_card.technician_reviewed_by,
            self.advisor,
        )
        self.assertIsNotNone(
            self.job_card.technician_reviewed_at,
        )

        self.assertTrue(
            AuditLog.objects.filter(
                actor=self.advisor,
                action=AuditLog.Action.TECHNICIAN_WORK_REVIEWED,
                target_id=str(self.job_card.id),
            ).exists()
        )

        # Technician review must not approve customer consent.
        self.assertEqual(
            finding.consent_status,
            JobWorkItem.ConsentStatus.PENDING,
        )

class RepairWorkflowAPITests(APITestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username="repairworkflowadmin",
            password="AdminPassword123!",
            role="ADMIN",
        )
        self.advisor = User.objects.create_user(
            username="repairworkflowadvisor",
            password="AdminPassword123!",
            role="ADVISOR",
        )
        self.technician = User.objects.create_user(
            username="repairworkflowtechnician",
            password="AdminPassword123!",
            role="TECHNICIAN",
        )

        self.customer = Customer.objects.create(
            name="Repair Workflow Customer",
            phone="9876500088",
        )
        self.make = VehicleMake.objects.create(
            name="Repair Workflow Make",
        )
        self.vehicle_model = VehicleModel.objects.create(
            make=self.make,
            name="Repair Workflow Model",
            vehicle_segment="HATCHBACK",
        )
        self.vehicle = Vehicle.objects.create(
            customer=self.customer,
            vehicle_model=self.vehicle_model,
            registration_number="KL10REPAIR01",
        )
        self.job_card = JobCard.objects.create(
            customer=self.customer,
            vehicle=self.vehicle,
            odometer_reading=12000,
            created_by=self.admin,
            receiving_completed=True,
        )

        self.category = ServiceCategory.objects.create(
            name="Repair Workflow Services",
        )
        self.service_item = ServiceItem.objects.create(
            category=self.category,
            code="REPAIRWORK001",
            name="Engine Repair",
            tax_percentage="18.00",
        )

        self.work_item = JobWorkItem.objects.create(
            job_card=self.job_card,
            service_item=self.service_item,
            labour_rate="600.00",
            tax_percentage="18.00",
            added_by=self.advisor,
        )

        self.part = Part.objects.create(
            code="REPAIRPART001",
            name="Engine Filter",
            unit_of_measure="PCS",
        )
        self.part_item = JobPartItem.objects.create(
            job_card=self.job_card,
            part=self.part,
            unit_price="250.00",
            tax_percentage="18.00",
        )

        self.estimate = Estimate.objects.create(
            estimate_number=f"EST-{self.job_card.job_card_number}-001",
            version=1,
            job_card=self.job_card,
            status=Estimate.Status.SENT,
            created_by=self.advisor,
        )

        self.work_estimate_item = self.create_estimate_item(
            item_type=EstimateItem.ItemType.WORK,
            description="Engine Repair",
            work_item=self.work_item,
        )
        self.part_estimate_item = self.create_estimate_item(
            item_type=EstimateItem.ItemType.PART,
            description="Engine Filter",
            part_item=self.part_item,
        )

        self.start_url = (
            f"/api/workshop/technician/job-cards/{self.job_card.id}/"
            f"repair-items"
        )
        self.submit_url = self.start_url
        self.review_url = (
            f"/api/workshop/job-cards/{self.job_card.id}/repair-items"
        )

    def create_estimate_item(
        self,
        item_type,
        description,
        work_item=None,
        part_item=None,
    ):
        return EstimateItem.objects.create(
            estimate=self.estimate,
            job_work_item=work_item,
            job_part_item=part_item,
            item_type=item_type,
            description=description,
            quantity="1.00",
            unit_price="600.00" if work_item else "250.00",
            discount_amount="0.00",
            tax_percentage="18.00",
            tax_amount="108.00" if work_item else "45.00",
            line_total="708.00" if work_item else "295.00",
        )

    def approve_estimate_item(self, estimate_item, source_item):
        EstimateItemDecisionLog.objects.create(
            estimate_item=estimate_item,
            decision=EstimateItemDecisionLog.Decision.APPROVED,
            customer_name=self.customer.name,
            notes="Approved for repair",
        )
        source_item.consent_status = source_item.ConsentStatus.APPROVED
        source_item.save(update_fields=["consent_status", "updated_at"])

    def verify_repair_item(self, source_item):
        source_item.repair_status = source_item.RepairStatus.VERIFIED
        source_item.save(
            update_fields=["repair_status", "updated_at"]
        )

    def prepare_approved_verified_work(self):
        self.approve_estimate_item(
            self.work_estimate_item,
            self.work_item,
        )
        self.verify_repair_item(self.work_item)

    def prepare_approved_verified_items(self):
        self.approve_estimate_item(
            self.work_estimate_item,
            self.work_item,
        )
        self.approve_estimate_item(
            self.part_estimate_item,
            self.part_item,
        )
        self.verify_repair_item(self.work_item)
        self.verify_repair_item(self.part_item)

    def final_bill_url(self):
        return (
            f"/api/workshop/job-cards/{self.job_card.id}/final-bill/"
        )

    def work_url(self, action, item_id):
        return (
            f"{self.start_url}/work/{item_id}/{action}/"
        )

    def part_url(self, action, item_id):
        return (
            f"{self.start_url}/part/{item_id}/{action}/"
        )

    def advisor_review_url(self, item_type, item_id):
        return (
            f"{self.review_url}/{item_type}/{item_id}/review/"
        )

    def test_technician_can_start_approved_work_item(self):
        self.approve_estimate_item(
            self.work_estimate_item,
            self.work_item,
        )
        self.client.force_authenticate(user=self.technician)

        response = self.client.post(
            self.work_url("start", self.work_item.id),
            {},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.work_item.refresh_from_db()
        self.assertEqual(
            self.work_item.repair_status,
            JobWorkItem.RepairStatus.IN_PROGRESS,
        )

        self.assertTrue(
            AuditLog.objects.filter(
                actor=self.technician,
                action=AuditLog.Action.REPAIR_ITEM_STARTED,
                target_id=str(self.work_item.id),
            ).exists()
        )

    def test_technician_cannot_start_pending_work_item(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.post(
            self.work_url("start", self.work_item.id),
            {},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

        self.work_item.refresh_from_db()
        self.assertEqual(
            self.work_item.repair_status,
            JobWorkItem.RepairStatus.NOT_STARTED,
        )

    def test_technician_can_start_approved_part_item(self):
        self.approve_estimate_item(
            self.part_estimate_item,
            self.part_item,
        )
        self.client.force_authenticate(user=self.technician)

        response = self.client.post(
            self.part_url("start", self.part_item.id),
            {},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.part_item.refresh_from_db()
        self.assertEqual(
            self.part_item.repair_status,
            JobPartItem.RepairStatus.IN_PROGRESS,
        )

    
    def test_technician_can_submit_started_work_item(self):
        self.approve_estimate_item(
            self.work_estimate_item,
            self.work_item,
        )
        self.work_item.repair_status = JobWorkItem.RepairStatus.IN_PROGRESS
        self.work_item.save(update_fields=["repair_status", "updated_at"])

        self.client.force_authenticate(user=self.technician)

        response = self.client.post(
            self.work_url("submit", self.work_item.id),
            {
                "repair_completion_notes": "Engine repair completed.",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.work_item.refresh_from_db()
        self.assertEqual(
            self.work_item.repair_status,
            JobWorkItem.RepairStatus.SUBMITTED,
        )
        self.assertEqual(
            self.work_item.repair_submitted_by,
            self.technician,
        )
        self.assertIsNotNone(self.work_item.repair_submitted_at)
        self.assertEqual(
            self.work_item.repair_completion_notes,
            "Engine repair completed.",
        )

    def test_technician_cannot_submit_pending_work_item(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.post(
            self.work_url("submit", self.work_item.id),
            {
                "repair_completion_notes": "Attempted submission.",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

        self.work_item.refresh_from_db()
        self.assertEqual(
            self.work_item.repair_status,
            JobWorkItem.RepairStatus.NOT_STARTED,
        )

    def test_advisor_can_verify_submitted_work_item(self):
        self.approve_estimate_item(
            self.work_estimate_item,
            self.work_item,
        )
        self.work_item.repair_status = JobWorkItem.RepairStatus.SUBMITTED
        self.work_item.save(update_fields=["repair_status", "updated_at"])

        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            self.advisor_review_url("work", self.work_item.id),
            {
                "decision": "VERIFIED",
                "repair_review_notes": "Work checked and verified.",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.work_item.refresh_from_db()
        self.assertEqual(
            self.work_item.repair_status,
            JobWorkItem.RepairStatus.VERIFIED,
        )
        self.assertEqual(
            self.work_item.repair_verified_by,
            self.advisor,
        )
        self.assertIsNotNone(self.work_item.repair_verified_at)

    def test_advisor_can_return_submitted_work_item_for_rework(self):
        self.approve_estimate_item(
            self.work_estimate_item,
            self.work_item,
        )
        self.work_item.repair_status = JobWorkItem.RepairStatus.SUBMITTED
        self.work_item.save(update_fields=["repair_status", "updated_at"])

        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            self.advisor_review_url("work", self.work_item.id),
            {
                "decision": "NEEDS_REWORK",
                "repair_review_notes": "Please correct the remaining issue.",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.work_item.refresh_from_db()
        self.assertEqual(
            self.work_item.repair_status,
            JobWorkItem.RepairStatus.NEEDS_REWORK,
        )
        self.assertEqual(
            self.work_item.repair_review_notes,
            "Please correct the remaining issue.",
        )

    
    def test_advisor_cannot_start_repair_item(self):
        self.approve_estimate_item(
            self.work_estimate_item,
            self.work_item,
        )
        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            self.work_url("start", self.work_item.id),
            {},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_technician_cannot_review_repair_item(self):
        self.approve_estimate_item(
            self.work_estimate_item,
            self.work_item,
        )
        self.work_item.repair_status = JobWorkItem.RepairStatus.SUBMITTED
        self.work_item.save(update_fields=["repair_status", "updated_at"])

        self.client.force_authenticate(user=self.technician)

        response = self.client.post(
            self.advisor_review_url("work", self.work_item.id),
            {
                "decision": "VERIFIED",
                "repair_review_notes": "Verification attempt.",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_repair_items_can_be_submitted_and_verified_independently(self):
        self.approve_estimate_item(
            self.work_estimate_item,
            self.work_item,
        )
        self.approve_estimate_item(
            self.part_estimate_item,
            self.part_item,
        )

        self.work_item.repair_status = JobWorkItem.RepairStatus.SUBMITTED
        self.work_item.save(update_fields=["repair_status", "updated_at"])

        self.part_item.repair_status = JobPartItem.RepairStatus.IN_PROGRESS
        self.part_item.save(update_fields=["repair_status", "updated_at"])

        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            self.advisor_review_url("work", self.work_item.id),
            {
                "decision": "VERIFIED",
                "repair_review_notes": "Work verified.",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.work_item.refresh_from_db()
        self.part_item.refresh_from_db()

        self.assertEqual(
            self.work_item.repair_status,
            JobWorkItem.RepairStatus.VERIFIED,
        )
        self.assertEqual(
            self.part_item.repair_status,
            JobPartItem.RepairStatus.IN_PROGRESS,
        )


    def test_advisor_can_generate_final_bill_after_repair_verification(self):
        self.prepare_approved_verified_items()

        self.estimate.status = Estimate.Status.APPROVED
        self.estimate.save(update_fields=["status", "updated_at"])

        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            self.final_bill_url(),
            {},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        final_bill = FinalBill.objects.get(job_card=self.job_card)

        self.assertEqual(final_bill.estimate, self.estimate)
        self.assertEqual(final_bill.status, FinalBill.Status.DRAFT)
        self.assertEqual(final_bill.bill_number, response.data["bill_number"])
        self.assertEqual(final_bill.grand_total, Decimal("1003.00"))
        self.assertEqual(final_bill.items.count(), 2)

        self.assertEqual(
            response.data["approved_item_count"],
            2,
        )

        self.assertTrue(
            AuditLog.objects.filter(
                actor=self.advisor,
                action=AuditLog.Action.FINAL_BILL_GENERATED,
                target_id=str(final_bill.id),
            ).exists()
        )

    def test_final_bill_is_blocked_when_approved_repair_is_not_verified(self):
        self.prepare_approved_verified_items()

        self.part_item.repair_status = (
            JobPartItem.RepairStatus.IN_PROGRESS
        )
        self.part_item.save(
            update_fields=["repair_status", "updated_at"]
        )

        self.estimate.status = Estimate.Status.APPROVED
        self.estimate.save(update_fields=["status", "updated_at"])

        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            self.final_bill_url(),
            {},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertFalse(
            FinalBill.objects.filter(job_card=self.job_card).exists()
        )

    def test_final_bill_excludes_declined_estimate_items(self):
        self.prepare_approved_verified_work()

        EstimateItemDecisionLog.objects.create(
            estimate_item=self.part_estimate_item,
            decision=EstimateItemDecisionLog.Decision.DECLINED,
            customer_name=self.customer.name,
            notes="Customer declined this part.",
        )

        self.estimate.status = Estimate.Status.APPROVED
        self.estimate.save(update_fields=["status", "updated_at"])

        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            self.final_bill_url(),
            {},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        final_bill = FinalBill.objects.get(job_card=self.job_card)

        self.assertEqual(final_bill.items.count(), 1)
        self.assertEqual(final_bill.grand_total, Decimal("708.00"))
        self.assertEqual(
            list(final_bill.items.values_list("description", flat=True)),
            ["Engine Repair"],
        )

    def test_final_bill_cannot_be_generated_twice(self):
        self.prepare_approved_verified_items()

        self.estimate.status = Estimate.Status.APPROVED
        self.estimate.save(update_fields=["status", "updated_at"])

        self.client.force_authenticate(user=self.advisor)

        first_response = self.client.post(
            self.final_bill_url(),
            {},
            format="json",
        )

        self.assertEqual(
            first_response.status_code,
            status.HTTP_201_CREATED,
        )

        second_response = self.client.post(
            self.final_bill_url(),
            {},
            format="json",
        )

        self.assertEqual(
            second_response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertEqual(
            FinalBill.objects.filter(job_card=self.job_card).count(),
            1,
        )

    def test_final_bill_is_blocked_when_estimate_is_not_approved(self):
        self.prepare_approved_verified_items()

        self.estimate.status = Estimate.Status.SENT
        self.estimate.save(update_fields=["status", "updated_at"])

        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            self.final_bill_url(),
            {},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertFalse(
            FinalBill.objects.filter(job_card=self.job_card).exists()
        )

    def test_final_bill_is_blocked_when_no_items_are_approved(self):
        EstimateItemDecisionLog.objects.create(
            estimate_item=self.work_estimate_item,
            decision=EstimateItemDecisionLog.Decision.DECLINED,
            customer_name=self.customer.name,
            notes="Customer declined the work.",
        )
        EstimateItemDecisionLog.objects.create(
            estimate_item=self.part_estimate_item,
            decision=EstimateItemDecisionLog.Decision.DECLINED,
            customer_name=self.customer.name,
            notes="Customer declined the part.",
        )

        self.estimate.status = Estimate.Status.APPROVED
        self.estimate.save(update_fields=["status", "updated_at"])

        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            self.final_bill_url(),
            {},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertFalse(
            FinalBill.objects.filter(job_card=self.job_card).exists()
        )

    def test_technician_cannot_generate_final_bill(self):
        self.prepare_approved_verified_items()

        self.estimate.status = Estimate.Status.APPROVED
        self.estimate.save(update_fields=["status", "updated_at"])

        self.client.force_authenticate(user=self.technician)

        response = self.client.post(
            self.final_bill_url(),
            {},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

        self.assertFalse(
            FinalBill.objects.filter(job_card=self.job_card).exists()
        )

    def create_draft_final_bill(self):
        self.prepare_approved_verified_items()

        self.estimate.status = Estimate.Status.APPROVED
        self.estimate.save(update_fields=["status", "updated_at"])

        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            self.final_bill_url(),
            {},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        return FinalBill.objects.get(job_card=self.job_card)

    def test_admin_and_advisor_can_list_final_bills(self):
        self.create_draft_final_bill()

        list_url = "/api/workshop/final-bills/"

        for user in [self.admin, self.advisor]:
            self.client.force_authenticate(user=user)

            response = self.client.get(list_url)

            self.assertEqual(
                response.status_code,
                status.HTTP_200_OK,
            )
            self.assertEqual(len(response.data), 1)
            self.assertEqual(
                response.data[0]["bill_number"],
                FinalBill.objects.get(
                    job_card=self.job_card
                ).bill_number,
            )

    def test_technician_cannot_list_final_bills(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.get(
            "/api/workshop/final-bills/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_advisor_can_send_draft_final_bill(self):
        final_bill = self.create_draft_final_bill()

        self.client.force_authenticate(user=self.advisor)

        response = self.client.post(
            f"/api/workshop/final-bills/{final_bill.id}/send/",
            {},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        final_bill.refresh_from_db()

        self.assertEqual(
            final_bill.status,
            FinalBill.Status.SENT,
        )
        self.assertIsNotNone(final_bill.sent_at)

        self.assertTrue(
            AuditLog.objects.filter(
                actor=self.advisor,
                action=AuditLog.Action.FINAL_BILL_SENT,
                target_id=str(final_bill.id),
            ).exists()
        )

    def test_sent_final_bill_cannot_be_sent_again(self):
        final_bill = self.create_draft_final_bill()

        self.client.force_authenticate(user=self.advisor)

        send_url = (
            f"/api/workshop/final-bills/{final_bill.id}/send/"
        )

        first_response = self.client.post(
            send_url,
            {},
            format="json",
        )

        self.assertEqual(
            first_response.status_code,
            status.HTTP_200_OK,
        )

        second_response = self.client.post(
            send_url,
            {},
            format="json",
        )

        self.assertEqual(
            second_response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        final_bill.refresh_from_db()

        self.assertEqual(
            final_bill.status,
            FinalBill.Status.SENT,
        )

    def test_customer_can_view_sent_final_bill_using_public_token(self):
        final_bill = self.create_draft_final_bill()

        self.client.post(
            f"/api/workshop/final-bills/{final_bill.id}/send/",
            {},
            format="json",
        )

        self.client.force_authenticate(user=None)

        response = self.client.get(
            reverse(
                "public-final-bill-detail",
                kwargs={"public_token": final_bill.public_token},
            )
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            response.data["bill_number"],
            final_bill.bill_number,
        )
        self.assertEqual(
            response.data["status"],
            FinalBill.Status.SENT,
        )
        self.assertIn("items", response.data)
        self.assertIn("workshop", response.data)
        self.assertNotIn("public_token", response.data)
        self.assertNotIn("created_by", response.data)
        self.assertIsNone(response.data["pdf_file"])

    def test_customer_cannot_view_draft_final_bill(self):
        final_bill = self.create_draft_final_bill()

        self.client.force_authenticate(user=None)

        response = self.client.get(
            reverse(
                "public-final-bill-detail",
                kwargs={"public_token": final_bill.public_token},
            )
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_public_final_bill_rejects_invalid_token(self):
        import uuid

        self.client.force_authenticate(user=None)

        response = self.client.get(
            reverse(
                "public-final-bill-detail",
                kwargs={"public_token": uuid.uuid4()},
            )
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_customer_can_view_sent_final_bill_without_pdf(self):
        final_bill = self.create_draft_final_bill()

        self.client.force_authenticate(user=self.advisor)

        send_response = self.client.post(
            f"/api/workshop/final-bills/{final_bill.id}/send/",
            {},
            format="json",
        )

        self.assertEqual(
            send_response.status_code,
            status.HTTP_200_OK,
        )

        self.client.force_authenticate(user=None)

        response = self.client.get(
            reverse(
                "public-final-bill-detail",
                kwargs={"public_token": final_bill.public_token},
            )
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )
        self.assertIsNone(response.data["pdf_file"])


    def test_advisor_can_download_final_bill_pdf(self):
        final_bill = self.create_draft_final_bill()

        self.client.force_authenticate(user=self.advisor)

        response = self.client.get(
            reverse(
                "final-bill-pdf",
                kwargs={"final_bill_id": final_bill.id},
            )
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            response["Content-Type"],
            "application/pdf",
        )
        expected_filename = (
            f"{final_bill.bill_number.replace('/', '-')}.pdf"
        )

        self.assertIn(
            expected_filename,
            response["Content-Disposition"],
        )

        pdf_content = b"".join(response.streaming_content)

        self.assertTrue(pdf_content.startswith(b"%PDF"))

        final_bill.refresh_from_db()

        self.assertEqual(
            final_bill.status,
            FinalBill.Status.DRAFT,
        )

    def test_technician_cannot_download_final_bill_pdf(self):
        final_bill = self.create_draft_final_bill()

        self.client.force_authenticate(user=self.technician)

        response = self.client.get(
            reverse(
                "final-bill-pdf",
                kwargs={"final_bill_id": final_bill.id},
            )
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_unauthenticated_user_cannot_download_final_bill_pdf(self):
        final_bill = self.create_draft_final_bill()

        self.client.force_authenticate(user=None)

        response = self.client.get(
            reverse(
                "final-bill-pdf",
                kwargs={"final_bill_id": final_bill.id},
            )
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )
