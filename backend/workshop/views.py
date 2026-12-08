
from rest_framework import generics,permissions
from rest_framework.permissions import IsAuthenticated,AllowAny
from accounts.permissions import IsAdmin, IsAdminOrAdvisor
from .audit import record_audit_log
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from decimal import Decimal, ROUND_DOWN, ROUND_HALF_UP
from django.db import transaction
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError, PermissionDenied
from django.shortcuts import get_object_or_404
from rest_framework import status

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
    JobComplaint,

    JobPhoto,
    ServiceItemPrice,
    JobWorkItem,
    JobPartItem,
    ConsentLog,
    Estimate,
    EstimateComplaint,

    EstimateItem,
    EstimateDecisionLog,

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
    JobWorkItemSerializer,
    JobPartItemSerializer,
    ConsentDecisionSerializer,
    EstimateSerializer,
    PublicEstimateSerializer,
)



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
    permission_classes = [permissions.IsAuthenticated, IsAdminOrAdvisor]

    def get_queryset(self):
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
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    def get_queryset(self):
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

        if (
            not user.is_superuser
            and user.role not in ["ADMIN", "ADVISOR"]
        ):
            raise PermissionDenied("Admin or Advisor access required.")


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

        if (
            not user.is_superuser
            and user.role not in ["ADMIN", "ADVISOR"]
        ):
            raise PermissionDenied("Admin or Advisor access required.")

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
def validate_worksheet_job_card(job_card):
    allowed_statuses = [
        JobCard.Status.RECEIVED,
        JobCard.Status.WORKSHEET,
    ]

    if job_card.status not in allowed_statuses:
        raise ValidationError(
            "Work items cannot be added to a completed or cancelled job card."
        )

def validate_item_discount(user, line_subtotal, discount_amount):
    line_subtotal = Decimal(str(line_subtotal))
    discount_amount = Decimal(str(discount_amount))

    if discount_amount > line_subtotal:
        raise ValidationError({
            "discount_amount": "Discount cannot exceed the item subtotal."
        })

    # Admins and superusers have full discount authority.
    if user.is_superuser or user.role == "ADMIN":
        return

    discount_limit = Decimal(str(user.max_discount_percentage))

    maximum_discount = (
        line_subtotal * discount_limit / Decimal("100")
    ).quantize(Decimal("0.01"), rounding=ROUND_DOWN)

    if discount_amount > maximum_discount:
        raise ValidationError({
            "discount_amount": (
                f"Your maximum permitted discount is "
                f"{maximum_discount} ({discount_limit}%)."
            )
        })

    
class JobWorkItemListCreateView(generics.ListCreateAPIView):

    serializer_class = JobWorkItemSerializer
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    def get_job_card(self):
        return get_object_or_404(
            JobCard,
            pk=self.kwargs["job_card_id"],
        )

    def get_queryset(self):
        return JobWorkItem.objects.filter(
            job_card=self.get_job_card()
        ).select_related(
            "job_card",
            "service_item",
        ).order_by("created_at")

    def perform_create(self, serializer):

        with transaction.atomic():

            job_card = get_object_or_404(
                JobCard.objects.select_for_update(),
                pk=self.kwargs["job_card_id"],
            )
            

            validate_worksheet_job_card(job_card)

            service_item = serializer.validated_data["service_item"]
            quantity = serializer.validated_data["quantity"]

            discount_amount = serializer.validated_data.get(
                "discount_amount",
                Decimal("0.00"),
            )

            vehicle_segment = (
                job_card.vehicle.vehicle_model.vehicle_segment
            )

            try:
                price = ServiceItemPrice.objects.get(
                    service_item=service_item,
                    vehicle_segment=vehicle_segment,
                )
            except ServiceItemPrice.DoesNotExist:
                raise ValidationError({
                    "service_item": (
                        "No labour price is configured for this vehicle segment."
                    )
                })

            labour_rate = price.labour_rate

            line_subtotal = quantity * labour_rate

            validate_item_discount(
                self.request.user,
                line_subtotal,
                discount_amount,
            )

            serializer.save(
                job_card=job_card,
                labour_rate=labour_rate,
                tax_percentage=service_item.tax_percentage,
            )


class JobPartItemListCreateView(generics.ListCreateAPIView):

    serializer_class = JobPartItemSerializer
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    def get_job_card(self):
        return get_object_or_404(
            JobCard,
            pk=self.kwargs["job_card_id"],
        )

    def get_queryset(self):
        return JobPartItem.objects.filter(
            job_card=self.get_job_card()
        ).select_related(
            "job_card",
            "part",
        ).order_by("created_at")

    def perform_create(self, serializer):

        with transaction.atomic():

            job_card = get_object_or_404(
                JobCard.objects.select_for_update(),
                pk=self.kwargs["job_card_id"],
            )

            validate_worksheet_job_card(job_card)

            part = serializer.validated_data["part"]
            quantity = serializer.validated_data["quantity"]

            discount_amount = serializer.validated_data.get(
                "discount_amount",
                Decimal("0.00"),
            )

            unit_price = part.selling_price

            line_subtotal = quantity * unit_price

            validate_item_discount(
                self.request.user,
                line_subtotal,
                discount_amount,
            )

            serializer.save(
                job_card=job_card,
                unit_price=unit_price,
                tax_percentage=part.tax_rate,
            )


class JobItemConsentView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    def post(self, request, job_card_id, item_type, item_id):
        serializer = ConsentDecisionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        decision = serializer.validated_data["decision"]
        notes = serializer.validated_data.get("notes", "")

        if item_type not in ["work", "part"]:
            raise ValidationError({
                "item_type": "Invalid item type."
            })

        with transaction.atomic():
            job_card = get_object_or_404(
                JobCard.objects.select_for_update(),
                pk=job_card_id,
            )

            validate_worksheet_job_card(job_card)

            if item_type == "work":
                item = get_object_or_404(
                    JobWorkItem.objects.select_for_update(),
                    pk=item_id,
                    job_card=job_card,
                )
                unit_price = item.labour_rate
                log_item_type = ConsentLog.ItemType.WORK

            else:
                item = get_object_or_404(
                    JobPartItem.objects.select_for_update(),
                    pk=item_id,
                    job_card=job_card,
                )
                unit_price = item.unit_price
                log_item_type = ConsentLog.ItemType.PART

            if item.consent_status != "PENDING":
                raise ValidationError({
                    "consent": "Only pending items can receive a consent decision."
                })

            ConsentLog.objects.create(
                job_card=job_card,
                work_item=item if item_type == "work" else None,
                part_item=item if item_type == "part" else None,
                item_type=log_item_type,
                decision=decision,
                quantity=item.quantity,
                unit_price=unit_price,
                discount_amount=item.discount_amount,
                notes=notes,
                recorded_by=request.user,
            )

            item.consent_status = decision
            item.save(update_fields=["consent_status", "updated_at"])

        return Response({
            "message": "Consent decision recorded successfully.",
            "item_type": item_type,
            "item_id": item.id,
            "consent_status": item.consent_status,
        })



class EstimateGenerateView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    def post(self, request, job_card_id):
        with transaction.atomic():
            job_card = get_object_or_404(
                JobCard.objects.select_for_update(),
                pk=job_card_id,
            )
            if job_card.status not in [
                JobCard.Status.RECEIVED,
                JobCard.Status.WORKSHEET,
            ]:
                raise ValidationError(
                    "An estimate can only be generated for a received or worksheet job card."
                )

            existing_estimate = Estimate.objects.filter(
                job_card=job_card,
            ).exists()

            if existing_estimate:
                raise ValidationError(
                    "An estimate already exists for this job card. "
                    "A new estimate cannot be generated."
                )

            work_items = list(
                JobWorkItem.objects.filter(
                    job_card=job_card,
                    consent_status=JobWorkItem.ConsentStatus.APPROVED,
                ).select_related("service_item")
            )

            part_items = list(
                JobPartItem.objects.filter(
                    job_card=job_card,
                    consent_status=JobPartItem.ConsentStatus.APPROVED,
                ).select_related("part")
            )

            if not work_items and not part_items:
                raise ValidationError(
                    "At least one approved work item or part is required."
                )

            estimate_count = Estimate.objects.filter(
                job_card=job_card
            ).count()

            estimate_number = (
                f"EST-{job_card.job_card_number}-{estimate_count + 1:03d}"
            )

            subtotal = Decimal("0.00")
            discount_total = Decimal("0.00")
            tax_total = Decimal("0.00")

            estimate_item_data = []

            approved_items = [
                (
                    "WORK",
                    item.service_item.name,
                    item.quantity,
                    item.labour_rate,
                    item.discount_amount,
                    item.tax_percentage,
                )
                for item in work_items
            ]

            approved_items += [
                (
                    "PART",
                    item.part.name,
                    item.quantity,
                    item.unit_price,
                    item.discount_amount,
                    item.tax_percentage,
                )
                for item in part_items
            ]

            for (
                item_type,
                description,
                quantity,
                unit_price,
                discount,
                tax_percentage,
            ) in approved_items:

                line_subtotal = (
                    quantity * unit_price
                ).quantize(
                    Decimal("0.01"),
                    rounding=ROUND_HALF_UP,
                )

                discount = Decimal(str(discount))

                if discount < 0 or discount > line_subtotal:
                    raise ValidationError(
                        f"Invalid discount for {description}."
                    )

                taxable_amount = line_subtotal - discount

                tax_amount = (
                    taxable_amount
                    * Decimal(str(tax_percentage))
                    / Decimal("100")
                ).quantize(
                    Decimal("0.01"),
                    rounding=ROUND_HALF_UP,
                )

                line_total = taxable_amount + tax_amount

                estimate_item_data.append({
                    "item_type": item_type,
                    "description": description,
                    "quantity": quantity,
                    "unit_price": unit_price,
                    "discount_amount": discount,
                    "tax_percentage": tax_percentage,
                    "tax_amount": tax_amount,
                    "line_total": line_total,
                })

                subtotal += line_subtotal
                discount_total += discount
                tax_total += tax_amount

            grand_total = (
                subtotal - discount_total + tax_total
            )

            # Create estimate once with final calculated totals.
            estimate = Estimate.objects.create(
                estimate_number=estimate_number,
                job_card=job_card,
                created_by=request.user,
                subtotal=subtotal,
                discount_total=discount_total,
                tax_total=tax_total,
                grand_total=grand_total,
            )

            # Create immutable estimate item snapshots.
            EstimateItem.objects.bulk_create([
                EstimateItem(
                    estimate=estimate,
                    **item_data,
                )
                for item_data in estimate_item_data
            ])

            # Create immutable complaint snapshots for this estimate.
            EstimateComplaint.objects.bulk_create([
                EstimateComplaint(
                    estimate=estimate,
                    job_complaint=complaint,
                    complaint_name=complaint.complaint_name,
                    malayalam_name=complaint.malayalam_name,
                    is_custom=complaint.is_custom,
                )
                for complaint in JobComplaint.objects.filter(
                    job_card=job_card
                ).order_by("created_at", "id")
            ])

        return Response(
            EstimateSerializer(estimate).data,
            status=status.HTTP_201_CREATED,
        )


class EstimateListView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    def get(self, request):
        estimates = (
            Estimate.objects
            .select_related("job_card")
            .prefetch_related("items")
            .order_by("-created_at")
        )

        serializer = EstimateSerializer(estimates, many=True)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK,
        )

class EstimateSendView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    def post(self, request, estimate_id):
        with transaction.atomic():
            estimate = get_object_or_404(
                Estimate.objects.select_for_update(),
                pk=estimate_id,
            )

            if estimate.status != Estimate.Status.DRAFT:
                raise ValidationError(
                    "Only draft estimates can be sent."
                )

            estimate.status = Estimate.Status.SENT
            estimate.save(update_fields=["status", "updated_at"])

        return Response(
            EstimateSerializer(estimate).data,
            status=status.HTTP_200_OK,
        )

class PublicEstimateDetailView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get_estimate(self, public_token, lock=False):
        queryset = Estimate.objects.prefetch_related("items")

        if lock:
            queryset = Estimate.objects.select_for_update()

        return get_object_or_404(
            queryset,
            public_token=public_token,
        )

    def get(self, request, public_token):
        estimate = self.get_estimate(public_token)

        if estimate.status == Estimate.Status.DRAFT:
            raise ValidationError(
                "This estimate has not been sent to the customer."
            )

        return Response(
            PublicEstimateSerializer(estimate).data,
            status=status.HTTP_200_OK,
        )

    
    def post(self, request, public_token):
        decision = request.data.get("decision")
        notes = request.data.get("notes", "")

        if decision not in [
            Estimate.Status.APPROVED,
            Estimate.Status.DECLINED,
        ]:
            raise ValidationError(
                "Decision must be APPROVED or DECLINED."
            )

        if not isinstance(notes, str):
            raise ValidationError("Notes must be text.")

        with transaction.atomic():
            estimate = self.get_estimate(
                public_token,
                lock=True,
            )

            if estimate.status != Estimate.Status.SENT:
                raise ValidationError(
                    "Only sent estimates can be approved or declined."
                )

            EstimateDecisionLog.objects.create(
                estimate=estimate,
                decision=decision,
                notes=notes,
            )

            estimate.status = decision
            estimate.save(update_fields=["status", "updated_at"])

        return Response(
            PublicEstimateSerializer(estimate).data,
            status=status.HTTP_200_OK,
        )
