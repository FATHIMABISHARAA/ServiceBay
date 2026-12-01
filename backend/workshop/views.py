
from rest_framework import generics,permissions
from rest_framework.permissions import IsAuthenticated
from accounts.permissions import IsAdmin, IsAdminOrAdvisor
from .models import WorkshopSettings, AuditLog, Customer,ServiceCategory,ServiceItem

from .serializers import WorkshopSettingsSerializer,AuditLogSerializer,CustomerSerializer,ServiceCategorySerializer,ServiceItemSerializer
from .audit import record_audit_log
from rest_framework.exceptions import ValidationError,PermissionDenied


class WorkshopSettingsView(generics.RetrieveUpdateAPIView):
    serializer_class = WorkshopSettingsSerializer
    permission_classes = [IsAuthenticated, IsAdmin]

    def get_object(self):
        settings, created = WorkshopSettings.objects.get_or_create(
            pk=1,
            defaults={
                "workshop_name": "ServiceBay Workshop",
                "financial_year": "2026-2027",
            },
        )
        return settings

    def perform_update(self, serializer):
        settings = serializer.save()

        record_audit_log(
            actor=self.request.user,
            action="WORKSHOP_SETTINGS_UPDATED",
            description="Workshop settings were updated.",
            target_type="WorkshopSettings",
            target_id=settings.id,
            metadata={
                "workshop_name": settings.workshop_name,
                "financial_year": settings.financial_year,
                "tax_percentage": str(settings.tax_percentage),
            },
        )
class AuditLogListView(generics.ListAPIView):
    serializer_class = AuditLogSerializer
    permission_classes = [IsAuthenticated, IsAdmin]

    def get_queryset(self):
        return AuditLog.objects.select_related(
            "actor"
        ).order_by("-created_at")

class CustomerListCreateView(generics.ListCreateAPIView):
    serializer_class = CustomerSerializer
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    queryset = Customer.objects.all().order_by("-created_at")


class CustomerDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = CustomerSerializer
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    queryset = Customer.objects.all()



class ServiceCategoryListCreateView(generics.ListCreateAPIView):

    serializer_class = ServiceCategorySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if not user.is_superuser and user.role != "ADMIN":
            raise PermissionDenied("Admin access required.")

        return ServiceCategory.objects.filter(
            is_deleted=False
        ).order_by("sort_order", "name")

    def perform_create(self, serializer):
        if self.request.user.role != "ADMIN" and not self.request.user.is_superuser:
            raise PermissionDenied("Admin access required.")

        serializer.save(created_by=self.request.user)


class ServiceCategoryDetailView(generics.RetrieveUpdateAPIView):

    serializer_class = ServiceCategorySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if not self.request.user.is_superuser and self.request.user.role != "ADMIN":
            raise PermissionDenied("Admin access required.")

        return ServiceCategory.objects.filter(is_deleted=False)


class ServiceCategoryDeleteView(generics.DestroyAPIView):

    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if not self.request.user.is_superuser and self.request.user.role != "ADMIN":
            raise PermissionDenied("Admin access required.")

        return ServiceCategory.objects.filter(is_deleted=False)

    def perform_destroy(self, instance):
        instance.is_deleted = True
        instance.is_active = False
        instance.save(update_fields=["is_deleted", "is_active", "updated_at"])

class ServiceItemListCreateView(generics.ListCreateAPIView):

    serializer_class = ServiceItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if not user.is_superuser and user.role != "ADMIN":
            raise PermissionDenied("Admin access required.")

        return ServiceItem.objects.filter(
            is_deleted=False
        ).select_related(
            "category"
        ).prefetch_related(
            "vehicle_prices"
        ).order_by("sort_order", "name")

    def perform_create(self, serializer):
        if not self.request.user.is_superuser and self.request.user.role != "ADMIN":
            raise PermissionDenied("Admin access required.")

        serializer.save(created_by=self.request.user)


class ServiceItemDetailView(generics.RetrieveUpdateAPIView):

    serializer_class = ServiceItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if not self.request.user.is_superuser and self.request.user.role != "ADMIN":
            raise PermissionDenied("Admin access required.")

        return ServiceItem.objects.filter(
            is_deleted=False
        ).select_related(
            "category"
        ).prefetch_related(
            "vehicle_prices"
        )


class ServiceItemDeleteView(generics.DestroyAPIView):

    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if not self.request.user.is_superuser and self.request.user.role != "ADMIN":
            raise PermissionDenied("Admin access required.")

        return ServiceItem.objects.filter(is_deleted=False)

    def perform_destroy(self, instance):
        instance.is_deleted = True
        instance.is_active = False
        instance.save(
            update_fields=["is_deleted", "is_active", "updated_at"]
        )
