
from django.test import TestCase
from django.contrib.auth import get_user_model

from rest_framework.test import APITestCase
from rest_framework import status
from .models import (
    WorkshopSettings,
    AuditLog,
    Customer,
    Vehicle,
    JobCard,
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
)
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
import base64
from io import BytesIO
from PIL import Image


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

    def test_advisor_cannot_view_parts(self):
        self.client.force_authenticate(user=self.advisor)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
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

    def test_advisor_cannot_view_vehicle_models(self):
        self.client.force_authenticate(user=self.advisor)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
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
            response.data["job_card_number"].startswith("JC-")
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