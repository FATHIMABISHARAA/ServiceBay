from django.db import models
from decimal import Decimal
# Create your models here.
from django.core.validators import MinValueValidator, MaxValueValidator
from django.conf import settings
import uuid
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError

class WorkshopSettings(models.Model):

    workshop_name = models.CharField(
        max_length=200,
        default="ServiceBay Workshop",
    )

    phone = models.CharField(
        max_length=20,
        blank=True,
    )

    email = models.EmailField(
        blank=True,
    )

    address = models.TextField(
        blank=True,
    )

    logo = models.ImageField(
        upload_to="workshop/logo/",
        null=True,
        blank=True,
    )

    gstin = models.CharField(
        max_length=20,
        blank=True,
        default="",
    )

    job_number_prefix = models.CharField(
        max_length=20,
        default="JC",
    )

    estimate_number_prefix = models.CharField(
        max_length=20,
        default="EST",
    )

    estimate_validity_days = models.PositiveSmallIntegerField(
        default=7,
        validators=[
            MinValueValidator(1),
            MaxValueValidator(365),
        ],
    )

    terms_text = models.TextField(
        blank=True,
        default=(
            "1. Estimate is valid for the stated validity period.\n"
            "2. Additional work discovered during service requires customer approval."
        ),
    )

    auto_approval_enabled = models.BooleanField(
        default=False,
    )

    auto_approval_threshold = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
    )

    primary_colour = models.CharField(
        max_length=20,
        default="#1D4ED8",
    )

    opening_time = models.TimeField(
        null=True,
        blank=True,
    )

    closing_time = models.TimeField(
        null=True,
        blank=True,
    )

    financial_year = models.CharField(
        max_length=20,
        default="2026-2027",
    )

    tax_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100),
        ],
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def __str__(self):
        return self.workshop_name

class AuditLogQuerySet(models.QuerySet):

    def update(self, **kwargs):
        raise ValueError("Audit logs cannot be modified.")

    def delete(self):
        raise ValueError("Audit logs cannot be deleted.")


class AuditLogManager(models.Manager):
    def get_queryset(self):
        return AuditLogQuerySet(self.model, using=self._db)


class AuditLog(models.Model):
    objects = AuditLogManager()

    class Action(models.TextChoices):
        LOGIN = "LOGIN", "Login"
        LOGOUT = "LOGOUT", "Logout"
        STAFF_CREATED = "STAFF_CREATED", "Staff Created"
        STAFF_UPDATED = "STAFF_UPDATED", "Staff Updated"
        STAFF_DEACTIVATED = "STAFF_DEACTIVATED", "Staff Deactivated"
        STAFF_REACTIVATED = "STAFF_REACTIVATED", "Staff Reactivated"
        WORKSHOP_SETTINGS_UPDATED = (
            "WORKSHOP_SETTINGS_UPDATED",
            "Workshop Settings Updated",
        )
        DISCOUNT_APPLIED = "DISCOUNT_APPLIED", "Discount Applied"
        PRICE_OVERRIDE = "PRICE_OVERRIDE", "Price Override"
        CONSENT_RECORDED = "CONSENT_RECORDED", "Consent Recorded"
        VEHICLE_TRANSFERRED = "VEHICLE_TRANSFERRED", "Vehicle Transferred"
        CATALOG_UPDATED = "CATALOG_UPDATED", "Catalog Updated"
        ESTIMATE_GENERATED = "ESTIMATE_GENERATED", "Estimate Generated"
        ESTIMATE_DECIDED = "ESTIMATE_DECIDED", "Estimate Decided"
        FINAL_BILL_GENERATED = (
            "FINAL_BILL_GENERATED",
            "Final Bill Generated",
        )
        FINAL_BILL_SENT = (
            "FINAL_BILL_SENT",
            "Final Bill Sent",
        )
        CALLBACK_REQUESTED = "CALLBACK_REQUESTED", "Callback Requested"

        TECHNICIAN_WORK_SUBMITTED = (
            "TECHNICIAN_WORK_SUBMITTED",
            "Technician Work Submitted",
        )
        TECHNICIAN_WORK_REVIEWED = (
            "TECHNICIAN_WORK_REVIEWED",
            "Technician Work Reviewed",
        )

        REPAIR_ITEM_STARTED = (
            "REPAIR_ITEM_STARTED",
            "Repair Item Started",
        )
        REPAIR_ITEM_SUBMITTED = (
            "REPAIR_ITEM_SUBMITTED",
            "Repair Item Submitted",
        )
        REPAIR_ITEM_VERIFIED = (
            "REPAIR_ITEM_VERIFIED",
            "Repair Item Verified",
        )
        REPAIR_ITEM_RETURNED = (
            "REPAIR_ITEM_RETURNED",
            "Repair Item Returned for Rework",
        )

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
    )

    action = models.CharField(
        max_length=50,
        choices=Action.choices,
    )

    target_type = models.CharField(
        max_length=100,
        blank=True,
    )

    target_id = models.CharField(
        max_length=100,
        blank=True,
    )

    description = models.TextField()

    metadata = models.JSONField(
        default=dict,
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if self.pk and type(self).objects.filter(pk=self.pk).exists():
            raise ValueError("Audit logs cannot be modified.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("Audit logs cannot be deleted.")

    def __str__(self):
        return f"{self.action} - {self.created_at}"

class Customer(models.Model):

    class CustomerType(models.TextChoices):
        INDIVIDUAL = "INDIVIDUAL", "Individual"
        FLEET = "FLEET", "Fleet"

    code = models.CharField(
        max_length=30,
        unique=True,
        null=True,
        blank=True,
    )

    name = models.CharField(
        max_length=200,
    )

    phone = models.CharField(
        max_length=20,
        db_index=True,
    )

    whatsapp_number = models.CharField(
        max_length=20,
        blank=True,
        default="",
    )

    alternate_phone = models.CharField(
        max_length=20,
        blank=True,
    )

    email = models.EmailField(
        blank=True,
    )

    address = models.TextField(
        blank=True,
    )

    gstin = models.CharField(
        max_length=20,
        blank=True,
        default="",
    )

    customer_type = models.CharField(
        max_length=20,
        choices=CustomerType.choices,
        default=CustomerType.INDIVIDUAL,
    )
    is_active = models.BooleanField(
        default=True,
    )

    is_deleted = models.BooleanField(
        default=False,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_customers",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if not self.code:
            self.code = f"CUST-{self.pk:05d}"
            type(self).objects.filter(pk=self.pk).update(code=self.code)

    def __str__(self):
        return f"{self.name} - {self.phone}"



class ServiceCategory(models.Model):

    name = models.CharField(
        max_length=100,
        unique=True,
    )

    icon_reference = models.CharField(
        max_length=100,
        blank=True,
    )

    sort_order = models.PositiveIntegerField(
        default=0,
    )

    is_active = models.BooleanField(
        default=True,
    )

    is_deleted = models.BooleanField(
        default=False,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_service_categories",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name



class ServiceItem(models.Model):


    category = models.ForeignKey(
        ServiceCategory,
        on_delete=models.PROTECT,
        related_name="service_items",
    )

    code = models.CharField(
        max_length=50,
        unique=True,
    )

    name = models.CharField(
        max_length=200,
    )

    malayalam_name = models.CharField(
        max_length=200,
        blank=True,
    )

    sac_code = models.CharField(
        max_length=20,
        blank=True,
    )

    tax_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100),
        ],
    )

    standard_hours = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        validators=[
            MinValueValidator(0),
        ],
    )

    requires_parts = models.BooleanField(
        default=False,
    )

    is_common = models.BooleanField(
        default=False,
    )

    sort_order = models.PositiveIntegerField(
        default=0,
    )

    is_active = models.BooleanField(
        default=True,
    )

    is_deleted = models.BooleanField(
        default=False,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_service_items",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["sort_order", "name"]

    def __str__(self):
        return f"{self.code} - {self.name}"

class ServiceItemPrice(models.Model):

    class VehicleSegment(models.TextChoices):
        HATCHBACK = "HATCHBACK", "Hatchback"
        SEDAN = "SEDAN", "Sedan"
        SUV = "SUV", "SUV"
        MUV = "MUV", "MUV"
        COMMERCIAL = "COMMERCIAL", "Commercial"

    service_item = models.ForeignKey(
        ServiceItem,
        on_delete=models.CASCADE,
        related_name="vehicle_prices",
    )

    vehicle_segment = models.CharField(
        max_length=20,
        choices=VehicleSegment.choices,
    )

    labour_rate = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[
            MinValueValidator(0),
        ],
    )

    is_deleted = models.BooleanField(
        default=False,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_service_item_prices",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["vehicle_segment"]
        constraints = [
            models.UniqueConstraint(
                fields=["service_item", "vehicle_segment"],
                name="unique_service_item_vehicle_segment",
            ),
        ]

    def __str__(self):
        return f"{self.service_item.name} - {self.vehicle_segment}"



class Part(models.Model):

    code = models.CharField(
        max_length=50,
        unique=True,
    )

    name = models.CharField(
        max_length=200,
    )

    part_number = models.CharField(
        max_length=100,
        blank=True,
    )

    hsn_code = models.CharField(
        max_length=20,
        blank=True,
    )

    unit_of_measure = models.CharField(
        max_length=30,
    )

    selling_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
    )

    tax_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100),
        ],
    )

    is_active = models.BooleanField(
        default=True,
    )

    is_deleted = models.BooleanField(
        default=False,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_parts",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.code} - {self.name}"


class ServicePartKit(models.Model):

    service_item = models.ForeignKey(
        ServiceItem,
        on_delete=models.PROTECT,
        related_name="part_kits",
    )

    part = models.ForeignKey(
        Part,
        on_delete=models.PROTECT,
        related_name="service_part_kits",
    )

    quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=1,
        validators=[
            MinValueValidator(0.01),
        ],
    )

    is_optional = models.BooleanField(
        default=False,
    )

    vehicle_segment = models.CharField(
        max_length=20,
        choices=ServiceItemPrice.VehicleSegment.choices,
        blank=True,
        default="",
    )

    is_active = models.BooleanField(
        default=True,
    )

    is_deleted = models.BooleanField(
        default=False,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_service_part_kits",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["service_item__name", "part__name"]
        constraints = [
            models.UniqueConstraint(
                fields=["service_item", "part", "vehicle_segment"],
                condition=models.Q(is_deleted=False),
                name="unique_active_service_part_kit",
            ),
        ]

    def __str__(self):
        return (
            f"{self.service_item.name} - "
            f"{self.part.name}"
        )

    
class ServicePackage(models.Model):

    name = models.CharField(
        max_length=200,
    )

    code = models.CharField(
        max_length=50,
        blank=True,
        default="",
    )

    description = models.TextField(
        blank=True,
    )

    applicable_segment = models.CharField(
        max_length=20,
        choices=ServiceItemPrice.VehicleSegment.choices,
        blank=True,
        default="",
    )

    fuel_type = models.CharField(
        max_length=20,
        blank=True,
        default="",
    )

    odometer_from = models.PositiveIntegerField(
        null=True,
        blank=True,
    )

    odometer_to = models.PositiveIntegerField(
        null=True,
        blank=True,
    )

    is_free_service = models.BooleanField(
        default=False,
    )

    is_active = models.BooleanField(
        default=True,
    )

    is_deleted = models.BooleanField(
        default=False,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_service_packages",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["name"],
                condition=models.Q(is_deleted=False),
                name="unique_active_service_package_name",
            ),
        ]

    def __str__(self):
        return self.name

class ServicePackageItem(models.Model):

    service_package = models.ForeignKey(
        ServicePackage,
        on_delete=models.PROTECT,
        related_name="package_items",
    )

    service_item = models.ForeignKey(
        ServiceItem,
        on_delete=models.PROTECT,
        related_name="package_inclusions",
    )

    quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=1,
        validators=[
            MinValueValidator(0.01),
        ],
    )

    is_pre_ticked = models.BooleanField(
        default=True,
    )

    sort_order = models.PositiveIntegerField(
        default=0,
    )

    is_active = models.BooleanField(
        default=True,
    )

    is_deleted = models.BooleanField(
        default=False,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_service_package_items",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["service_package__name", "sort_order", "service_item__name"]
        constraints = [
            models.UniqueConstraint(
                fields=["service_package", "service_item"],
                condition=models.Q(is_deleted=False),
                name="unique_active_service_package_item",
            ),
        ]

    def __str__(self):
        return (
            f"{self.service_package.name} - "
            f"{self.service_item.name}"
        )

class VehicleMake(models.Model):

    name = models.CharField(
        max_length=100,
        unique=True,
    )

    is_active = models.BooleanField(
        default=True,
    )

    is_deleted = models.BooleanField(
        default=False,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_vehicle_makes",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

class VehicleModel(models.Model):

    class VehicleSegment(models.TextChoices):
        HATCHBACK = "HATCHBACK", "Hatchback"
        SEDAN = "SEDAN", "Sedan"
        SUV = "SUV", "SUV"
        MUV = "MUV", "MUV"
        COMMERCIAL = "COMMERCIAL", "Commercial"

    make = models.ForeignKey(
        VehicleMake,
        on_delete=models.PROTECT,
        related_name="vehicle_models",
    )

    name = models.CharField(
        max_length=100,
    )

    vehicle_segment = models.CharField(
        max_length=20,
        choices=VehicleSegment.choices,
    )

    is_active = models.BooleanField(
        default=True,
    )

    is_deleted = models.BooleanField(
        default=False,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_vehicle_models",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["make__name", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["make", "name"],
                name="unique_vehicle_model_per_make",
            ),
        ]

    def __str__(self):
        return f"{self.make.name} - {self.name}"

class Vehicle(models.Model):

    class FuelType(models.TextChoices):
        PETROL = "PETROL", "Petrol"
        DIESEL = "DIESEL", "Diesel"
        CNG = "CNG", "CNG"
        ELECTRIC = "ELECTRIC", "Electric"
        HYBRID = "HYBRID", "Hybrid"

    class Transmission(models.TextChoices):
        MANUAL = "MANUAL", "Manual"
        AUTOMATIC = "AUTOMATIC", "Automatic"
        AMT = "AMT", "AMT"
        CVT = "CVT", "CVT"
        DCT = "DCT", "DCT"

    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name="vehicles",
    )

    vehicle_model = models.ForeignKey(
        VehicleModel,
        on_delete=models.PROTECT,
        related_name="vehicles",
    )

    registration_number = models.CharField(
        max_length=20,
        db_index=True,
    )

    variant = models.CharField(
        max_length=100,
        blank=True,
        default="",
    )

    year = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )

    fuel_type = models.CharField(
        max_length=20,
        choices=FuelType.choices,
        blank=True,
        default="",
    )

    transmission = models.CharField(
        max_length=20,
        choices=Transmission.choices,
        blank=True,
        default="",
    )

    chassis_number = models.CharField(
        max_length=50,
        blank=True,
        default="",
    )

    engine_number = models.CharField(
        max_length=50,
        blank=True,
        default="",
    )

    current_odometer = models.PositiveIntegerField(
        null=True,
        blank=True,
    )

    colour = models.CharField(
        max_length=50,
        blank=True,
        default="",
    )

    is_active = models.BooleanField(
        default=True,
    )

    is_deleted = models.BooleanField(
        default=False,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_vehicles",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["registration_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["registration_number"],
                condition=models.Q(is_deleted=False),
                name="unique_active_vehicle_registration",
            )
        ]

    def save(self, *args, **kwargs):
        self.registration_number = (
            self.registration_number.upper()
            .replace(" ", "")
            .replace("-", "")
        )
        super().save(*args, **kwargs)

    def __str__(self):
        return self.registration_number

class ComplaintCategory(models.Model):

    name = models.CharField(
        max_length=100,
        unique=True,
    )

    sort_order = models.PositiveIntegerField(
        default=0,
    )

    is_active = models.BooleanField(
        default=True,
    )

    is_deleted = models.BooleanField(
        default=False,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_complaint_categories",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name

class ComplaintItem(models.Model):

    category = models.ForeignKey(
        ComplaintCategory,
        on_delete=models.PROTECT,
        related_name="complaint_items",
    )

    name = models.CharField(
        max_length=200,
    )

    malayalam_name = models.CharField(
        max_length=200,
        blank=True,
    )

    sort_order = models.PositiveIntegerField(
        default=0,
    )

    is_active = models.BooleanField(
        default=True,
    )

    is_deleted = models.BooleanField(
        default=False,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_complaint_items",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["category__sort_order", "sort_order", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["category", "name"],
                condition=models.Q(is_deleted=False),
                name="unique_active_complaint_per_category",
            ),
        ]

    def __str__(self):
        return self.name

class ComplaintServiceMap(models.Model):

    class MappingType(models.TextChoices):
        AUTO_ADD = "AUTO_ADD", "Auto Add"
        SUGGEST = "SUGGEST", "Suggest"

    complaint_item = models.ForeignKey(
        ComplaintItem,
        on_delete=models.PROTECT,
        related_name="service_mappings",
    )

    service_item = models.ForeignKey(
        ServiceItem,
        on_delete=models.PROTECT,
        related_name="complaint_mappings",
    )

    mapping_type = models.CharField(
        max_length=20,
        choices=MappingType.choices,
        default=MappingType.SUGGEST,
    )

    is_active = models.BooleanField(
        default=True,
    )

    is_deleted = models.BooleanField(
        default=False,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_complaint_service_maps",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["complaint_item__name", "service_item__name"]
        constraints = [
            models.UniqueConstraint(
                fields=["complaint_item", "service_item"],
                condition=models.Q(is_deleted=False),
                name="unique_active_complaint_service_map",
            ),
        ]

    def __str__(self):
        return (
            f"{self.complaint_item.name} - "
            f"{self.service_item.name}"
        )


def get_indian_financial_year(target_date=None):
    target_date = target_date or timezone.localdate()
    if target_date.month >= 4:
        start_year = target_date.year
    else:
        start_year = target_date.year - 1
    end_short = (start_year + 1) % 100
    return f"{start_year}-{end_short:02d}"


class FinancialYearSequence(models.Model):
    doc_type = models.CharField(max_length=20)
    financial_year = models.CharField(max_length=20)
    last_number = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["doc_type", "financial_year"],
                name="unique_fy_sequence_per_doc_type",
            )
        ]

    @classmethod
    def next_number(cls, doc_type, prefix):
        from django.db import transaction

        fy = get_indian_financial_year()
        with transaction.atomic():
            seq, _ = cls.objects.select_for_update().get_or_create(
                doc_type=doc_type,
                financial_year=fy,
                defaults={"last_number": 0},
            )
            seq.last_number += 1
            seq.save(update_fields=["last_number", "updated_at"])
            return f"{prefix.strip('/')}/{fy}/{seq.last_number:04d}"


class JobCard(models.Model):

    class Status(models.TextChoices):
        RECEIVED = "RECEIVED", "Received"
        WORKSHEET = "WORKSHEET", "Worksheet"
        ESTIMATE = "ESTIMATE", "Estimate Sent"
        APPROVED = "APPROVED", "Approved"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"

    job_card_number = models.CharField(
        max_length=30,
        unique=True,
    )

    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name="job_cards",
    )

    vehicle = models.ForeignKey(
        Vehicle,
        on_delete=models.PROTECT,
        related_name="job_cards",
    )

    odometer_reading = models.PositiveIntegerField(
        validators=[MinValueValidator(0)],
    )
    fuel_level_percent = models.PositiveSmallIntegerField(
        default=0,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100),
        ],
    )
    accessory_checklist = models.JSONField(
        default=dict,
        blank=True,
    )
    signature = models.ImageField(
        upload_to="job_cards/signatures/",
        null=True,
        blank=True,
    )
    receiving_completed = models.BooleanField(
        default=True,
    )
    received_at = models.DateTimeField(
        auto_now_add=True,
    )

    expected_delivery_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.RECEIVED,
    )

    advisor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="advised_job_cards",
    )

    advisor_notes = models.TextField(
        blank=True,
    )
    class TechnicianStatus(models.TextChoices):
        NOT_STARTED = "NOT_STARTED", "Not Started"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        SUBMITTED = "SUBMITTED", "Submitted"
        REVIEWED = "REVIEWED", "Reviewed"

    technician_status = models.CharField(
        max_length=20,
        choices=TechnicianStatus.choices,
        default=TechnicianStatus.NOT_STARTED,
    )

    technician_submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="submitted_technician_job_cards",
    )

    technician_submitted_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    technician_reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_technician_job_cards",
    )

    technician_reviewed_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    discount_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )

    discount_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
    )

    subtotal = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )

    tax_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )

    grand_total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )

    public_token = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_job_cards",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["-received_at"]

    def clean(self):
        from django.core.exceptions import ValidationError

        if self.customer_id and self.vehicle_id:
            if self.vehicle.customer_id != self.customer_id:
                raise ValidationError({
                    "vehicle": "This vehicle does not belong to the selected customer."
                })

        if self.vehicle_id and not self.vehicle.is_active:
            raise ValidationError({
                "vehicle": "Cannot create a job card for an inactive vehicle."
            })

        if self.customer_id and not self.customer.is_active:
            raise ValidationError({
                "customer": "Cannot create a job card for an inactive customer."
            })
        
    def save(self, *args, **kwargs):
        if not self.job_card_number:
            ws = WorkshopSettings.objects.first()
            prefix = ws.job_number_prefix if ws and ws.job_number_prefix else "JC"
            self.job_card_number = FinancialYearSequence.next_number(
                "JOB_CARD",
                prefix,
            )

        super().save(*args, **kwargs)

    def __str__(self):
        return self.job_card_number



class JobComplaint(models.Model):
    job_card = models.ForeignKey(
        JobCard,
        on_delete=models.CASCADE,
        related_name="complaints",
    )

    complaint_item = models.ForeignKey(
        ComplaintItem,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="job_complaints",
    )

    # Snapshot of the complaint wording at receiving time.
    complaint_name = models.CharField(
        max_length=200,
    )

    malayalam_name = models.CharField(
        max_length=200,
        blank=True,
    )

    is_custom = models.BooleanField(
        default=False,
    )

    sort_order = models.PositiveIntegerField(
        default=0,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_job_complaints",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ["sort_order", "created_at"]

    def __str__(self):
        return f"{self.job_card.job_card_number} - {self.complaint_name}"

class JobPhoto(models.Model):

    class PhotoType(models.TextChoices):
        FRONT = "FRONT", "Front"
        REAR = "REAR", "Rear"
        LEFT = "LEFT", "Left Side"
        RIGHT = "RIGHT", "Right Side"
        DAMAGE = "DAMAGE", "Damage"
        OTHER = "OTHER", "Other"

    job_card = models.ForeignKey(
        JobCard,
        on_delete=models.CASCADE,
        related_name="photos",
    )

    photo = models.ImageField(
        upload_to="job_cards/photos/",
    )

    photo_type = models.CharField(
        max_length=20,
        choices=PhotoType.choices,
    )

    caption = models.CharField(
        max_length=255,
        blank=True,
    )

    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="uploaded_job_photos",
    )

    uploaded_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ["uploaded_at"]

        constraints = [
            models.UniqueConstraint(
                fields=["job_card", "photo_type"],
                condition=models.Q(
                    photo_type__in=[
                        "FRONT",
                        "REAR",
                        "LEFT",
                        "RIGHT",
                    ]
                ),
                name="unique_required_job_photo_angle",
            ),
        ]

    def __str__(self):
        return f"{self.job_card.job_card_number} - {self.photo_type}"


class JobWorkItem(models.Model):
        
    class RepairStatus(models.TextChoices):
        NOT_STARTED = "NOT_STARTED", "Not Started"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        SUBMITTED = "SUBMITTED", "Submitted for Verification"
        VERIFIED = "VERIFIED", "Verified"
        NEEDS_REWORK = "NEEDS_REWORK", "Needs Rework"

    class ConsentStatus(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        DECLINED = "DECLINED", "Declined"
        DEFERRED = "DEFERRED", "Deferred"

    class Source(models.TextChoices):
        PACKAGE = "PACKAGE", "Package"
        COMPLAINT = "COMPLAINT", "Complaint"
        ADDITIONAL = "ADDITIONAL", "Additional"
        MANUAL = "MANUAL", "Manual"

    job_card = models.ForeignKey(
        JobCard,
        on_delete=models.CASCADE,
        related_name="work_items",
    )

    service_item = models.ForeignKey(
        ServiceItem,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="job_work_items",
    )

    custom_label = models.CharField(
        max_length=200,
        blank=True,
        default="",
    )

    source = models.CharField(
        max_length=20,
        choices=Source.choices,
        default=Source.MANUAL,
    )

    quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=1,
        validators=[MinValueValidator(0.01)],
    )

    labour_rate = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )

    discount_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )

    discount_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
    )

    tax_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100),
        ],
    )

    line_total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )

    repair_status = models.CharField(
        max_length=20,
        choices=RepairStatus.choices,
        default=RepairStatus.NOT_STARTED,
    )

    repair_submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="submitted_repair_work_items",
    )

    repair_submitted_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    repair_verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="verified_repair_work_items",
    )

    repair_verified_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    repair_completion_notes = models.TextField(blank=True)
    repair_review_notes = models.TextField(blank=True)

    consent_status = models.CharField(
        max_length=20,
        choices=ConsentStatus.choices,
        default=ConsentStatus.PENDING,
    )

    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="added_work_items",
    )

    sort_order = models.PositiveIntegerField(default=0)
    round_number = models.PositiveIntegerField(default=1)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["sort_order", "created_at"]

    @property
    def display_name(self):
        return self.service_item.name if self.service_item_id else self.custom_label

    def __str__(self):
        return f"{self.job_card.job_card_number} - {self.display_name}"


class JobPartItem(models.Model):

    class RepairStatus(models.TextChoices):
        NOT_STARTED = "NOT_STARTED", "Not Started"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        SUBMITTED = "SUBMITTED", "Submitted for Verification"
        VERIFIED = "VERIFIED", "Verified"
        NEEDS_REWORK = "NEEDS_REWORK", "Needs Rework"

    class ConsentStatus(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        DECLINED = "DECLINED", "Declined"
        DEFERRED = "DEFERRED", "Deferred"

    job_card = models.ForeignKey(
        JobCard,
        on_delete=models.CASCADE,
        related_name="part_items",
    )

    part = models.ForeignKey(
        Part,
        on_delete=models.PROTECT,
        related_name="job_part_items",
    )
    work_item = models.ForeignKey(
        JobWorkItem,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="part_items",
    )

    service_part_kit = models.ForeignKey(
        ServicePartKit,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="job_part_items",
    )
    quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=1,
        validators=[MinValueValidator(0.01)],
    )

    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )

    is_selected = models.BooleanField(
        default=True,
    )

    discount_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )

    discount_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
    )

    tax_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100),
        ],
    )

    line_total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )

    consent_status = models.CharField(
        max_length=20,
        choices=ConsentStatus.choices,
        default=ConsentStatus.PENDING,
    )
    repair_status = models.CharField(
        max_length=20,
        choices=RepairStatus.choices,
        default=RepairStatus.NOT_STARTED,
    )

    repair_submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="submitted_repair_part_items",
    )

    repair_submitted_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    repair_verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="verified_repair_part_items",
    )

    repair_verified_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    repair_completion_notes = models.TextField(blank=True)
    repair_review_notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.job_card.job_card_number} - {self.part.name}"



class ConsentLogQuerySet(models.QuerySet):

    def update(self, **kwargs):
        raise ValueError("Consent logs cannot be modified.")

    def delete(self):
        raise ValueError("Consent logs cannot be deleted.")


class ConsentLogManager(models.Manager):

    def get_queryset(self):
        return ConsentLogQuerySet(self.model, using=self._db)


class ConsentLog(models.Model):

    objects = ConsentLogManager()

    class ItemType(models.TextChoices):
        WORK = "WORK", "Work"
        PART = "PART", "Part"

    class ConsentDecision(models.TextChoices):
        APPROVED = "APPROVED", "Approved"
        DECLINED = "DECLINED", "Declined"
        DEFERRED = "DEFERRED", "Deferred"

    class EventType(models.TextChoices):
        DECISION = "DECISION", "Consent Decision"
        RECONSENT_REQUIRED = (
            "RECONSENT_REQUIRED",
            "Re-consent Required",
        )
        

    class ConsentChannel(models.TextChoices):
        PHONE = "PHONE", "Phone"
        WHATSAPP = "WHATSAPP", "WhatsApp"
        IN_PERSON = "IN_PERSON", "In Person"
        ONLINE = "ONLINE", "Online"
        SYSTEM = "SYSTEM", "System"
        AUTO_THRESHOLD = "AUTO_THRESHOLD", "Auto Threshold"

    job_card = models.ForeignKey(
        JobCard,
        on_delete=models.PROTECT,
        related_name="consent_logs",
    )

    item_type = models.CharField(
        max_length=10,
        choices=ItemType.choices,
    )

    work_item = models.ForeignKey(
        JobWorkItem,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="consent_logs",
    )

    part_item = models.ForeignKey(
        JobPartItem,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="consent_logs",
    )

    decision = models.CharField(
        max_length=20,
        choices=ConsentDecision.choices,
        null=True,
        blank=True,
    )
    event_type = models.CharField(
        max_length=30,
        choices=EventType.choices,
        default=EventType.DECISION,
    )

    consent_channel = models.CharField(
        max_length=20,
        choices=ConsentChannel.choices,
        null=True,
        blank=True,
    )

    consenting_person = models.CharField(
        max_length=150,
        blank=True,
    )

    customer_ip = models.GenericIPAddressField(
        null=True,
        blank=True,
    )

    consent_round = models.PositiveIntegerField(
        default=1,
    )

    quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    discount_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
    )

    notes = models.TextField(blank=True)

    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="recorded_consents",
    )

    recorded_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ["recorded_at"]


    
    def clean(self):
        from django.core.exceptions import ValidationError

        if self.event_type == self.EventType.DECISION:
            if self.decision not in self.ConsentDecision.values:
                raise ValidationError({
                    "decision": (
                        "A valid consent decision is required "
                        "for decision events."
                    )
                })

        elif self.event_type == self.EventType.RECONSENT_REQUIRED:
            if self.decision is not None:
                raise ValidationError({
                    "decision": (
                        "Re-consent-required events must not "
                        "contain a consent decision."
                    )
                })

        else:
            raise ValidationError({
                "event_type": "Invalid consent event type."
            })


        if self.event_type == self.EventType.DECISION:
            if not self.consent_channel:
                raise ValidationError({
                    "consent_channel": (
                        "Consent channel is required for decision events."
                    )
                })

            if not self.consenting_person.strip():
                raise ValidationError({
                    "consenting_person": (
                        "Consenting person's name is required."
                    )
                })

        if self.item_type == self.ItemType.WORK:
            if not self.work_item_id or self.part_item_id:
                raise ValidationError(
                    "Work consent must reference exactly one work item."
                )

            if self.work_item.job_card_id != self.job_card_id:
                raise ValidationError(
                    "Work item and consent log must belong to the same job card."
                )

        elif self.item_type == self.ItemType.PART:
            if not self.part_item_id or self.work_item_id:
                raise ValidationError(
                    "Part consent must reference exactly one part item."
                )

            if self.part_item.job_card_id != self.job_card_id:
                raise ValidationError(
                    "Part item and consent log must belong to the same job card."
                )

        else:
            raise ValidationError("Invalid consent item type.")

    def save(self, *args, **kwargs):
        self.full_clean()

        if self.pk and type(self).objects.filter(pk=self.pk).exists():
            raise ValueError("Consent logs cannot be modified.")

        super().save(*args, **kwargs)


    def delete(self, *args, **kwargs):
        raise ValueError("Consent logs cannot be deleted.")

    def __str__(self):
        return f"{self.job_card.job_card_number} - {self.item_type} - {self.decision}"


class ConsentRequest(models.Model):

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        COMPLETED = "COMPLETED", "Completed"
        EXPIRED = "EXPIRED", "Expired"
        CANCELLED = "CANCELLED", "Cancelled"

    token = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
    )

    job_card = models.ForeignKey(
        JobCard,
        on_delete=models.PROTECT,
        related_name="consent_requests",
    )

    consent_round = models.PositiveIntegerField()

    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.PENDING,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_consent_requests",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return (
            f"{self.job_card.job_card_number} "
            f"- Consent Round {self.consent_round}"
        )


class ConsentRequestItem(models.Model):

    class ItemType(models.TextChoices):
        WORK = "WORK", "Work"
        PART = "PART", "Part"

    consent_request = models.ForeignKey(
        ConsentRequest,
        on_delete=models.PROTECT,
        related_name="items",
    )

    item_type = models.CharField(
        max_length=10,
        choices=ItemType.choices,
    )

    work_item = models.ForeignKey(
        JobWorkItem,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="consent_request_items",
    )

    part_item = models.ForeignKey(
        JobPartItem,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="consent_request_items",
    )

    description = models.CharField(max_length=255)

    quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    discount_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
    )
    tax_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
    )

    class Meta:
        ordering = ["id"]

    def clean(self):
        from django.core.exceptions import ValidationError

        if self.item_type == self.ItemType.WORK:
            if not self.work_item_id or self.part_item_id:
                raise ValidationError(
                    "Work request item must reference exactly one work item."
                )

        elif self.item_type == self.ItemType.PART:
            if not self.part_item_id or self.work_item_id:
                raise ValidationError(
                    "Part request item must reference exactly one part item."
                )

        else:
            raise ValidationError("Invalid consent request item type.")

        if self.consent_request_id:
            if self.item_type == self.ItemType.WORK:
                if (
                    self.work_item.job_card_id
                    != self.consent_request.job_card_id
                ):
                    raise ValidationError(
                        "Work item must belong to the request's job card."
                    )
            else:
                if (
                    self.part_item.job_card_id
                    != self.consent_request.job_card_id
                ):
                    raise ValidationError(
                        "Part item must belong to the request's job card."
                    )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.description



class Estimate(models.Model):

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        SENT = "SENT", "Sent"
        APPROVED = "APPROVED", "Approved"
        DECLINED = "DECLINED", "Declined"
        SUPERSEDED = "SUPERSEDED", "Superseded"

    estimate_number = models.CharField(
        max_length=30,
        unique=True,
    )
    version = models.PositiveIntegerField(default=1)

    job_card = models.ForeignKey(
        JobCard,
        on_delete=models.PROTECT,
        related_name="estimates",
    )

    public_token = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
    )

    subtotal = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )

    discount_total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )

    tax_total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )

    grand_total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )

    valid_until = models.DateField(
        null=True,
        blank=True,
    )

    terms_text = models.TextField(
        blank=True,
        default="",
    )

    superseded = models.BooleanField(
        default=False,
    )

    pdf_file = models.FileField(
        upload_to="estimates/pdfs/",
        null=True,
        blank=True,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_estimates",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["job_card", "version"],
                name="unique_estimate_version_per_job_card",
            ),
        ]


    
    def save(self, *args, **kwargs):
        if self.pk:
            original = Estimate.objects.filter(pk=self.pk).first()

            if original:
                protected_fields = [
                    "estimate_number",
                    "job_card_id",
                    "public_token",
                    "subtotal",
                    "discount_total",
                    "tax_total",
                    "grand_total",
                    "created_by_id",
                    "created_at",
                ]

                for field in protected_fields:
                    if getattr(self, field) != getattr(original, field):
                        raise ValidationError(
                            f"Estimate field '{field}' cannot be modified."
                        )

                allowed_transitions = {
                    self.Status.DRAFT: [
                        self.Status.SENT,
                        self.Status.SUPERSEDED,
                    ],
                    self.Status.SENT: [
                        self.Status.APPROVED,
                        self.Status.DECLINED,
                        self.Status.SUPERSEDED,
                    ],
                    self.Status.APPROVED: [
                        self.Status.SUPERSEDED,
                    ],
                    self.Status.DECLINED: [
                        self.Status.SUPERSEDED,
                    ],
                    self.Status.SUPERSEDED: [],
                }

                if self.status != original.status:
                    allowed = allowed_transitions.get(
                        original.status, []
                    )

                    if self.status not in allowed:
                        raise ValidationError(
                            "Invalid estimate status transition."
                        )

        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError(
            "Estimates cannot be deleted."
        )


    def get_revised_totals(self):
        """
        Calculate estimate totals excluding customer-declined items.
        Original estimate financial fields remain unchanged.
        """
        totals = {
            "subtotal": Decimal("0.00"),
            "discount_total": Decimal("0.00"),
            "tax_total": Decimal("0.00"),
            "grand_total": Decimal("0.00"),
        }

        for item in self.items.all():
            is_declined = any(
                decision.decision == "DECLINED"
                for decision in item.decision_logs.all()
            )

            if is_declined:
                continue

            totals["subtotal"] += item.quantity * item.unit_price
            totals["discount_total"] += item.discount_amount
            totals["tax_total"] += item.tax_amount
            totals["grand_total"] += item.line_total

        return totals

    def __str__(self):
        return self.estimate_number


class EstimateComplaint(models.Model):
    estimate = models.ForeignKey(
        Estimate,
        on_delete=models.CASCADE,
        related_name="complaints",
    )

    job_complaint = models.ForeignKey(
        JobComplaint,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="estimate_snapshots",
    )

    complaint_name = models.CharField(
        max_length=200,
    )

    malayalam_name = models.CharField(
        max_length=200,
        blank=True,
    )

    is_custom = models.BooleanField(
        default=False,
    )

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.estimate.estimate_number} - {self.complaint_name}"

class EstimateItem(models.Model):

    class ItemType(models.TextChoices):
        WORK = "WORK", "Work"
        PART = "PART", "Part"

    estimate = models.ForeignKey(
        Estimate,
        on_delete=models.CASCADE,
        related_name="items",
    )

    job_work_item = models.ForeignKey(
        JobWorkItem,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="estimate_items",
    )

    job_part_item = models.ForeignKey(
        JobPartItem,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="estimate_items",
    )

    item_type = models.CharField(
        max_length=10,
        choices=ItemType.choices,
    )

    description = models.CharField(max_length=255)

    quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    discount_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
    )

    tax_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
    )

    tax_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
    )

    line_total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def save(self, *args, **kwargs):
        if self.pk and EstimateItem.objects.filter(pk=self.pk).exists():
            raise ValidationError(
                "Estimate items cannot be modified."
            )

        super().save(*args, **kwargs)


    def delete(self, *args, **kwargs):
        raise ValidationError(
            "Estimate items cannot be deleted."
        )

    def __str__(self):
        return f"{self.estimate.estimate_number} - {self.description}"


class EstimateDecisionLogQuerySet(models.QuerySet):

    def update(self, **kwargs):
        raise ValidationError(
            "Estimate decision logs cannot be modified."
        )

    def delete(self):
        raise ValidationError(
            "Estimate decision logs cannot be deleted."
        )


class EstimateDecisionLog(models.Model):

    objects = EstimateDecisionLogQuerySet.as_manager()

    class Decision(models.TextChoices):
        APPROVED = "APPROVED", "Approved"
        DECLINED = "DECLINED", "Declined"

    estimate = models.OneToOneField(
        Estimate,
        on_delete=models.PROTECT,
        related_name="customer_decision",
    )

    decision = models.CharField(
        max_length=20,
        choices=Decision.choices,
    )

    notes = models.TextField(blank=True)

    recorded_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ["recorded_at"]

    def save(self, *args, **kwargs):
        self.full_clean()

        if self.pk and type(self).objects.filter(pk=self.pk).exists():
            raise ValidationError(
                "Estimate decision logs cannot be modified."
            )

        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError(
            "Estimate decision logs cannot be deleted."
        )

    def __str__(self):
        return f"{self.estimate.estimate_number} - {self.decision}"
class EstimateItemDecisionLogQuerySet(models.QuerySet):

    def update(self, **kwargs):
        raise ValidationError(
            "Estimate item decision logs cannot be modified."
        )

    def delete(self):
        raise ValidationError(
            "Estimate item decision logs cannot be deleted."
        )


class EstimateItemDecisionLog(models.Model):

    objects = EstimateItemDecisionLogQuerySet.as_manager()

    class Decision(models.TextChoices):
        APPROVED = "APPROVED", "Approved"
        DECLINED = "DECLINED", "Declined"

    estimate_item = models.ForeignKey(
        EstimateItem,
        on_delete=models.PROTECT,
        related_name="decision_logs",
    )

    decision = models.CharField(
        max_length=20,
        choices=Decision.choices,
    )

    customer_name = models.CharField(
        max_length=150,
    )

    notes = models.TextField(blank=True)

    customer_ip = models.GenericIPAddressField(
        null=True,
        blank=True,
    )

    recorded_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ["recorded_at"]

    def save(self, *args, **kwargs):
        self.full_clean()

        if self.pk and type(self).objects.filter(pk=self.pk).exists():
            raise ValidationError(
                "Estimate item decision logs cannot be modified."
            )

        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError(
            "Estimate item decision logs cannot be deleted."
        )

    def __str__(self):
        return (
            f"{self.estimate_item.estimate.estimate_number} - "
            f"{self.estimate_item.description} - {self.decision}"
        )
    

class EstimateAdvisedItem(models.Model):
    class ItemType(models.TextChoices):
        WORK = "WORK", "Work"
        PART = "PART", "Part"

    estimate = models.ForeignKey(
        Estimate,
        on_delete=models.CASCADE,
        related_name="advised_items",
    )
    item_type = models.CharField(max_length=10, choices=ItemType.choices)
    description = models.CharField(max_length=255)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    consent_status = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.estimate.estimate_number} - {self.description} ({self.consent_status})"


class EstimateCallbackRequest(models.Model):
    estimate = models.ForeignKey(
        Estimate,
        on_delete=models.CASCADE,
        related_name="callback_requests",
    )
    customer_name = models.CharField(max_length=150, blank=True, default="")
    phone = models.CharField(max_length=20, blank=True, default="")
    notes = models.TextField(blank=True, default="")
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    requested_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-requested_at"]

    def __str__(self):
        return f"Callback for {self.estimate.estimate_number}"



class FinalBill(models.Model):

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        SENT = "SENT", "Sent to Customer"

    bill_number = models.CharField(
        max_length=40,
        unique=True,
    )

    job_card = models.OneToOneField(
        JobCard,
        on_delete=models.PROTECT,
        related_name="final_bill",
    )

    estimate = models.ForeignKey(
        Estimate,
        on_delete=models.PROTECT,
        related_name="final_bills",
    )

    public_token = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
    )

    subtotal = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )

    discount_total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )

    tax_total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )

    grand_total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )

    terms_text = models.TextField(blank=True, default="")

    pdf_file = models.FileField(
        upload_to="final-bills/pdfs/",
        null=True,
        blank=True,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_final_bills",
    )

    sent_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if self.pk:
            existing = type(self).objects.get(pk=self.pk)

            protected_fields = [
                "bill_number",
                "job_card_id",
                "estimate_id",
                "public_token",
                "subtotal",
                "discount_total",
                "tax_total",
                "grand_total",
                "created_by_id",
                "created_at",
            ]

            for field in protected_fields:
                if getattr(existing, field) != getattr(self, field):
                    raise ValidationError(
                        f"Final bill field '{field}' cannot be modified."
                    )

            allowed_transitions = {
                self.Status.DRAFT: [self.Status.SENT],
                self.Status.SENT: [],
            }

            if (
                existing.status != self.status
                and self.status not in allowed_transitions[existing.status]
            ):
                raise ValidationError(
                    "Invalid final bill status transition."
                )

        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError(
            "Final bills cannot be deleted."
        )

    def __str__(self):
        return self.bill_number


class FinalBillItem(models.Model):

    class ItemType(models.TextChoices):
        WORK = "WORK", "Work"
        PART = "PART", "Part"

    final_bill = models.ForeignKey(
        FinalBill,
        on_delete=models.CASCADE,
        related_name="items",
    )

    estimate_item = models.ForeignKey(
        EstimateItem,
        on_delete=models.PROTECT,
        related_name="final_bill_items",
    )

    job_work_item = models.ForeignKey(
        JobWorkItem,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="final_bill_items",
    )

    job_part_item = models.ForeignKey(
        JobPartItem,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="final_bill_items",
    )

    item_type = models.CharField(
        max_length=10,
        choices=ItemType.choices,
    )

    description = models.CharField(max_length=255)

    quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    discount_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
    )

    tax_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
    )

    tax_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
    )

    line_total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["final_bill", "estimate_item"],
                name="unique_estimate_item_per_final_bill",
            )
        ]

    def save(self, *args, **kwargs):
        if self.pk and type(self).objects.filter(pk=self.pk).exists():
            raise ValidationError(
                "Final bill items cannot be modified."
            )

        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError(
            "Final bill items cannot be deleted."
        )

    def __str__(self):
        return (
            f"{self.final_bill.bill_number} - "
            f"{self.description}"
        )
