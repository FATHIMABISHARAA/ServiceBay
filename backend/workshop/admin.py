
from django.contrib import admin

from .models import (
    AuditLog,
    WorkshopSettings,
    Customer,
    ComplaintCategory,
    ComplaintItem,
    ComplaintServiceMap,
    ServicePartKit,
    ServicePackage,
    ServicePackageItem,
    Customer,
    Vehicle,
)

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "actor",
        "action",
        "target_type",
        "target_id",
        "created_at",
    ]

    list_filter = [
        "action",
        "created_at",
    ]

    search_fields = [
        "actor__username",
        "description",
        "target_type",
        "target_id",
    ]

    readonly_fields = [
        "actor",
        "action",
        "target_type",
        "target_id",
        "description",
        "metadata",
        "created_at",
    ]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


admin.site.register(WorkshopSettings)


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):

    list_display = [
        "id",
        "name",
        "phone",
        "email",
        "created_at",
    ]

    search_fields = [
        "name",
        "phone",
        "email",
    ]

    readonly_fields = [
        "created_at",
        "updated_at",
    ]

@admin.register(ComplaintCategory)
class ComplaintCategoryAdmin(admin.ModelAdmin):

    list_display = [
        "id",
        "name",
        "sort_order",
        "is_active",
    ]

    search_fields = [
        "name",
    ]

    list_filter = [
        "is_active",
    ]


@admin.register(ComplaintItem)
class ComplaintItemAdmin(admin.ModelAdmin):

    list_display = [
        "id",
        "name",
        "category",
        "malayalam_name",
        "is_active",
    ]

    search_fields = [
        "name",
        "malayalam_name",
    ]

    list_filter = [
        "category",
        "is_active",
    ]


@admin.register(ComplaintServiceMap)
class ComplaintServiceMapAdmin(admin.ModelAdmin):

    list_display = [
        "id",
        "complaint_item",
        "service_item",
        "mapping_type",
        "is_active",
    ]

    search_fields = [
        "complaint_item__name",
        "service_item__name",
    ]

    list_filter = [
        "mapping_type",
        "is_active",
    ]

@admin.register(ServicePartKit)
class ServicePartKitAdmin(admin.ModelAdmin):
    list_display = (
        "service_item",
        "part",
        "quantity",
        "is_optional",
        "is_active",
        "is_deleted",
    )

    list_filter = (
        "is_optional",
        "is_active",
        "is_deleted",
    )

    search_fields = (
        "service_item__name",
        "part__name",
        "part__code",
    )

@admin.register(ServicePackage)
class ServicePackageAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "is_active",
        "is_deleted",
        "created_at",
    )
    list_filter = (
        "is_active",
        "is_deleted",
    )
    search_fields = ("name",)


@admin.register(ServicePackageItem)
class ServicePackageItemAdmin(admin.ModelAdmin):
    list_display = (
        "service_package",
        "service_item",
        "quantity",
        "is_active",
        "is_deleted",
    )
    list_filter = (
        "is_active",
        "is_deleted",
    )
    search_fields = (
        "service_package__name",
        "service_item__name",
    )

@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = (
        "registration_number",
        "customer",
        "vehicle_model",
        "is_active",
        "is_deleted",
    )

    list_filter = (
        "is_active",
        "is_deleted",
    )

    search_fields = (
        "registration_number",
        "customer__name",
        "customer__phone",
        "vehicle_model__name",
    )