
from rest_framework import generics,permissions
from rest_framework.permissions import IsAuthenticated
from accounts.permissions import IsAdmin, IsAdminOrAdvisor
from .models import (
    WorkshopSettings,
    AuditLog,
    Customer,
    ServiceCategory,
    ServiceItem,
    Part,
    VehicleMake,
    VehicleModel,
    ComplaintCategory,
    ComplaintItem,
    ComplaintServiceMap,
    ServicePartKit,
    ServicePackage,
    ServicePackageItem,
    Vehicle,
    JobCard,
    JobPhoto,

)
from .serializers import (
    WorkshopSettingsSerializer,
    AuditLogSerializer,
    CustomerSerializer,
    ServiceCategorySerializer,
    ServiceItemSerializer,
    PartSerializer,
    VehicleMakeSerializer,
    VehicleModelSerializer,
    ComplaintCategorySerializer,
    ComplaintItemSerializer,
    ComplaintServiceMapSerializer,
    ServicePartKitSerializer,
    ServicePackageSerializer,
    ServicePackageItemSerializer,
    VehicleSerializer,
    JobCardSerializer,
    JobPhotoSerializer,
)
from .audit import record_audit_log
from rest_framework.exceptions import ValidationError,PermissionDenied
from django.shortcuts import get_object_or_404
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser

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

    queryset = Customer.objects.filter(
        is_deleted=False
    ).order_by("-created_at")

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class CustomerDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = CustomerSerializer
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    queryset = Customer.objects.filter(
        is_deleted=False
    )

class CustomerDeleteView(generics.DestroyAPIView):
    serializer_class = CustomerSerializer
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    queryset = Customer.objects.filter(
        is_deleted=False
    )

    def perform_destroy(self, instance):
        instance.is_deleted = True
        instance.is_active = False
        instance.save(update_fields=["is_deleted", "is_active", "updated_at"])
class VehicleListCreateView(generics.ListCreateAPIView):
    serializer_class = VehicleSerializer
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    queryset = Vehicle.objects.filter(
        is_deleted=False
    ).select_related(
        "customer",
        "vehicle_model",
        "vehicle_model__make",
    ).order_by("registration_number")

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class VehicleDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = VehicleSerializer
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    queryset = Vehicle.objects.filter(
        is_deleted=False
    ).select_related(
        "customer",
        "vehicle_model",
        "vehicle_model__make",
    )


class VehicleDeleteView(generics.DestroyAPIView):
    serializer_class = VehicleSerializer
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    queryset = Vehicle.objects.filter(
        is_deleted=False
    )

    def perform_destroy(self, instance):
        instance.is_deleted = True
        instance.is_active = False
        instance.save(
            update_fields=["is_deleted", "is_active", "updated_at"]
        )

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
        if (
            not self.request.user.is_superuser
            and self.request.user.role != "ADMIN"
        ):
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

class PartListCreateView(generics.ListCreateAPIView):

    serializer_class = PartSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if not user.is_superuser and user.role != "ADMIN":
            raise PermissionDenied("Admin access required.")

        return Part.objects.filter(
            is_deleted=False
        ).order_by("name")

    def perform_create(self, serializer):
        if (
            not self.request.user.is_superuser
            and self.request.user.role != "ADMIN"
        ):
            raise PermissionDenied("Admin access required.")

        serializer.save(created_by=self.request.user)


class PartDetailView(generics.RetrieveUpdateAPIView):

    serializer_class = PartSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if (
            not self.request.user.is_superuser
            and self.request.user.role != "ADMIN"
        ):
            raise PermissionDenied("Admin access required.")

        return Part.objects.filter(is_deleted=False)


class PartDeleteView(generics.DestroyAPIView):

    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if (
            not self.request.user.is_superuser
            and self.request.user.role != "ADMIN"
        ):
            raise PermissionDenied("Admin access required.")

        return Part.objects.filter(is_deleted=False)

    def perform_destroy(self, instance):
        instance.is_deleted = True
        instance.is_active = False

        instance.save(
            update_fields=[
                "is_deleted",
                "is_active",
                "updated_at",
            ]
        )

class VehicleMakeListCreateView(generics.ListCreateAPIView):

    serializer_class = VehicleMakeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if not user.is_superuser and user.role != "ADMIN":
            raise PermissionDenied("Admin access required.")

        return VehicleMake.objects.filter(
            is_deleted=False
        ).order_by("name")

    def perform_create(self, serializer):
        if (
            not self.request.user.is_superuser
            and self.request.user.role != "ADMIN"
        ):
            raise PermissionDenied("Admin access required.")

        serializer.save(created_by=self.request.user)


class VehicleMakeDetailView(generics.RetrieveUpdateAPIView):

    serializer_class = VehicleMakeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if not user.is_superuser and user.role != "ADMIN":
            raise PermissionDenied("Admin access required.")

        return VehicleMake.objects.filter(is_deleted=False)


class VehicleMakeDeleteView(generics.DestroyAPIView):

    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if not user.is_superuser and user.role != "ADMIN":
            raise PermissionDenied("Admin access required.")

        return VehicleMake.objects.filter(is_deleted=False)

    def perform_destroy(self, instance):
        instance.is_deleted = True
        instance.is_active = False

        instance.save(
            update_fields=[
                "is_deleted",
                "is_active",
                "updated_at",
            ]
        )
class VehicleModelListCreateView(generics.ListCreateAPIView):

    serializer_class = VehicleModelSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if not user.is_superuser and user.role != "ADMIN":
            raise PermissionDenied("Admin access required.")

        return VehicleModel.objects.filter(
            is_deleted=False
        ).select_related(
            "make"
        ).order_by("make__name", "name")

    def perform_create(self, serializer):
        if (
            not self.request.user.is_superuser
            and self.request.user.role != "ADMIN"
        ):
            raise PermissionDenied("Admin access required.")

        serializer.save(created_by=self.request.user)


class VehicleModelDetailView(generics.RetrieveUpdateAPIView):

    serializer_class = VehicleModelSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if not user.is_superuser and user.role != "ADMIN":
            raise PermissionDenied("Admin access required.")

        return VehicleModel.objects.filter(
            is_deleted=False
        ).select_related("make")


class VehicleModelDeleteView(generics.DestroyAPIView):

    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if not user.is_superuser and user.role != "ADMIN":
            raise PermissionDenied("Admin access required.")

        return VehicleModel.objects.filter(is_deleted=False)

    def perform_destroy(self, instance):
        instance.is_deleted = True
        instance.is_active = False

        instance.save(
            update_fields=[
                "is_deleted",
                "is_active",
                "updated_at",
            ]
        )

class ComplaintCategoryListCreateView(generics.ListCreateAPIView):

    serializer_class = ComplaintCategorySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if not user.is_superuser and user.role != "ADMIN":
            raise PermissionDenied("Admin access required.")

        return ComplaintCategory.objects.filter(
            is_deleted=False
        ).order_by("sort_order", "name")

    def perform_create(self, serializer):
        if (
            not self.request.user.is_superuser
            and self.request.user.role != "ADMIN"
        ):
            raise PermissionDenied("Admin access required.")

        serializer.save(created_by=self.request.user)


class ComplaintCategoryDetailView(generics.RetrieveUpdateAPIView):

    serializer_class = ComplaintCategorySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if not user.is_superuser and user.role != "ADMIN":
            raise PermissionDenied("Admin access required.")

        return ComplaintCategory.objects.filter(is_deleted=False)


class ComplaintCategoryDeleteView(generics.DestroyAPIView):

    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if not user.is_superuser and user.role != "ADMIN":
            raise PermissionDenied("Admin access required.")

        return ComplaintCategory.objects.filter(is_deleted=False)

    def perform_destroy(self, instance):
        instance.is_deleted = True
        instance.is_active = False

        instance.save(
            update_fields=[
                "is_deleted",
                "is_active",
                "updated_at",
            ]
        )

class ComplaintItemListCreateView(generics.ListCreateAPIView):

    serializer_class = ComplaintItemSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if not user.is_superuser and user.role != "ADMIN":
            raise PermissionDenied("Admin access required.")

        return ComplaintItem.objects.filter(
            is_deleted=False
        ).select_related(
            "category"
        ).order_by("category__sort_order", "name")

    def perform_create(self, serializer):
        if (
            not self.request.user.is_superuser
            and self.request.user.role != "ADMIN"
        ):
            raise PermissionDenied("Admin access required.")

        serializer.save(created_by=self.request.user)


class ComplaintItemDetailView(generics.RetrieveUpdateAPIView):

    serializer_class = ComplaintItemSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if not user.is_superuser and user.role != "ADMIN":
            raise PermissionDenied("Admin access required.")

        return ComplaintItem.objects.filter(
            is_deleted=False
        ).select_related("category")


class ComplaintItemDeleteView(generics.DestroyAPIView):

    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if not user.is_superuser and user.role != "ADMIN":
            raise PermissionDenied("Admin access required.")

        return ComplaintItem.objects.filter(is_deleted=False)

    def perform_destroy(self, instance):
        instance.is_deleted = True
        instance.is_active = False

        instance.save(
            update_fields=[
                "is_deleted",
                "is_active",
                "updated_at",
            ]
        )

class ComplaintServiceMapListCreateView(generics.ListCreateAPIView):

    serializer_class = ComplaintServiceMapSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if not user.is_superuser and user.role != "ADMIN":
            raise PermissionDenied("Admin access required.")

        return ComplaintServiceMap.objects.filter(
            is_deleted=False
        ).select_related(
            "complaint_item",
            "service_item",
        ).order_by(
            "complaint_item__name",
            "service_item__name",
        )

    def perform_create(self, serializer):
        if (
            not self.request.user.is_superuser
            and self.request.user.role != "ADMIN"
        ):
            raise PermissionDenied("Admin access required.")

        serializer.save(created_by=self.request.user)


class ComplaintServiceMapDetailView(generics.RetrieveUpdateAPIView):

    serializer_class = ComplaintServiceMapSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if not user.is_superuser and user.role != "ADMIN":
            raise PermissionDenied("Admin access required.")

        return ComplaintServiceMap.objects.filter(
            is_deleted=False
        ).select_related(
            "complaint_item",
            "service_item",
        )


class ComplaintServiceMapDeleteView(generics.DestroyAPIView):

    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if not user.is_superuser and user.role != "ADMIN":
            raise PermissionDenied("Admin access required.")

        return ComplaintServiceMap.objects.filter(is_deleted=False)

    def perform_destroy(self, instance):
        instance.is_deleted = True
        instance.is_active = False

        instance.save(
            update_fields=[
                "is_deleted",
                "is_active",
                "updated_at",
            ]
        )

class ServicePartKitListCreateView(generics.ListCreateAPIView):

    serializer_class = ServicePartKitSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        if (
            not self.request.user.is_superuser
            and self.request.user.role != "ADMIN"
        ):
            raise PermissionDenied(
                "Only administrators can manage service part kits."
            )

        return ServicePartKit.objects.filter(
            is_deleted=False
        ).select_related(
            "service_item",
            "part",
        )

    def perform_create(self, serializer):

        if (
            not self.request.user.is_superuser
            and self.request.user.role != "ADMIN"
        ):
            raise PermissionDenied(
                "Only administrators can manage service part kits."
            )

        serializer.save(created_by=self.request.user)


class ServicePartKitDetailView(generics.RetrieveUpdateAPIView):

    serializer_class = ServicePartKitSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        if (
            not self.request.user.is_superuser
            and self.request.user.role != "ADMIN"
        ):
            raise PermissionDenied(
                "Only administrators can manage service part kits."
            )

        return ServicePartKit.objects.filter(
            is_deleted=False
        ).select_related(
            "service_item",
            "part",
        )


class ServicePartKitDeleteView(generics.DestroyAPIView):

    serializer_class = ServicePartKitSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        if (
            not self.request.user.is_superuser
            and self.request.user.role != "ADMIN"
        ):
            raise PermissionDenied(
                "Only administrators can manage service part kits."
            )

        return ServicePartKit.objects.filter(
            is_deleted=False
        )

    def perform_destroy(self, instance):

        instance.is_deleted = True
        instance.is_active = False

        instance.save(
            update_fields=[
                "is_deleted",
                "is_active",
                "updated_at",
            ]
        )

class ServicePackageListCreateView(generics.ListCreateAPIView):

    serializer_class = ServicePackageSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if (
            not self.request.user.is_superuser
            and self.request.user.role != "ADMIN"
        ):
            raise PermissionDenied(
                "Only administrators can manage service packages."
            )

        return ServicePackage.objects.filter(
            is_deleted=False
        ).order_by("name")

    def perform_create(self, serializer):
        if (
            not self.request.user.is_superuser
            and self.request.user.role != "ADMIN"
        ):
            raise PermissionDenied(
                "Only administrators can manage service packages."
            )

        serializer.save(created_by=self.request.user)


class ServicePackageDetailView(generics.RetrieveUpdateAPIView):

    serializer_class = ServicePackageSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if (
            not self.request.user.is_superuser
            and self.request.user.role != "ADMIN"
        ):
            raise PermissionDenied(
                "Only administrators can manage service packages."
            )

        return ServicePackage.objects.filter(
            is_deleted=False
        )


class ServicePackageDeleteView(generics.DestroyAPIView):

    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if (
            not self.request.user.is_superuser
            and self.request.user.role != "ADMIN"
        ):
            raise PermissionDenied(
                "Only administrators can manage service packages."
            )

        return ServicePackage.objects.filter(
            is_deleted=False
        )

    def perform_destroy(self, instance):
        instance.is_deleted = True
        instance.is_active = False
        instance.save(
            update_fields=["is_deleted", "is_active", "updated_at"]


        )

class ServicePackageItemListCreateView(generics.ListCreateAPIView):

    serializer_class = ServicePackageItemSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if (
            not self.request.user.is_superuser
            and self.request.user.role != "ADMIN"
        ):
            raise PermissionDenied(
                "Only administrators can manage package items."
            )

        return ServicePackageItem.objects.filter(
            is_deleted=False
        ).select_related(
            "service_package",
            "service_item",
        )

    def perform_create(self, serializer):
        if (
            not self.request.user.is_superuser
            and self.request.user.role != "ADMIN"
        ):
            raise PermissionDenied(
                "Only administrators can manage package items."
            )

        serializer.save(created_by=self.request.user)


class ServicePackageItemDetailView(generics.RetrieveUpdateAPIView):

    serializer_class = ServicePackageItemSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if (
            not self.request.user.is_superuser
            and self.request.user.role != "ADMIN"
        ):
            raise PermissionDenied(
                "Only administrators can manage package items."
            )

        return ServicePackageItem.objects.filter(
            is_deleted=False
        ).select_related(
            "service_package",
            "service_item",
        )


class ServicePackageItemDeleteView(generics.DestroyAPIView):

    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if (
            not self.request.user.is_superuser
            and self.request.user.role != "ADMIN"
        ):
            raise PermissionDenied(
                "Only administrators can manage package items."
            )

        return ServicePackageItem.objects.filter(
            is_deleted=False
        )

    def perform_destroy(self, instance):
        instance.is_deleted = True
        instance.is_active = False
        instance.save(
            update_fields=["is_deleted", "is_active", "updated_at"]
        )


class JobCardListCreateView(generics.ListCreateAPIView):

    serializer_class = JobCardSerializer
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    queryset = JobCard.objects.select_related(
        "customer",
        "vehicle",
        "vehicle__vehicle_model",
        "vehicle__vehicle_model__make",
        "created_by",
    ).order_by("-received_at")

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class JobCardDetailView(generics.RetrieveUpdateAPIView):

    serializer_class = JobCardSerializer
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    queryset = JobCard.objects.select_related(
        "customer",
        "vehicle",
        "vehicle__vehicle_model",
        "vehicle__vehicle_model__make",
        "created_by",
    )
class JobPhotoListCreateView(generics.ListCreateAPIView):

    serializer_class = JobPhotoSerializer
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_job_card(self):
        return get_object_or_404(
            JobCard,
            pk=self.kwargs["job_card_id"],
        )

    def get_queryset(self):
        return JobPhoto.objects.filter(
            job_card=self.get_job_card()
        ).select_related(
            "job_card",
            "uploaded_by",
        )

    def perform_create(self, serializer):
        serializer.save(
            job_card=self.get_job_card(),
            uploaded_by=self.request.user,
        )
