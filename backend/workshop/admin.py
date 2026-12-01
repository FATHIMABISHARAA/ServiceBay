
from django.contrib import admin

from .models import AuditLog, WorkshopSettings,Customer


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