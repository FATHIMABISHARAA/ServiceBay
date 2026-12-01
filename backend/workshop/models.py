from django.db import models

# Create your models here.

from django.core.validators import MinValueValidator, MaxValueValidator
from django.conf import settings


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

