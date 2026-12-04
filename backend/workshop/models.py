from django.db import models

# Create your models here.

from django.core.validators import MinValueValidator, MaxValueValidator
from django.conf import settings
import uuid
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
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

    name = models.CharField(
        max_length=200,
    )

    phone = models.CharField(
        max_length=20,
        db_index=True,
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
                fields=["service_item", "part"],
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
        unique=True,
    )

    description = models.TextField(
        blank=True,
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
        ordering = ["service_package__name", "service_item__name"]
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
        ordering = ["category__sort_order", "name"]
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


class JobCard(models.Model):

    class Status(models.TextChoices):
        RECEIVED = "RECEIVED", "Received"
        WORKSHEET = "WORKSHEET", "Worksheet"
        ESTIMATE = "ESTIMATE", "Estimate"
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

    advisor_notes = models.TextField(
        blank=True,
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
            date_part = timezone.localdate().strftime("%Y%m%d")
            unique_part = uuid.uuid4().hex[:8].upper()

            self.job_card_number = (
                f"JC-{date_part}-{unique_part}"
            )

        super().save(*args, **kwargs)

    def __str__(self):
        return self.job_card_number
    
class JobPhoto(models.Model):

    class PhotoType(models.TextChoices):
        FRONT = "FRONT", "Front"
        REAR = "REAR", "Rear"
        LEFT = "LEFT", "Left Side"
        RIGHT = "RIGHT", "Right Side"
        DAMAGE = "DAMAGE", "Damage"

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