
from rest_framework import generics,permissions
from rest_framework.permissions import IsAuthenticated,AllowAny
from accounts.permissions import IsAdmin, IsAdminOrAdvisor, IsTechnician
from .audit import record_audit_log
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from decimal import Decimal, ROUND_DOWN, ROUND_HALF_UP
from django.db import transaction
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError, PermissionDenied
from rest_framework.permissions import AllowAny
from django.shortcuts import get_object_or_404
from rest_framework import status
from io import BytesIO
from xml.sax.saxutils import escape
from django.http import FileResponse
from datetime import timedelta
from django.db.models import Max, Prefetch, Q
from django.urls import reverse
from django.utils import timezone
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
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
    EstimateItemDecisionLog,
    ConsentRequest,
    ConsentRequestItem,
    FinalBill,
    FinalBillItem,
    FinancialYearSequence,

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
    FinalBillSerializer,
    PublicFinalBillSerializer,
    TechnicianJobCardSerializer,
    TechnicianFindingSerializer,
)
from .services import (
    attach_service_part_kit,
    calculate_line_amounts,
    maybe_auto_approve_item,
    recalculate_job_card_totals,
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

    def get_queryset(self):
        queryset = super().get_queryset()
        search = self.request.query_params.get("search", "").strip()

        if search:
            queryset = queryset.filter(
                Q(name__icontains=search)
                | Q(phone__icontains=search)
                | Q(whatsapp_number__icontains=search)
                | Q(alternate_phone__icontains=search)
                | Q(code__icontains=search)
            )

        return queryset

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

    def get_queryset(self):
        queryset = super().get_queryset()
        search = self.request.query_params.get("search", "").strip()

        if search:
            normalized_search = (
                search.upper()
                .replace(" ", "")
                .replace("-", "")
            )

            queryset = queryset.filter(
                Q(registration_number__icontains=normalized_search)
                | Q(customer__name__icontains=search)
                | Q(customer__phone__icontains=search)
                | Q(vehicle_model__name__icontains=search)
                | Q(vehicle_model__make__name__icontains=search)
            )

        return queryset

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
            Prefetch(
                "vehicle_prices",
                queryset=ServiceItemPrice.objects.filter(
                    is_deleted=False
                ),
            )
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
            Prefetch(
                "vehicle_prices",
                queryset=ServiceItemPrice.objects.filter(
                    is_deleted=False
                ),
            )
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

        if (
            not user.is_superuser
            and user.role not in ["ADMIN", "ADVISOR"]
        ):
            raise PermissionDenied(
                "Admin or Advisor access required."
            )

        return VehicleModel.objects.filter(
            is_deleted=False,
            is_active=True,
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
        user = self.request.user

        if user.is_superuser or user.role == "ADMIN":
            return ServicePackage.objects.filter(
                is_deleted=False
            ).order_by("name")

        if user.role == "ADVISOR":
            return ServicePackage.objects.filter(
                is_deleted=False,
                is_active=True,
            ).order_by("name")

        raise PermissionDenied(
            "You do not have permission to view service packages."
        )

    def create(self, request, *args, **kwargs):
        user = request.user

        if not user.is_superuser and user.role != "ADMIN":
            raise PermissionDenied(
                "Only administrators can create service packages."
            )

        return super().create(request, *args, **kwargs)

    def perform_create(self, serializer):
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
        user = self.request.user

        queryset = ServicePackageItem.objects.filter(
            is_deleted=False,
            is_active=True,
            service_package__is_deleted=False,
            service_item__is_deleted=False,
        ).select_related(
            "service_package",
            "service_item",
        )

        if user.is_superuser or user.role == "ADMIN":
            return queryset

        if user.role == "ADVISOR":
            return queryset.filter(
                service_package__is_active=True,
                service_item__is_active=True,
            )

        raise PermissionDenied(
            "You do not have permission to view package items."
        )

    def create(self, request, *args, **kwargs):
        user = request.user

        if not user.is_superuser and user.role != "ADMIN":
            raise PermissionDenied(
                "Only administrators can create package items."
            )

        return super().create(request, *args, **kwargs)

    def perform_create(self, serializer):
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
            is_deleted=False,
            service_package__is_deleted=False,
            service_item__is_deleted=False,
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
        serializer.save(
            created_by=self.request.user,
            receiving_completed=False,
        )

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

class CompleteJobCardReceivingView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    def post(self, request, job_card_id):
        with transaction.atomic():
            job_card = get_object_or_404(
                JobCard.objects.select_for_update(),
                pk=job_card_id,
            )

            if job_card.receiving_completed:
                return Response({
                    "message": "Receiving is already complete.",
                    "receiving_completed": True,
                })

            required_photo_types = {
                JobPhoto.PhotoType.FRONT,
                JobPhoto.PhotoType.REAR,
                JobPhoto.PhotoType.LEFT,
                JobPhoto.PhotoType.RIGHT,
            }

            uploaded_photo_types = set(
                job_card.photos
                .exclude(photo="")
                .values_list("photo_type", flat=True)
            )

            missing_photos = sorted(
                required_photo_types - uploaded_photo_types
            )

            errors = {}

            if missing_photos:
                errors["photos"] = [
                    f"Missing required vehicle photos: {', '.join(missing_photos)}."
                ]

            if not job_card.signature:
                errors["signature"] = [
                    "Customer signature is required."
                ]

            if not job_card.complaints.exists():
                errors["complaints"] = [
                    "At least one customer complaint is required."
                ]

            if errors:
                raise ValidationError(errors)

            job_card.receiving_completed = True
            job_card.save(update_fields=["receiving_completed"])

        return Response({
            "message": "Vehicle receiving completed successfully.",
            "receiving_completed": True,
        })
def validate_worksheet_job_card(job_card):
    if not job_card.receiving_completed:
        raise ValidationError(
            "Complete vehicle photos, customer signature, and complaints before starting the worksheet."
        )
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
class TechnicianJobCardListView(generics.ListAPIView):
    """
    Technicians can view open job cards without financial information.
    """
    serializer_class = TechnicianJobCardSerializer
    permission_classes = [IsAuthenticated, IsTechnician]

    def get_queryset(self):
        return (
            JobCard.objects
            .filter(
                status__in=[
                    JobCard.Status.RECEIVED,
                    JobCard.Status.WORKSHEET,
                ]
            )
            .select_related(
                "vehicle",
                "vehicle__vehicle_model",
                "vehicle__vehicle_model__make",
            )
            .prefetch_related(
                "complaints",
                "photos",
                "work_items__service_item__category",
                "work_items__added_by",
                "part_items__part",
            )
            .order_by("-received_at")
        )


class TechnicianRepairStartView(APIView):
    """
    Allows technicians to start only individually approved items
    from the latest active estimate.
    """
    permission_classes = [IsAuthenticated, IsTechnician]

    def post(self, request, job_card_id, item_type, item_id):
        with transaction.atomic():
            job_card = get_object_or_404(
                JobCard.objects.select_for_update(),
                pk=job_card_id,
            )

            if job_card.status in [
                JobCard.Status.COMPLETED,
                JobCard.Status.CANCELLED,
            ]:
                raise ValidationError(
                    "Repair work cannot be started on this job card."
                )

            latest_estimate = (
                Estimate.objects.filter(job_card=job_card)
                .order_by("-version")
                .first()
            )

            if not latest_estimate or latest_estimate.status not in [
                Estimate.Status.SENT,
                Estimate.Status.APPROVED,
            ]:
                raise ValidationError(
                    "A sent or approved latest estimate is required."
                )

            if item_type == "work":
                item = get_object_or_404(
                    JobWorkItem.objects.select_for_update(),
                    pk=item_id,
                    job_card=job_card,
                )

                estimate_item_exists = EstimateItem.objects.filter(
                    estimate=latest_estimate,
                    job_work_item=item,
                    decision_logs__decision="APPROVED",
                ).exists()

            elif item_type == "part":
                item = get_object_or_404(
                    JobPartItem.objects.select_for_update(),
                    pk=item_id,
                    job_card=job_card,
                )

                if not item.is_selected:
                    raise ValidationError(
                        "This part is not selected for the job."
                    )

                estimate_item_exists = EstimateItem.objects.filter(
                    estimate=latest_estimate,
                    job_part_item=item,
                    decision_logs__decision="APPROVED",
                ).exists()

            else:
                raise ValidationError(
                    "Invalid item type. Use 'work' or 'part'."
                )

            if not estimate_item_exists or item.consent_status != "APPROVED":
                raise PermissionDenied(
                    "Customer approval for this item is required."
                )

            if item.repair_status not in [
                item.RepairStatus.NOT_STARTED,
                item.RepairStatus.NEEDS_REWORK,
            ]:
                raise ValidationError(
                    "This item cannot be started in its current repair status."
                )

            item.repair_status = item.RepairStatus.IN_PROGRESS
            item.repair_review_notes = ""
            item.save(
                update_fields=[
                    "repair_status",
                    "repair_review_notes",
                    "updated_at",
                ]
            )

            record_audit_log(
                actor=request.user,
                action=AuditLog.Action.REPAIR_ITEM_STARTED,
                description=f"Technician started {item_type} repair item.",
                target_type=f"Job{item_type.title()}Item",
                target_id=item.id,
                metadata={
                    "job_card_id": job_card.id,
                    "item_type": item_type,
                },
            )

        return Response(
            {
                "message": "Repair item started successfully.",
                "item_type": item_type,
                "item_id": item.id,
                "repair_status": item.repair_status,
            },
            status=status.HTTP_200_OK,
        )

class TechnicianRepairSubmitView(APIView):
    """
    Allows technicians to submit individual completed repair items
    for advisor verification.
    """
    permission_classes = [IsAuthenticated, IsTechnician]

    def post(self, request, job_card_id, item_type, item_id):
        notes = request.data.get("repair_completion_notes", "")

        if not isinstance(notes, str):
            raise ValidationError({
                "repair_completion_notes": "Notes must be text."
            })

        if len(notes) > 2000:
            raise ValidationError({
                "repair_completion_notes": "Notes cannot exceed 2000 characters."
            })

        with transaction.atomic():
            job_card = get_object_or_404(
                JobCard.objects.select_for_update(),
                pk=job_card_id,
            )

            if job_card.status in [
                JobCard.Status.COMPLETED,
                JobCard.Status.CANCELLED,
            ]:
                raise ValidationError(
                    "Repair work cannot be submitted on this job card."
                )

            if item_type == "work":
                item = get_object_or_404(
                    JobWorkItem.objects.select_for_update(),
                    pk=item_id,
                    job_card=job_card,
                )
            elif item_type == "part":
                item = get_object_or_404(
                    JobPartItem.objects.select_for_update(),
                    pk=item_id,
                    job_card=job_card,
                    is_selected=True,
                )
            else:
                raise ValidationError(
                    "Invalid item type. Use 'work' or 'part'."
                )

            if item.consent_status != "APPROVED":
                raise PermissionDenied(
                    "Only customer-approved items can be submitted."
                )

            if item.repair_status not in [
                item.RepairStatus.IN_PROGRESS,
                item.RepairStatus.NEEDS_REWORK,
            ]:
                raise ValidationError(
                    "Only items currently in progress or requiring rework can be submitted."
                )

            item.repair_status = item.RepairStatus.SUBMITTED
            item.repair_submitted_by = request.user
            item.repair_submitted_at = timezone.now()
            item.repair_completion_notes = notes
            item.repair_verified_by = None
            item.repair_verified_at = None
            item.repair_review_notes = ""

            item.save(update_fields=[
                "repair_status",
                "repair_submitted_by",
                "repair_submitted_at",
                "repair_completion_notes",
                "repair_verified_by",
                "repair_verified_at",
                "repair_review_notes",
                "updated_at",
            ])

            record_audit_log(
                actor=request.user,
                action=AuditLog.Action.REPAIR_ITEM_SUBMITTED,
                description=f"Technician submitted {item_type} repair item for verification.",
                target_type=f"Job{item_type.title()}Item",
                target_id=item.id,
                metadata={
                    "job_card_id": job_card.id,
                    "item_type": item_type,
                },
            )

        return Response({
            "message": "Repair item submitted for advisor verification.",
            "item_type": item_type,
            "item_id": item.id,
            "repair_status": item.repair_status,
            "repair_submitted_at": item.repair_submitted_at,
        }, status=status.HTTP_200_OK)

class AdvisorRepairReviewView(APIView):
    """
    Allows advisors to verify submitted repair items
    or return them for rework.
    """
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    def post(self, request, job_card_id, item_type, item_id):
        decision = request.data.get("decision")
        review_notes = request.data.get("repair_review_notes", "")

        if decision not in ["VERIFIED", "NEEDS_REWORK"]:
            raise ValidationError({
                "decision": "Choose VERIFIED or NEEDS_REWORK."
            })

        if not isinstance(review_notes, str):
            raise ValidationError({
                "repair_review_notes": "Review notes must be text."
            })

        if len(review_notes) > 2000:
            raise ValidationError({
                "repair_review_notes": "Review notes cannot exceed 2000 characters."
            })

        if decision == "NEEDS_REWORK" and not review_notes.strip():
            raise ValidationError({
                "repair_review_notes": "Explain why the item needs rework."
            })

        with transaction.atomic():
            job_card = get_object_or_404(
                JobCard.objects.select_for_update(),
                pk=job_card_id,
            )

            if job_card.status in [
                JobCard.Status.COMPLETED,
                JobCard.Status.CANCELLED,
            ]:
                raise ValidationError(
                    "Repair items cannot be reviewed on this job card."
                )

            if item_type == "work":
                item = get_object_or_404(
                    JobWorkItem.objects.select_for_update(),
                    pk=item_id,
                    job_card=job_card,
                )
            elif item_type == "part":
                item = get_object_or_404(
                    JobPartItem.objects.select_for_update(),
                    pk=item_id,
                    job_card=job_card,
                    is_selected=True,
                )
            else:
                raise ValidationError(
                    "Invalid item type. Use 'work' or 'part'."
                )

            if item.consent_status != "APPROVED":
                raise PermissionDenied(
                    "Only customer-approved items can be reviewed."
                )

            if item.repair_status != item.RepairStatus.SUBMITTED:
                raise ValidationError(
                    "Only submitted repair items can be reviewed."
                )

            if decision == "VERIFIED":
                item.repair_status = item.RepairStatus.VERIFIED
                audit_action = AuditLog.Action.REPAIR_ITEM_VERIFIED
            else:
                item.repair_status = item.RepairStatus.NEEDS_REWORK
                audit_action = AuditLog.Action.REPAIR_ITEM_RETURNED

            item.repair_verified_by = request.user
            item.repair_verified_at = timezone.now()
            item.repair_review_notes = review_notes

            item.save(update_fields=[
                "repair_status",
                "repair_verified_by",
                "repair_verified_at",
                "repair_review_notes",
                "updated_at",
            ])

            record_audit_log(
                actor=request.user,
                action=audit_action,
                description=f"Advisor reviewed {item_type} repair item: {decision}.",
                target_type=f"Job{item_type.title()}Item",
                target_id=item.id,
                metadata={
                    "job_card_id": job_card.id,
                    "item_type": item_type,
                    "decision": decision,
                },
            )

        return Response({
            "message": (
                "Repair item verified successfully."
                if decision == "VERIFIED"
                else "Repair item returned for rework."
            ),
            "item_type": item_type,
            "item_id": item.id,
            "repair_status": item.repair_status,
            "repair_review_notes": item.repair_review_notes,
        }, status=status.HTTP_200_OK)

    
class TechnicianFindingCreateView(APIView):
    """
    Allows technicians to submit additional findings.
    No price or financial fields are accepted from the technician.
    """
    permission_classes = [IsAuthenticated, IsTechnician]

    def post(self, request, job_card_id):
        serializer = TechnicianFindingSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        with transaction.atomic():
            job_card = get_object_or_404(
                JobCard.objects.select_for_update(),
                pk=job_card_id,
            )

            validate_worksheet_job_card(job_card)
            if job_card.technician_status not in [
                JobCard.TechnicianStatus.NOT_STARTED,
                JobCard.TechnicianStatus.IN_PROGRESS,
            ]:
                raise PermissionDenied(
                    "Technician findings cannot be added after submission."
                )

            existing = job_card.work_items.aggregate(
                max_round=Max("round_number"),
                max_sort=Max("sort_order"),
            )

            finding = serializer.save(
                job_card=job_card,
                service_item=None,
                source=JobWorkItem.Source.ADDITIONAL,
                quantity=Decimal("1.00"),
                labour_rate=Decimal("0.00"),
                discount_percentage=Decimal("0.00"),
                discount_amount=Decimal("0.00"),
                tax_percentage=Decimal("0.00"),
                line_total=Decimal("0.00"),
                consent_status=JobWorkItem.ConsentStatus.PENDING,
                added_by=request.user,
                round_number=existing["max_round"] or 1,
                sort_order=(existing["max_sort"] or 0) + 1,
            )

            if (
                job_card.technician_status
                == JobCard.TechnicianStatus.NOT_STARTED
            ):
                job_card.technician_status = (
                    JobCard.TechnicianStatus.IN_PROGRESS
                )
                job_card.save(update_fields=["technician_status"])

            record_audit_log(
                actor=request.user,
                action="TECHNICIAN_FINDING_ADDED",
                description="Technician added an additional job finding.",
                target_type="JobWorkItem",
                target_id=finding.id,
                metadata={
                    "job_card_id": job_card.id,
                    "job_card_number": job_card.job_card_number,
                },
            )

        return Response(
            TechnicianFindingSerializer(finding).data,
            status=status.HTTP_201_CREATED,
        )  



class TechnicianWorkSubmitView(APIView):
    """Allows a technician to explicitly submit their inspection."""

    permission_classes = [IsAuthenticated, IsTechnician]

    def post(self, request, job_card_id):
        with transaction.atomic():
            job_card = get_object_or_404(
                JobCard.objects.select_for_update(),
                pk=job_card_id,
            )

            validate_worksheet_job_card(job_card)

            if job_card.technician_status not in [
                JobCard.TechnicianStatus.NOT_STARTED,
                JobCard.TechnicianStatus.IN_PROGRESS,
            ]:
                raise ValidationError(
                    "Technician work has already been submitted or reviewed."
                )

            job_card.technician_status = (
                JobCard.TechnicianStatus.SUBMITTED
            )
            job_card.technician_submitted_by = request.user
            job_card.technician_submitted_at = timezone.now()

            job_card.save(
                update_fields=[
                    "technician_status",
                    "technician_submitted_by",
                    "technician_submitted_at",
                ]
            )

            record_audit_log(
                actor=request.user,
                action=AuditLog.Action.TECHNICIAN_WORK_SUBMITTED,
                description="Technician submitted their job card inspection.",
                target_type="JobCard",
                target_id=job_card.id,
                metadata={
                    "job_card_number": job_card.job_card_number,
                },
            )

        return Response({
            "message": "Technician work submitted successfully.",
            "technician_status": job_card.technician_status,
            "technician_submitted_at": job_card.technician_submitted_at,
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
                    is_deleted=False,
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

            work_item = serializer.save(
                job_card=job_card,
                labour_rate=labour_rate,
                tax_percentage=service_item.tax_percentage,
                source=JobWorkItem.Source.MANUAL,
                added_by=self.request.user,
            )

            attach_service_part_kit(
                job_card,
                work_item,
                vehicle_segment,
            )

            maybe_auto_approve_item(
                job_card,
                work_item,
                "work",
                self.request.user,
            )

            recalculate_job_card_totals(job_card)


class ApplyServicePackageView(APIView):

    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    def post(self, request, job_card_id):

        package_id = request.data.get("service_package")

        if not package_id:
            raise ValidationError({
                "service_package": "A service package ID is required."
            })

        with transaction.atomic():

            job_card = get_object_or_404(
                JobCard.objects.select_for_update(),
                pk=job_card_id,
            )

            validate_worksheet_job_card(job_card)

            package = get_object_or_404(
                ServicePackage.objects.select_for_update(),
                pk=package_id,
                is_active=True,
                is_deleted=False,
            )

            package_items = list(
                ServicePackageItem.objects.filter(
                    service_package=package,
                    is_active=True,
                    is_deleted=False,
                    service_item__is_active=True,
                    service_item__is_deleted=False,
                ).select_related(
                    "service_item",
                ).order_by("id")
            )

            if not package_items:
                raise ValidationError({
                    "package": "This package has no active service items."
                })

            existing_service_ids = set(
                JobWorkItem.objects.filter(
                    job_card=job_card,
                    service_item__isnull=False,
                ).values_list("service_item_id", flat=True)
            )

            duplicate_service_names = [
                item.service_item.name
                for item in package_items
                if item.service_item_id in existing_service_ids
            ]

            if duplicate_service_names:
                raise ValidationError({
                    "package": (
                        "This package contains services already added "
                        "to the worksheet: "
                        + ", ".join(duplicate_service_names)
                    )
                })

            vehicle_segment = (
                job_card.vehicle.vehicle_model.vehicle_segment
            )

            created_items = []

            for package_item in package_items:

                service_item = package_item.service_item
                quantity = package_item.quantity
                discount_amount = Decimal("0.00")

                try:
                    price = ServiceItemPrice.objects.get(
                        service_item=service_item,
                        vehicle_segment=vehicle_segment,
                        is_deleted=False,
                    )
                except ServiceItemPrice.DoesNotExist:
                    raise ValidationError({
                        "service_item": (
                            f"No labour price is configured for "
                            f"{service_item.name} for this vehicle segment."
                        )
                    })

                labour_rate = price.labour_rate
                line_subtotal = quantity * labour_rate

                validate_item_discount(
                    request.user,
                    line_subtotal,
                    discount_amount,
                )

                serializer = JobWorkItemSerializer(
                    data={
                        "service_item": service_item.pk,
                        "quantity": quantity,
                        "discount_amount": discount_amount,
                    },
                    context={"request": request},
                )

                serializer.is_valid(raise_exception=True)

                created_item = serializer.save(
                    job_card=job_card,
                    labour_rate=labour_rate,
                    tax_percentage=service_item.tax_percentage,
                    source=JobWorkItem.Source.PACKAGE,
                    added_by=request.user,
                )

                attach_service_part_kit(
                    job_card,
                    created_item,
                    vehicle_segment,
                )

                maybe_auto_approve_item(
                    job_card,
                    created_item,
                    "work",
                    request.user,
                )

                created_items.append(created_item)
            recalculate_job_card_totals(job_card)

            return Response(
                {
                    "message": "Service package applied successfully.",
                    "package": package.name,
                    "applied_count": len(created_items),
                    "items": JobWorkItemSerializer(
                        created_items,
                        many=True,
                    ).data,
                },
                status=status.HTTP_201_CREATED,
            )

class AdvisorReviewTechnicianFindingView(APIView):
    """
    Advisor/Admin reviews a technician finding and assigns
    a catalogue service with the correct segment-based price.

    Pricing does not mean customer approval.
    The item remains PENDING until consent is recorded.
    """
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    def post(self, request, job_card_id, item_id):
        service_item_id = request.data.get("service_item_id")

        try:
            service_item_id = int(service_item_id)
            if service_item_id <= 0:
                raise ValueError
        except (TypeError, ValueError):
            raise ValidationError({
                "service_item_id": "A valid service item ID is required."
            })

        with transaction.atomic():
            job_card = get_object_or_404(
                JobCard.objects.select_for_update().select_related(
                    "vehicle__vehicle_model"
                ),
                pk=job_card_id,
            )
            validate_worksheet_job_card(job_card)

            item = get_object_or_404(
                JobWorkItem.objects.select_for_update(of=("self",)).select_related(
                    "added_by",
                    "service_item",
                ),
                pk=item_id,
                job_card=job_card,
            )

            if item.service_item_id is not None:
                raise ValidationError(
                    "This finding has already been assigned a service."
                )

            if item.source != JobWorkItem.Source.ADDITIONAL:
                raise ValidationError(
                    "Only additional technician findings can be reviewed here."
                )

            if (
                not item.added_by
                or item.added_by.role != "TECHNICIAN"
            ):
                raise ValidationError(
                    "This item was not submitted by a technician."
                )

            if item.consent_status != JobWorkItem.ConsentStatus.PENDING:
                raise ValidationError(
                    "Only pending findings can be reviewed."
                )

            service_item = get_object_or_404(
                ServiceItem,
                pk=service_item_id,
                is_active=True,
                is_deleted=False,
            )

            segment = job_card.vehicle.vehicle_model.vehicle_segment

            service_price = ServiceItemPrice.objects.filter(
                service_item=service_item,
                vehicle_segment=segment,
                is_deleted=False,
            ).first()

            if service_price is None:
                raise ValidationError(
                    f"No active price is configured for this service "
                    f"and vehicle segment ({segment})."
                )

            item.service_item = service_item
            item.labour_rate = service_price.labour_rate
            item.tax_percentage = service_item.tax_percentage

            # Keep technician findings free of discounts by default.
            item.discount_percentage = Decimal("0.00")
            item.discount_amount = Decimal("0.00")

            amounts = calculate_line_amounts(
                item.quantity,
                item.labour_rate,
                item.discount_amount,
                item.tax_percentage,
            )
            item.line_total = amounts[4]

            # Reviewing a finding never grants customer consent.
            item.consent_status = JobWorkItem.ConsentStatus.PENDING

            item.save(update_fields=[
                "service_item",
                "labour_rate",
                "tax_percentage",
                "discount_percentage",
                "discount_amount",
                "line_total",
                "consent_status",
                "updated_at",
            ])

            recalculate_job_card_totals(job_card)

            record_audit_log(
                actor=request.user,
                action="TECHNICIAN_FINDING_REVIEWED",
                description=(
                    "Advisor assigned a catalogue service "
                    "to a technician finding."
                ),
                target_type="JobWorkItem",
                target_id=item.id,
                metadata={
                    "job_card_id": job_card.id,
                    "job_card_number": job_card.job_card_number,
                    "service_item_id": service_item.id,
                    "vehicle_segment": segment,
                },
            )

        return Response(
            JobWorkItemSerializer(item).data,
            status=status.HTTP_200_OK,
        )


class AdvisorReviewTechnicianWorkView(APIView):
    """Allows Admin/Advisor to complete the overall technician review."""

    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    def post(self, request, job_card_id):
        with transaction.atomic():
            job_card = get_object_or_404(
                JobCard.objects.select_for_update(),
                pk=job_card_id,
            )

            validate_worksheet_job_card(job_card)

            if (
                job_card.technician_status
                != JobCard.TechnicianStatus.SUBMITTED
            ):
                raise ValidationError(
                    "Technician work must be submitted before it can be reviewed."
                )

            unassigned_findings = JobWorkItem.objects.filter(
                job_card=job_card,
                source=JobWorkItem.Source.ADDITIONAL,
                added_by__role="TECHNICIAN",
                service_item__isnull=True,
            )

            if unassigned_findings.exists():
                raise ValidationError(
                    "Assign catalogue services to all technician findings "
                    "before completing the review."
                )

            job_card.technician_status = (
                JobCard.TechnicianStatus.REVIEWED
            )
            job_card.technician_reviewed_by = request.user
            job_card.technician_reviewed_at = timezone.now()

            job_card.save(
                update_fields=[
                    "technician_status",
                    "technician_reviewed_by",
                    "technician_reviewed_at",
                ]
            )

            record_audit_log(
                actor=request.user,
                action=AuditLog.Action.TECHNICIAN_WORK_REVIEWED,
                description="Advisor/Admin completed the technician work review.",
                target_type="JobCard",
                target_id=job_card.id,
                metadata={
                    "job_card_number": job_card.job_card_number,
                },
            )

        return Response({
            "message": "Technician work reviewed successfully.",
            "technician_status": job_card.technician_status,
            "technician_reviewed_at": job_card.technician_reviewed_at,
        })

class JobWorkItemDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = JobWorkItemSerializer
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]
    lookup_url_kwarg = "item_id"

    def get_queryset(self):
        return JobWorkItem.objects.filter(
            job_card_id=self.kwargs["job_card_id"]
        ).select_related(
            "job_card",
            "service_item",
        )

    def perform_update(self, serializer):
        with transaction.atomic():
            job_card = get_object_or_404(
                JobCard.objects.select_for_update(),
                pk=self.kwargs["job_card_id"],
            )
            validate_worksheet_job_card(job_card)

            item = get_object_or_404(
                JobWorkItem.objects.select_for_update(),
                pk=self.kwargs["item_id"],
                job_card=job_card,
            )

            old_quantity = item.quantity
            old_discount = item.discount_amount
            old_status = item.consent_status

            new_quantity = serializer.validated_data.get(
                "quantity", old_quantity
            )
            new_discount = serializer.validated_data.get(
                "discount_amount", old_discount
            )

            price_changed = (
                new_quantity != old_quantity
                or new_discount != old_discount
            )

            validate_item_discount(
                self.request.user,
                new_quantity * item.labour_rate,
                new_discount,
            )

            if price_changed and old_status == "APPROVED":
                latest_item_round = (
                    ConsentLog.objects.filter(
                        job_card=job_card,
                        work_item=item,
                    ).aggregate(
                        max_round=Max("consent_round")
                    )["max_round"] or 0
                )

                next_consent_round = latest_item_round + 1
                serializer.save(
                    consent_status=JobWorkItem.ConsentStatus.PENDING
                )
                item.refresh_from_db()

                ConsentLog.objects.create(
                    job_card=job_card,
                    item_type=ConsentLog.ItemType.WORK,
                    work_item=item,
                    decision=None,
                    event_type=ConsentLog.EventType.RECONSENT_REQUIRED,
                    quantity=item.quantity,
                    unit_price=item.labour_rate,
                    discount_amount=item.discount_amount,
                    notes=(
                        "Approved work item pricing changed. "
                        "Fresh customer consent is required."
                    ),
                    consent_round=next_consent_round,
                    recorded_by=self.request.user,
                )

                linked_parts = JobPartItem.objects.select_for_update().filter(
                    job_card=job_card,
                    work_item=item,
                )

                for part in linked_parts:
                    if not part.is_selected:
                        continue

                    if part.consent_status == "PENDING":
                        continue
                    ConsentLog.objects.create(
                        job_card=job_card,
                        item_type=ConsentLog.ItemType.PART,
                        part_item=part,
                        decision=None,
                        event_type=(
                            ConsentLog.EventType.RECONSENT_REQUIRED
                        ),
                        quantity=part.quantity,
                        unit_price=part.unit_price,
                        discount_amount=part.discount_amount,
                        notes=(
                            "Parent work item pricing changed. "
                            "Fresh customer consent is required."
                        ),
                        consent_round=next_consent_round,
                        recorded_by=self.request.user,
                    )

                    part.consent_status = JobPartItem.ConsentStatus.PENDING
                    part.save(
                        update_fields=["consent_status", "updated_at"]
                    )
            else:
                serializer.save()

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
            "work_item",
            "service_part_kit",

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
            work_item = serializer.validated_data.get("work_item")

            if work_item:
                work_item = get_object_or_404(
                    JobWorkItem.objects.select_for_update(),
                    pk=work_item.pk,
                    job_card=job_card,
                )
                consent_status = work_item.consent_status
            else:
                consent_status = JobPartItem.ConsentStatus.PENDING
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
                work_item=work_item,
                unit_price=unit_price,
                tax_percentage=part.tax_rate,
                consent_status=consent_status,
                is_selected=True,
            )

class OptionalKitPartSelectionView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    def patch(self, request, job_card_id, item_id):
        is_selected = request.data.get("is_selected")

        if not isinstance(is_selected, bool):
            raise ValidationError({
                "is_selected": "A Boolean value is required."
            })

        with transaction.atomic():
            job_card = get_object_or_404(
                JobCard.objects.select_for_update(),
                pk=job_card_id,
            )

            validate_worksheet_job_card(job_card)

            item = get_object_or_404(
                JobPartItem.objects.select_for_update(of=("self",)).select_related(
                    "part",
                    "work_item",
                    "service_part_kit",
                ),
                pk=item_id,
                job_card=job_card,
            )

            kit = item.service_part_kit

            if (
                kit is None
                or not kit.is_optional
                or item.work_item_id is None
            ):
                raise ValidationError({
                    "is_selected": (
                        "Only optional kit parts linked to a service "
                        "can be selected or deselected."
                    )
                })

            if (
                kit.service_item_id != item.work_item.service_item_id
                or kit.part_id != item.part_id
            ):
                raise ValidationError({
                    "is_selected": "The kit and job part do not match."
                })

            if item.work_item.consent_status != "PENDING":
                raise ValidationError({
                    "consent": (
                        "Optional parts cannot be changed after "
                        "the parent service receives a consent decision."
                    )
                })

            if ConsentRequest.objects.filter(
                job_card=job_card,
                status=ConsentRequest.Status.PENDING,
            ).exists():
                raise ValidationError({
                    "consent": (
                        "Cancel or complete the pending customer "
                        "consent request before changing optional parts."
                    )
                })

            if item.is_selected == is_selected:
                return Response(
                    JobPartItemSerializer(item).data,
                    status=status.HTTP_200_OK,
                )

            previous_selection = item.is_selected
            item.is_selected = is_selected
            item.save(update_fields=["is_selected", "updated_at"])

            recalculate_job_card_totals(job_card)

            record_audit_log(
                actor=request.user,
                action="OPTIONAL_KIT_PART_SELECTION_CHANGED",
                description=(
                    "Advisor changed the selection of an optional "
                    "service kit part."
                ),
                target_type="JobPartItem",
                target_id=item.id,
                metadata={
                    "job_card_id": job_card.id,
                    "job_card_number": job_card.job_card_number,
                    "work_item_id": item.work_item_id,
                    "part_id": item.part_id,
                    "previous_is_selected": previous_selection,
                    "is_selected": is_selected,
                },
            )

            return Response(
                JobPartItemSerializer(item).data,
                status=status.HTTP_200_OK,
            )


class JobItemConsentView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    def post(self, request, job_card_id, item_type, item_id):
        serializer = ConsentDecisionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        decision = serializer.validated_data["decision"]
        notes = serializer.validated_data.get("notes", "")

        consent_channel = serializer.validated_data["consent_channel"]
        consenting_person = serializer.validated_data["consenting_person"]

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

            linked_parts_updated = 0

            if item_type == "work":
                item = get_object_or_404(
                    JobWorkItem.objects.select_for_update(),
                    pk=item_id,
                    job_card=job_card,
                )
                 # Unpriced technician findings cannot receive consent.
                if item.service_item_id is None:
                    raise ValidationError({
                        "consent": (
                            "An advisor must review this technician finding "
                            "and assign a catalogue service before consent "
                            "can be recorded."
                        )
                    })

                unit_price = item.labour_rate
                log_item_type = ConsentLog.ItemType.WORK

            else:
                item = get_object_or_404(
                    JobPartItem.objects.select_for_update(),
                    pk=item_id,
                    job_card=job_card,
                )

                if item.work_item_id is not None:
                    raise ValidationError({
                        "consent": (
                            "This part inherits consent from its parent "
                            "work item and cannot be decided independently."
                        )
                    })

                unit_price = item.unit_price
                log_item_type = ConsentLog.ItemType.PART

            if item.consent_status != "PENDING":
                raise ValidationError({
                    "consent": (
                        "Only pending items can receive a consent decision."
                    )
                })
            # Use the latest consent round recorded for this item.
            if item_type == "work":
                item_consent_round = (
                    ConsentLog.objects.filter(
                        job_card=job_card,
                        work_item=item,
                    ).aggregate(
                        max_round=Max("consent_round")
                    )["max_round"] or 1
                )
            else:
                item_consent_round = (
                    ConsentLog.objects.filter(
                        job_card=job_card,
                        part_item=item,
                    ).aggregate(
                        max_round=Max("consent_round")
                    )["max_round"] or 1
                )

            # Record the decision for the selected item.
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
                consent_channel=consent_channel,
                consenting_person=consenting_person,
                consent_round=item_consent_round,
                recorded_by=request.user,
            )

            item.consent_status = decision
            item.save(update_fields=["consent_status", "updated_at"])

            # Linked parts inherit the parent's consent decision.
            if item_type == "work":
                linked_parts = list(
                    JobPartItem.objects.select_for_update().filter(
                        job_card=job_card,
                        work_item=item,
                    )
                )

                for part in linked_parts:
                    if not part.is_selected:
                        continue

                    if part.consent_status == decision:
                        continue

                    ConsentLog.objects.create(
                        job_card=job_card,
                        part_item=part,
                        item_type=ConsentLog.ItemType.PART,
                        decision=decision,
                        quantity=part.quantity,
                        unit_price=part.unit_price,
                        discount_amount=part.discount_amount,
                        notes=(
                            "Consent inherited from parent work item. "
                            + notes
                        ).strip(),
                        consent_channel=consent_channel,
                        consenting_person=consenting_person,
                        consent_round=item_consent_round,
                        recorded_by=request.user,

                        )
                        

                    part.consent_status = decision
                    part.save(
                        update_fields=["consent_status", "updated_at"]
                    )

                    linked_parts_updated += 1

        return Response({
            "message": "Consent decision recorded successfully.",
            "item_type": item_type,
            "item_id": item.id,
            "consent_status": item.consent_status,
            "linked_parts_updated": linked_parts_updated,
        })


class ConsentRequestCreateView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    def post(self, request, job_card_id):
        with transaction.atomic():

            job_card = get_object_or_404(
                JobCard.objects.select_for_update(),
                pk=job_card_id,
            )

            validate_worksheet_job_card(job_card)

            # Collect pending work items.
            pending_work_items = list(
                JobWorkItem.objects.select_for_update(of=("self",))
                .filter(
                    job_card=job_card,
                    consent_status=JobWorkItem.ConsentStatus.PENDING,
                )
                .select_related("service_item")
                .order_by("created_at", "id")
            )
            # Technician findings must be reviewed and priced first.
            unreviewed_findings = [
                item for item in pending_work_items
                if item.service_item_id is None
            ]

            if unreviewed_findings:
                raise ValidationError(
                    "Review and assign a catalogue service to all "
                    "technician findings before requesting customer consent."
                )
            # Collect pending selected standalone parts.
            # Linked parts inherit their parent's decision
            # in the public customer decision endpoint.
            pending_part_items = list(
                JobPartItem.objects.select_for_update(of=("self",))
                .filter(
                    job_card=job_card,
                    work_item__isnull=True,
                    is_selected=True,
                    consent_status=JobPartItem.ConsentStatus.PENDING,
                )
                .select_related("part")
                .order_by("created_at", "id")
            )

            if not pending_work_items and not pending_part_items:
                raise ValidationError(
                    "There are no pending items requiring customer consent."
                )

            # Cancel previous unfinished requests.
            ConsentRequest.objects.select_for_update().filter(
                job_card=job_card,
                status=ConsentRequest.Status.PENDING,
            ).update(
                status=ConsentRequest.Status.CANCELLED
            )

            # Reuse the round created by a re-consent event,
            # otherwise start the next job-card consent round.
            pending_work_ids = [item.id for item in pending_work_items]
            pending_part_ids = [item.id for item in pending_part_items]

            work_reconsent_round = (
                ConsentLog.objects.filter(
                    job_card=job_card,
                    work_item_id__in=pending_work_ids,
                    event_type=ConsentLog.EventType.RECONSENT_REQUIRED,
                ).aggregate(
                    max_round=Max("consent_round")
                )["max_round"] or 0
            )

            part_reconsent_round = (
                ConsentLog.objects.filter(
                    job_card=job_card,
                    part_item_id__in=pending_part_ids,
                    event_type=ConsentLog.EventType.RECONSENT_REQUIRED,
                ).aggregate(
                    max_round=Max("consent_round")
                )["max_round"] or 0
            )

            reconsent_round = max(
                work_reconsent_round,
                part_reconsent_round,
            )

            if reconsent_round:
                next_round = reconsent_round
            else:
                latest_request_round = (
                    ConsentRequest.objects.filter(
                        job_card=job_card
                    ).aggregate(
                        max_round=Max("consent_round")
                    )["max_round"] or 0
                )

                latest_log_round = (
                    ConsentLog.objects.filter(
                        job_card=job_card
                    ).aggregate(
                        max_round=Max("consent_round")
                    )["max_round"] or 0
                )

                next_round = max(
                    latest_request_round,
                    latest_log_round,
                ) + 1
            # Create the public request.
            consent_request = ConsentRequest.objects.create(
                job_card=job_card,
                consent_round=next_round,
                created_by=request.user,
                expires_at=timezone.now() + timedelta(days=7),
            )

            # Save work-item snapshots.
            for item in pending_work_items:
                ConsentRequestItem.objects.create(
                    consent_request=consent_request,
                    item_type=ConsentRequestItem.ItemType.WORK,
                    work_item=item,
                    description=item.display_name,
                    quantity=item.quantity,
                    unit_price=item.labour_rate,
                    discount_amount=item.discount_amount,
                    tax_percentage=item.tax_percentage,
                )

            # Save part-item snapshots.
            for item in pending_part_items:
                ConsentRequestItem.objects.create(
                    consent_request=consent_request,
                    item_type=ConsentRequestItem.ItemType.PART,
                    part_item=item,
                    description=item.part.name,
                    quantity=item.quantity,
                    unit_price=item.unit_price,
                    discount_amount=item.discount_amount,
                    tax_percentage=item.tax_percentage,
                )

            public_path = reverse(
                "public-consent-detail",
                kwargs={"token": consent_request.token},
            )

            public_url = request.build_absolute_uri(public_path)

            return Response(
                {
                    "message": "Customer consent request created successfully.",
                    "consent_request_id": consent_request.id,
                    "consent_round": consent_request.consent_round,
                    "status": consent_request.status,
                    "expires_at": consent_request.expires_at,
                    "public_url": public_url,
                    "pending_items_count": (
                        len(pending_work_items)
                        + len(pending_part_items)
                    ),
                },
                status=status.HTTP_201_CREATED,
            )


class PublicConsentRequestDetailView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    @staticmethod
    def calculate_line_total(quantity, unit_price, discount, tax_percentage):
        line_subtotal = (
            quantity * unit_price
        ).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )

        discount = Decimal(str(discount))
        taxable_amount = line_subtotal - discount

        tax_amount = (
            taxable_amount * Decimal(str(tax_percentage))
            / Decimal("100")
        ).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )

        return taxable_amount + tax_amount
    def get(self, request, token):
        consent_request = get_object_or_404(
            ConsentRequest.objects.select_related(
                "job_card__customer",
                "job_card__vehicle__vehicle_model__make",
            ).prefetch_related(
                "items__work_item",
                "items__part_item",
                "job_card__photos",
            ),
            token=token,
        )

        # Expire only requests that are still pending.
        if consent_request.status == ConsentRequest.Status.PENDING:
            if (
                consent_request.expires_at
                and timezone.now() >= consent_request.expires_at
            ):
                consent_request.status = ConsentRequest.Status.EXPIRED
                consent_request.save(update_fields=["status"])

                return Response(
                    {"detail": "This consent link has expired."},
                    status=status.HTTP_410_GONE,
                )

        # Completed requests remain available in read-only mode.
        if consent_request.status not in [
            ConsentRequest.Status.PENDING,
            ConsentRequest.Status.COMPLETED,
        ]:
            return Response(
                {"detail": "This consent request is no longer available."},
                status=status.HTTP_410_GONE,
            )

        job_card = consent_request.job_card
        customer = job_card.customer
        vehicle = job_card.vehicle
        vehicle_model = vehicle.vehicle_model

        approved_total = Decimal("0.00")

        approved_work_items = (
            JobWorkItem.objects.filter(
                job_card=job_card,
                consent_status=JobWorkItem.ConsentStatus.APPROVED,
            ).select_related("service_item")
        )

        for item in approved_work_items:
            approved_total += self.calculate_line_total(
                item.quantity,
                item.labour_rate,
                item.discount_amount,
                item.tax_percentage,
            )

        approved_part_items = (
            JobPartItem.objects.filter(
                job_card=job_card,
                consent_status=JobPartItem.ConsentStatus.APPROVED,
                is_selected=True,
            ).select_related("part")
        )

        for item in approved_part_items:
            approved_total += self.calculate_line_total(
                item.quantity,
                item.unit_price,
                item.discount_amount,
                item.tax_percentage,
            )

        # Return every snapshot with its current saved decision.
        all_items = []
        pending_items = []
        pending_total = Decimal("0.00")

        for snapshot in consent_request.items.all():
            if snapshot.item_type == ConsentRequestItem.ItemType.WORK:
                consent_status = snapshot.work_item.consent_status
            else:
                consent_status = snapshot.part_item.consent_status

            line_total = self.calculate_line_total(
                snapshot.quantity,
                snapshot.unit_price,
                snapshot.discount_amount,
                snapshot.tax_percentage,
            )

            item_data = {
                "id": snapshot.id,
                "item_type": snapshot.item_type,
                "description": snapshot.description,
                "quantity": str(snapshot.quantity),
                "unit_price": str(snapshot.unit_price),
                "discount_amount": str(snapshot.discount_amount),
                "tax_percentage": str(snapshot.tax_percentage),
                "line_total": str(line_total),
                "consent_status": consent_status,
            }

            all_items.append(item_data)

            if consent_status == "PENDING":
                pending_items.append(item_data)
                pending_total += line_total

        revised_total = approved_total + pending_total

        photos = []

        for photo in job_card.photos.all():
            if photo.photo:
                try:
                    photo_url = request.build_absolute_uri(
                        photo.photo.url
                    )
                except ValueError:
                    continue

                photos.append({
                    "photo_type": photo.photo_type,
                    "caption": photo.caption,
                    "url": photo_url,
                })

        return Response({
            "consent_request": {
                "round": consent_request.consent_round,
                "status": consent_request.status,
                "expires_at": consent_request.expires_at,
                "completed_at": consent_request.completed_at,
            },
            "job_card": {
                "job_card_number": job_card.job_card_number,
            },
            "customer": {
                "name": customer.name,
            },
            "vehicle": {
                "registration_number": vehicle.registration_number,
                "make": vehicle_model.make.name,
                "model": vehicle_model.name,
                "segment": vehicle_model.vehicle_segment,
            },
            "photos": photos,
            "items": all_items,
            "pending_items": pending_items,
            "totals": {
                "current_approved_total": str(approved_total),
                "pending_total": str(pending_total),
                "revised_total_if_all_approved": str(revised_total),
            },
        })


    def post(self, request, token):
        customer_name = str(
            request.data.get("customer_name", "")
        ).strip()

        approved_item_ids = request.data.get("approved_item_ids")

        if not customer_name or len(customer_name) > 150:
            raise ValidationError({
                "customer_name": "Enter a valid customer name."
            })

        if not isinstance(approved_item_ids, list):
            raise ValidationError({
                "approved_item_ids": "Provide a list of selected item IDs."
            })

        if any(
            isinstance(item_id, bool) or not isinstance(item_id, int)
            for item_id in approved_item_ids
        ):
            raise ValidationError({
                "approved_item_ids": "All item IDs must be integers."
            })

        if len(approved_item_ids) != len(set(approved_item_ids)):
            raise ValidationError({
                "approved_item_ids": "Duplicate item IDs are not allowed."
            })

        approved_ids = set(approved_item_ids)

        with transaction.atomic():
            consent_request = get_object_or_404(
                ConsentRequest.objects.select_for_update(),
                token=token,
            )

            if consent_request.status != ConsentRequest.Status.PENDING:
                raise ValidationError({
                    "consent": "This consent request is no longer active."
                })

            now = timezone.now()

            if (
                consent_request.expires_at
                and now >= consent_request.expires_at
            ):
                consent_request.status = ConsentRequest.Status.EXPIRED
                consent_request.save(update_fields=["status"])

                return Response(
                    {"detail": "This consent link has expired."},
                    status=status.HTTP_410_GONE,
                )

            job_card = get_object_or_404(
                JobCard.objects.select_for_update(),
                pk=consent_request.job_card_id,
            )

            snapshots = list(
                ConsentRequestItem.objects.select_for_update()
                .filter(consent_request=consent_request)
                .order_by("id")
            )

            snapshot_ids = {item.id for item in snapshots}

            if not snapshots:
                raise ValidationError({
                    "consent": "This request contains no items."
                })

            if not approved_ids.issubset(snapshot_ids):
                raise ValidationError({
                    "approved_item_ids": (
                        "One or more selected items do not belong "
                        "to this consent request."
                    )
                })

            customer_ip = request.META.get("REMOTE_ADDR")

            approved_count = 0
            declined_count = 0
            linked_parts_count = 0

            for snapshot in snapshots:
                decision = (
                    ConsentLog.ConsentDecision.APPROVED
                    if snapshot.id in approved_ids
                    else ConsentLog.ConsentDecision.DECLINED
                )

                if snapshot.item_type == ConsentRequestItem.ItemType.WORK:
                    item = get_object_or_404(
                        JobWorkItem.objects.select_for_update(of=("self",))
                        .select_related("service_item"),
                        pk=snapshot.work_item_id,
                        job_card=job_card,
                    )

                    current_values = (
                        item.service_item.name,
                        item.quantity,
                        item.labour_rate,
                        item.discount_amount,
                        item.tax_percentage,
                    )

                    snapshot_values = (
                        snapshot.description,
                        snapshot.quantity,
                        snapshot.unit_price,
                        snapshot.discount_amount,
                        snapshot.tax_percentage,
                    )

                    if current_values != snapshot_values:
                        raise ValidationError({
                            "consent": (
                                "A work item has changed since this "
                                "request was created. Please request "
                                "customer consent again."
                            )
                        })

                    if item.consent_status != JobWorkItem.ConsentStatus.PENDING:
                        raise ValidationError({
                            "consent": "A work item is no longer pending."
                        })

                    ConsentLog.objects.create(
                        job_card=job_card,
                        work_item=item,
                        item_type=ConsentLog.ItemType.WORK,
                        decision=decision,
                        quantity=item.quantity,
                        unit_price=item.labour_rate,
                        discount_amount=item.discount_amount,
                        notes="Customer decision submitted through public consent link.",
                        consent_channel=ConsentLog.ConsentChannel.ONLINE,
                        consenting_person=customer_name,
                        customer_ip=customer_ip,
                        consent_round=consent_request.consent_round,
                        recorded_by=None,
                    )

                    item.consent_status = decision
                    item.save(
                        update_fields=["consent_status", "updated_at"]
                    )

                    linked_parts = list(
                        JobPartItem.objects.select_for_update()
                        .filter(
                            job_card=job_card,
                            work_item=item,
                        )
                    )

                    for part in linked_parts:
                        if not part.is_selected:
                            continue

                        if part.consent_status != JobPartItem.ConsentStatus.PENDING:
                            raise ValidationError({
                                "consent": (
                                    "A linked part is no longer pending. "
                                    "Please create a new consent request."
                                )
                            })

                        ConsentLog.objects.create(
                            job_card=job_card,
                            part_item=part,
                            item_type=ConsentLog.ItemType.PART,
                            decision=decision,
                            quantity=part.quantity,
                            unit_price=part.unit_price,
                            discount_amount=part.discount_amount,
                            notes="Consent inherited from parent work item through online customer consent.",
                            consent_channel=ConsentLog.ConsentChannel.ONLINE,
                            consenting_person=customer_name,
                            customer_ip=customer_ip,
                            consent_round=consent_request.consent_round,
                            recorded_by=None,
                        )

                        part.consent_status = decision
                        part.save(
                            update_fields=["consent_status", "updated_at"]
                        )

                        linked_parts_count += 1

                elif snapshot.item_type == ConsentRequestItem.ItemType.PART:
                    item = get_object_or_404(
                        JobPartItem.objects.select_for_update()
                        .select_related("part"),
                        pk=snapshot.part_item_id,
                        job_card=job_card,
                    )

                    if item.work_item_id is not None:
                        raise ValidationError({
                            "consent": (
                                "A linked part cannot receive an "
                                "independent customer decision."
                            )
                        })
                    if not item.is_selected:
                        raise ValidationError({
                            "consent": (
                                "This part is no longer selected. "
                                "Please request customer consent again."
                            )
                        })

                    current_values = (
                        item.part.name,
                        item.quantity,
                        item.unit_price,
                        item.discount_amount,
                        item.tax_percentage,
                    )

                    snapshot_values = (
                        snapshot.description,
                        snapshot.quantity,
                        snapshot.unit_price,
                        snapshot.discount_amount,
                        snapshot.tax_percentage,
                    )

                    if current_values != snapshot_values:
                        raise ValidationError({
                            "consent": (
                                "A part has changed since this request "
                                "was created. Please request consent again."
                            )
                        })

                    if item.consent_status != JobPartItem.ConsentStatus.PENDING:
                        raise ValidationError({
                            "consent": "A part is no longer pending."
                        })

                    ConsentLog.objects.create(
                        job_card=job_card,
                        part_item=item,
                        item_type=ConsentLog.ItemType.PART,
                        decision=decision,
                        quantity=item.quantity,
                        unit_price=item.unit_price,
                        discount_amount=item.discount_amount,
                        notes="Customer decision submitted through public consent link.",
                        consent_channel=ConsentLog.ConsentChannel.ONLINE,
                        consenting_person=customer_name,
                        customer_ip=customer_ip,
                        consent_round=consent_request.consent_round,
                        recorded_by=None,
                    )

                    item.consent_status = decision
                    item.save(
                        update_fields=["consent_status", "updated_at"]
                    )

                if decision == ConsentLog.ConsentDecision.APPROVED:
                    approved_count += 1
                else:
                    declined_count += 1

            consent_request.status = ConsentRequest.Status.COMPLETED
            consent_request.completed_at = now
            consent_request.save(
                update_fields=["status", "completed_at"]
            )

        return Response({
            "message": "Customer consent submitted successfully.",
            "consent_round": consent_request.consent_round,
            "status": consent_request.status,
            "approved_items": approved_count,
            "declined_items": declined_count,
            "linked_parts_updated": linked_parts_count,
            "completed_at": consent_request.completed_at,
        })



class EstimateGenerateView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    def post(self, request, job_card_id):
        with transaction.atomic():
            job_card = get_object_or_404(
                JobCard.objects.select_for_update(),
                pk=job_card_id,
            )
            if not job_card.receiving_completed:
                raise ValidationError(
                    "Complete vehicle receiving before generating an estimate."
                )
            if job_card.status not in [
                JobCard.Status.RECEIVED,
                JobCard.Status.WORKSHEET,
            ]:
                raise ValidationError(
                    "An estimate can only be generated for a received or worksheet job card."
                )

            

            work_items = list(
                JobWorkItem.objects.filter(
                    job_card=job_card,
                ).select_related("service_item")
            )

            part_items = list(
                JobPartItem.objects.filter(
                    job_card=job_card,
                    is_selected=True,
                ).select_related("part")
            )

            if not work_items and not part_items:
                raise ValidationError(
                    "At least one priced work item or selected part is required."
                )

            latest_estimate = (
                Estimate.objects.filter(job_card=job_card)
                .order_by("-version")
                .first()
            )

            next_version = (
                latest_estimate.version + 1
                if latest_estimate
                else 1
            )

            estimate_number = (
                f"EST-{job_card.job_card_number}-{next_version:03d}"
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
                    item,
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
                    item,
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
                source_item,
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
                    "job_work_item": (
                        source_item if item_type == "WORK" else None
                    ),
                    "job_part_item": (
                        source_item if item_type == "PART" else None
                    ),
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
                version=next_version,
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
            # Supersede all previous active estimates for this job card.
            previous_estimates = (
                Estimate.objects.select_for_update()
                .filter(job_card=job_card)
                .exclude(pk=estimate.pk)
                .exclude(status=Estimate.Status.SUPERSEDED)
                .order_by("-version")
            )

            for previous_estimate in previous_estimates:
                previous_estimate.status = Estimate.Status.SUPERSEDED
                previous_estimate.save(update_fields=["status", "updated_at"])
        return Response(
            EstimateSerializer(estimate).data,
            status=status.HTTP_201_CREATED,
        )


class FinalBillGenerateView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    def post(self, request, job_card_id):
        with transaction.atomic():
            job_card = get_object_or_404(
                JobCard.objects.select_for_update(),
                pk=job_card_id,
            )

            if FinalBill.objects.filter(job_card=job_card).exists():
                raise ValidationError(
                    "A final bill has already been generated for this job card."
                )

            estimate = (
                Estimate.objects.select_for_update()
                .filter(job_card=job_card)
                .order_by("-version")
                .first()
            )

            if not estimate:
                raise ValidationError(
                    "No estimate exists for this job card."
                )

            if estimate.status != Estimate.Status.APPROVED:
                raise ValidationError(
                    "The latest estimate must be fully decided and approved by the customer."
                )

            estimate_items = list(
                EstimateItem.objects.filter(
                    estimate=estimate,
                )
                .select_related(
                    "job_work_item",
                    "job_part_item",
                )
                .prefetch_related("decision_logs")
                .order_by("created_at", "id")
            )

            if not estimate_items:
                raise ValidationError(
                    "The estimate contains no items."
                )

            approved_items = []
            pending_items = []

            for item in estimate_items:
                decisions = list(item.decision_logs.all())

                if len(decisions) != 1:
                    pending_items.append(item.description)
                    continue

                decision = decisions[0].decision

                if decision == EstimateItemDecisionLog.Decision.DECLINED:
                    continue

                if decision != EstimateItemDecisionLog.Decision.APPROVED:
                    pending_items.append(item.description)
                    continue

                source_item = None

                if item.item_type == EstimateItem.ItemType.WORK:
                    source_item = item.job_work_item

                elif item.item_type == EstimateItem.ItemType.PART:
                    source_item = item.job_part_item

                if source_item is None:
                    raise ValidationError(
                        f"Source record is missing for {item.description}."
                    )

                if source_item.job_card_id != job_card.id:
                    raise ValidationError(
                        f"Invalid job card reference for {item.description}."
                    )

                if (
                    source_item.consent_status
                    != "APPROVED"
                ):
                    raise ValidationError(
                        f"Customer approval is missing for {item.description}."
                    )

                if (
                    source_item.repair_status
                    != "VERIFIED"
                ):
                    raise ValidationError(
                        f"Repair verification is pending for {item.description}. "
                        "All customer-approved work must be verified before generating the final bill."
                    )

                if (
                    item.item_type == EstimateItem.ItemType.PART
                    and not source_item.is_selected
                ):
                    raise ValidationError(
                        f"The approved part {item.description} is no longer selected."
                    )

                approved_items.append((item, source_item))

            if pending_items:
                raise ValidationError({
                    "message": "Some estimate items do not have exactly one customer decision.",
                    "items": pending_items,
                })

            if not approved_items:
                raise ValidationError(
                    "There are no customer-approved items to include in the final bill."
                )

            subtotal = Decimal("0.00")
            discount_total = Decimal("0.00")
            tax_total = Decimal("0.00")
            grand_total = Decimal("0.00")

            for item, source_item in approved_items:
                subtotal += item.quantity * item.unit_price
                discount_total += item.discount_amount
                tax_total += item.tax_amount
                grand_total += item.line_total

            bill_number = FinancialYearSequence.next_number(
                "FINAL_BILL",
                "FB",
            )

            final_bill = FinalBill.objects.create(
                bill_number=bill_number,
                job_card=job_card,
                estimate=estimate,
                created_by=request.user,
                subtotal=subtotal,
                discount_total=discount_total,
                tax_total=tax_total,
                grand_total=grand_total,
            )

            FinalBillItem.objects.bulk_create([
                FinalBillItem(
                    final_bill=final_bill,
                    estimate_item=item,
                    job_work_item=(
                        source_item
                        if item.item_type == EstimateItem.ItemType.WORK
                        else None
                    ),
                    job_part_item=(
                        source_item
                        if item.item_type == EstimateItem.ItemType.PART
                        else None
                    ),
                    item_type=item.item_type,
                    description=item.description,
                    quantity=item.quantity,
                    unit_price=item.unit_price,
                    discount_amount=item.discount_amount,
                    tax_percentage=item.tax_percentage,
                    tax_amount=item.tax_amount,
                    line_total=item.line_total,
                )
                for item, source_item in approved_items
            ])

            record_audit_log(
                actor=request.user,
                action="FINAL_BILL_GENERATED",
                description=(
                    f"Final bill {final_bill.bill_number} "
                    f"was generated for job card "
                    f"{job_card.job_card_number}."
                ),
                target_type="FinalBill",
                target_id=final_bill.id,
                metadata={
                    "job_card_id": job_card.id,
                    "estimate_id": estimate.id,
                    "approved_item_count": len(approved_items),
                    "subtotal": str(subtotal),
                    "discount_total": str(discount_total),
                    "tax_total": str(tax_total),
                    "grand_total": str(grand_total),
                },
            )

        return Response(
            {
                "message": "Final bill generated successfully.",
                "id": final_bill.id,
                "bill_number": final_bill.bill_number,
                "job_card_id": job_card.id,
                "estimate_id": estimate.id,
                "status": final_bill.status,
                "approved_item_count": len(approved_items),
                "subtotal": str(final_bill.subtotal),
                "discount_total": str(final_bill.discount_total),
                "tax_total": str(final_bill.tax_total),
                "grand_total": str(final_bill.grand_total),
                "public_token": str(final_bill.public_token),
            },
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

class FinalBillListView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    def get(self, request):
        final_bills = (
            FinalBill.objects
            .select_related(
                "job_card__customer",
                "job_card__vehicle__vehicle_model__make",
                "estimate",
                "created_by",
            )
            .prefetch_related("items")
            .order_by("-created_at")
        )

        serializer = FinalBillSerializer(
            final_bills,
            many=True,
            context={"request": request},
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK,
        )

class FinalBillSendView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    def post(self, request, final_bill_id):
        with transaction.atomic():
            final_bill = get_object_or_404(
                FinalBill.objects.select_for_update(),
                pk=final_bill_id,
            )

            if final_bill.status != FinalBill.Status.DRAFT:
                raise ValidationError(
                    "Only draft final bills can be sent."
                )

            final_bill.status = FinalBill.Status.SENT
            final_bill.sent_at = timezone.now()

            final_bill.save(
                update_fields=[
                    "status",
                    "sent_at",
                    "updated_at",
                ]
            )

            record_audit_log(
                actor=request.user,
                action="FINAL_BILL_SENT",
                description=(
                    f"Final bill {final_bill.bill_number} "
                    "was sent to the customer."
                ),
                target_type="FinalBill",
                target_id=final_bill.id,
                metadata={
                    "job_card_id": final_bill.job_card_id,
                    "grand_total": str(final_bill.grand_total),
                },
            )

        return Response(
            {
                "message": "Final bill marked as sent successfully.",
                "final_bill": FinalBillSerializer(
                    final_bill,
                    context={"request": request},
                ).data,
            },
            status=status.HTTP_200_OK,
        )


class FinalBillPDFView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    def get(self, request, final_bill_id):
        final_bill = get_object_or_404(
            FinalBill.objects.select_related(
                "job_card__customer",
                "job_card__vehicle__vehicle_model__make",
                "estimate",
            ).prefetch_related("items"),
            pk=final_bill_id,
        )

        job_card = final_bill.job_card
        customer = job_card.customer
        vehicle = job_card.vehicle
        vehicle_model = vehicle.vehicle_model
        settings = WorkshopSettings.objects.first()

        buffer = BytesIO()

        document = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=18 * mm,
            leftMargin=18 * mm,
            topMargin=18 * mm,
            bottomMargin=18 * mm,
            title=f"Final Bill {final_bill.bill_number}",
            author="ServiceBay",
        )

        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            "FinalBillTitle",
            parent=styles["Title"],
            fontSize=19,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#17365D"),
            spaceAfter=8,
        )

        heading_style = ParagraphStyle(
            "FinalBillHeading",
            parent=styles["Heading2"],
            fontSize=11,
            textColor=colors.HexColor("#17365D"),
            spaceBefore=12,
            spaceAfter=6,
        )

        normal_style = ParagraphStyle(
            "FinalBillNormal",
            parent=styles["Normal"],
            fontSize=8,
            leading=12,
        )

        small_style = ParagraphStyle(
            "FinalBillSmall",
            parent=normal_style,
            fontSize=7,
            leading=9,
        )

        def safe_text(value):
            return escape(str(value or ""))

        def money(value):
            return f"Rs. {Decimal(str(value or 0)):,.2f}"

        story = []

        workshop_name = (
            settings.workshop_name
            if settings
            else "ServiceBay Workshop"
        )

        story.append(
            Paragraph(safe_text(workshop_name), title_style)
        )

        if settings:
            if settings.address:
                story.append(
                    Paragraph(
                        safe_text(settings.address),
                        normal_style,
                    )
                )

            contact_parts = []

            if settings.phone:
                contact_parts.append(
                    f"Phone: {safe_text(settings.phone)}"
                )

            if settings.email:
                contact_parts.append(
                    f"Email: {safe_text(settings.email)}"
                )

            if settings.gstin:
                contact_parts.append(
                    f"GSTIN: {safe_text(settings.gstin)}"
                )

            if contact_parts:
                story.append(
                    Paragraph(
                        " | ".join(contact_parts),
                        normal_style,
                    )
                )

        story.append(Spacer(1, 12))

        story.append(
            Paragraph("FINAL BILL", title_style)
        )

        bill_details = [
            ["Bill Number", safe_text(final_bill.bill_number)],
            ["Estimate Number", safe_text(final_bill.estimate.estimate_number)],
            ["Job Card", safe_text(job_card.job_card_number)],
            [
                "Bill Date",
                final_bill.created_at.strftime("%d %b %Y, %I:%M %p"),
            ],
            ["Status", safe_text(final_bill.get_status_display())],
        ]

        if final_bill.sent_at:
            bill_details.append([
                "Sent Date",
                final_bill.sent_at.strftime("%d %b %Y, %I:%M %p"),
            ])

        details_table = Table(
            bill_details,
            colWidths=[38 * mm, 130 * mm],
        )

        details_table.setStyle(
            TableStyle([
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EAF0F6")),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ])
        )

        story.append(details_table)

        story.append(
            Paragraph("CUSTOMER DETAILS", heading_style)
        )

        customer_details = [
            ["Name", safe_text(customer.name)],
            ["Phone", safe_text(customer.phone)],
            ["Email", safe_text(customer.email)],
            ["Address", safe_text(customer.address)],
        ]

        customer_table = Table(
            customer_details,
            colWidths=[38 * mm, 130 * mm],
        )

        customer_table.setStyle(
            TableStyle([
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ])
        )

        story.append(customer_table)

        story.append(
            Paragraph("VEHICLE DETAILS", heading_style)
        )

        vehicle_details = [
            ["Registration Number", safe_text(vehicle.registration_number)],
            [
                "Make / Model",
                safe_text(
                    f"{vehicle_model.make.name} / {vehicle_model.name}"
                ),
            ],
            [
                "Odometer Reading",
                f"{job_card.odometer_reading:,} km",
            ],
        ]

        vehicle_table = Table(
            vehicle_details,
            colWidths=[38 * mm, 130 * mm],
        )

        vehicle_table.setStyle(
            TableStyle([
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ])
        )

        story.append(vehicle_table)

        story.append(
            Paragraph("APPROVED SERVICES AND PARTS", heading_style)
        )

        item_data = [[
            "#",
            "Type",
            "Description",
            "Qty",
            "Unit Price",
            "Discount",
            "Tax",
            "Line Total",
        ]]

        for index, item in enumerate(final_bill.items.all(), start=1):
            item_data.append([
                str(index),
                safe_text(item.get_item_type_display()),
                Paragraph(safe_text(item.description), small_style),
                str(item.quantity),
                money(item.unit_price),
                money(item.discount_amount),
                money(item.tax_amount),
                money(item.line_total),
            ])

        items_table = Table(
            item_data,
            colWidths=[
                7 * mm,
                15 * mm,
                43 * mm,
                12 * mm,
                23 * mm,
                22 * mm,
                21 * mm,
                25 * mm,
            ],
            repeatRows=1,
        )

        items_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 7),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (3, 1), (-1, -1), "RIGHT"),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ])
        )

        story.append(items_table)

        story.append(Spacer(1, 12))

        totals_data = [
            ["Subtotal", money(final_bill.subtotal)],
            ["Discount", money(final_bill.discount_total)],
            ["Tax", money(final_bill.tax_total)],
            ["Grand Total", money(final_bill.grand_total)],
        ]

        totals_table = Table(
            totals_data,
            colWidths=[38 * mm, 45 * mm],
            hAlign="RIGHT",
        )

        totals_table.setStyle(
            TableStyle([
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("FONTNAME", (0, 3), (-1, 3), "Helvetica-Bold"),
                ("BACKGROUND", (0, 3), (-1, 3), colors.HexColor("#EAF0F6")),
                ("ALIGN", (1, 0), (1, -1), "RIGHT"),
                ("LINEABOVE", (0, 3), (-1, 3), 1, colors.HexColor("#17365D")),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ])
        )

        story.append(totals_table)

        if final_bill.terms_text:
            story.append(
                Paragraph("TERMS AND CONDITIONS", heading_style)
            )
            story.append(
                Paragraph(
                    safe_text(final_bill.terms_text).replace("\n", "<br/>"),
                    small_style,
                )
            )

        story.append(Spacer(1, 20))

        story.append(
            Paragraph(
                "This final bill contains only customer-approved items "
                "that have been verified by the workshop advisor.",
                small_style,
            )
        )

        document.build(story)

        buffer.seek(0)

        filename = (
            f"{final_bill.bill_number.replace('/', '-')}.pdf"
        )

        return FileResponse(
            buffer,
            as_attachment=True,
            filename=filename,
            content_type="application/pdf",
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



class EstimatePDFView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrAdvisor]

    def get(self, request, estimate_id):
        estimate = get_object_or_404(
            Estimate.objects.select_related(
                "job_card__customer",
                "job_card__vehicle__vehicle_model__make",
            ).prefetch_related(
                "items__decision_logs",
                "complaints",
            ),
            pk=estimate_id,
        )

        job_card = estimate.job_card
        customer = job_card.customer
        vehicle = job_card.vehicle
        vehicle_model = vehicle.vehicle_model
        settings = WorkshopSettings.objects.first()

        buffer = BytesIO()

        document = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=18 * mm,
            leftMargin=18 * mm,
            topMargin=18 * mm,
            bottomMargin=18 * mm,
            title=f"Estimate {estimate.estimate_number}",
            author="ServiceBay",
        )

        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            "EstimateTitle",
            parent=styles["Title"],
            fontSize=19,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#17365D"),
            spaceAfter=8,
        )

        heading_style = ParagraphStyle(
            "EstimateHeading",
            parent=styles["Heading2"],
            fontSize=11,
            textColor=colors.HexColor("#17365D"),
            spaceBefore=12,
            spaceAfter=6,
        )

        normal_style = ParagraphStyle(
            "EstimateNormal",
            parent=styles["Normal"],
            fontSize=8,
            leading=12,
        )

        small_style = ParagraphStyle(
            "EstimateSmall",
            parent=normal_style,
            fontSize=7,
            leading=9,
        )

        def safe_text(value):
            return escape(str(value or ""))

        def money(value):
            return f"Rs. {Decimal(str(value or 0)):,.2f}"

        story = []

        # Workshop details
        workshop_name = (
            settings.workshop_name
            if settings
            else "ServiceBay Workshop"
        )

        story.append(
            Paragraph(safe_text(workshop_name), title_style)
        )

        if settings:
            if settings.address:
                story.append(
                    Paragraph(
                        safe_text(settings.address),
                        normal_style,
                    )
                )

            contact_parts = []

            if settings.phone:
                contact_parts.append(
                    f"Phone: {safe_text(settings.phone)}"
                )

            if settings.email:
                contact_parts.append(
                    f"Email: {safe_text(settings.email)}"
                )

            if contact_parts:
                story.append(
                    Paragraph(
                        " | ".join(contact_parts),
                        normal_style,
                    )
                )

        story.append(Spacer(1, 12))

        # Estimate heading
        story.append(
            Paragraph("ESTIMATE", title_style)
        )

        estimate_details = [
            ["Estimate Number", safe_text(estimate.estimate_number)],
            ["Version", str(estimate.version)],
            ["Date", estimate.created_at.strftime("%d %b %Y, %I:%M %p")],
            ["Status", safe_text(estimate.get_status_display())],
            ["Job Card", safe_text(job_card.job_card_number)],
        ]

        details_table = Table(
            estimate_details,
            colWidths=[38 * mm, 130 * mm],
        )

        details_table.setStyle(
            TableStyle([
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EAF0F6")),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CCCCCC")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ])
        )

        story.append(details_table)

        # Customer details
        story.append(
            Paragraph("CUSTOMER DETAILS", heading_style)
        )

        customer_details = [
            ["Name", safe_text(customer.name)],
            ["Phone", safe_text(customer.phone)],
            ["Alternate Phone", safe_text(customer.alternate_phone)],
            ["Email", safe_text(customer.email)],
            ["Address", safe_text(customer.address)],
        ]

        customer_table = Table(
            customer_details,
            colWidths=[38 * mm, 130 * mm],
        )

        customer_table.setStyle(
            TableStyle([
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ])
        )

        story.append(customer_table)

        # Vehicle details
        story.append(
            Paragraph("VEHICLE DETAILS", heading_style)
        )

        vehicle_details = [
            ["Registration Number", safe_text(vehicle.registration_number)],
            [
                "Make / Model",
                safe_text(
                    f"{vehicle_model.make.name} / {vehicle_model.name}"
                ),
            ],
            ["Vehicle Segment", safe_text(vehicle_model.get_vehicle_segment_display())],
            ["Odometer Reading", f"{job_card.odometer_reading:,} km"],
            ["Fuel Level", f"{job_card.fuel_level_percent}%"],
        ]

        vehicle_table = Table(
            vehicle_details,
            colWidths=[38 * mm, 130 * mm],
        )

        vehicle_table.setStyle(
            TableStyle([
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ])
        )

        story.append(vehicle_table)

        # Customer complaints snapshot
        story.append(
            Paragraph("CUSTOMER COMPLAINTS", heading_style)
        )

        complaints = list(estimate.complaints.all())

        if complaints:
            complaint_data = [["#", "Complaint"]]

            for index, complaint in enumerate(complaints, start=1):
                complaint_text = safe_text(complaint.complaint_name)

                if complaint.malayalam_name:
                    complaint_text += (
                        "<br/>"
                        + safe_text(complaint.malayalam_name)
                    )

                complaint_data.append([
                    str(index),
                    Paragraph(complaint_text, small_style),
                ])

            complaint_table = Table(
                complaint_data,
                colWidths=[12 * mm, 156 * mm],
                repeatRows=1,
            )

            complaint_table.setStyle(
                TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ])
            )

            story.append(complaint_table)
        else:
            story.append(
                Paragraph("No complaint records available.", normal_style)
            )

        # Estimate item snapshots with customer decisions
        story.append(
            Paragraph("ESTIMATE SERVICES AND PARTS", heading_style)
        )

        item_data = [[
            "#",
            "Type",
            "Description",
            "Qty",
            "Unit Price",
            "Tax %",
            "Decision",
            "Line Total",
        ]]

        for index, item in enumerate(estimate.items.all(), start=1):
            decisions = list(item.decision_logs.all())

            decision_label = (
                decisions[-1].get_decision_display()
                if decisions
                else "Pending"
            )
            item_data.append([
                str(index),
                safe_text(item.get_item_type_display()),
                Paragraph(safe_text(item.description), small_style),
                str(item.quantity),
                money(item.unit_price),
                f"{item.tax_percentage}%",
                safe_text(decision_label),
                money(item.line_total),
            ])

        items_table = Table(
            item_data,
            colWidths=[
                7 * mm,
                16 * mm,
                48 * mm,
                12 * mm,
                23 * mm,
                14 * mm,
                22 * mm,
                26 * mm,
            ],
            repeatRows=1,
        )

        items_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 7),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (3, 1), (-1, -1), "RIGHT"),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ])
        )

        story.append(items_table)
        # Advised work not included in the estimate
        story.append(
            Paragraph("ADVISED / NOT APPROVED WORK", heading_style)
        )

        advised_work = list(
            job_card.work_items.exclude(
                consent_status=JobWorkItem.ConsentStatus.APPROVED
            ).select_related("service_item")
        )

        advised_parts = list(
            job_card.part_items.filter(
                is_selected=True,
            ).exclude(
                consent_status=JobPartItem.ConsentStatus.APPROVED
            ).select_related("part")
        )

        advised_data = [
            ["Type", "Description", "Qty", "Consent Status"]
        ]

        for item in advised_work:
            advised_data.append([
                "Service",
                Paragraph(safe_text(item.service_item.name), small_style),
                str(item.quantity),
                safe_text(item.get_consent_status_display()),
            ])

        for item in advised_parts:
            advised_data.append([
                "Part",
                Paragraph(safe_text(item.part.name), small_style),
                str(item.quantity),
                safe_text(item.get_consent_status_display()),
            ])

        if len(advised_data) > 1:
            advised_table = Table(
                advised_data,
                colWidths=[
                    25 * mm,
                    85 * mm,
                    20 * mm,
                    48 * mm,
                ],
                repeatRows=1,
            )

            advised_table.setStyle(
                TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#666666")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ])
            )

            story.append(advised_table)
        else:
            story.append(
                Paragraph("No pending, declined, or deferred work.", normal_style)
            )
        

        # Revised estimate totals
        story.append(Spacer(1, 12))

        revised_totals = estimate.get_revised_totals()

        totals_data = [
            ["Original Grand Total", money(estimate.grand_total)],
            ["Revised Subtotal", money(revised_totals["subtotal"])],
            ["Discount", money(revised_totals["discount_total"])],
            ["Tax", money(revised_totals["tax_total"])],
            ["Revised Grand Total", money(revised_totals["grand_total"])],
        ]

        totals_table = Table(
            totals_data,
            colWidths=[48 * mm, 45 * mm],
            hAlign="RIGHT",
        )

        totals_table.setStyle(
            TableStyle([
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("FONTNAME", (0, 4), (-1, 4), "Helvetica-Bold"),
                ("BACKGROUND", (0, 4), (-1, 4), colors.HexColor("#EAF0F6")),
                ("ALIGN", (1, 0), (1, -1), "RIGHT"),
                ("LINEABOVE", (0, 4), (-1, 4), 1, colors.HexColor("#17365D")),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ])
        )

        story.append(totals_table)

        story.append(Spacer(1, 20))

        story.append(
            Paragraph(
                "This document is generated from the saved estimate version. "
                "Only the services and parts listed above are included in "
                "this estimate.",
                small_style,
            )
        )

        document.build(story)

        buffer.seek(0)

        filename = (
            f"{estimate.estimate_number}-v{estimate.version}.pdf"
        )

        return FileResponse(
            buffer,
            as_attachment=True,
            filename=filename,
            content_type="application/pdf",
        )

class PublicFinalBillDetailView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request, public_token):
        final_bill = get_object_or_404(
            FinalBill.objects.select_related(
                "job_card__customer",
                "job_card__vehicle__vehicle_model__make",
                "estimate",
            ).prefetch_related("items"),
            public_token=public_token,
        )

        if final_bill.status != FinalBill.Status.SENT:
            raise ValidationError(
                "This final bill is not available for customer viewing."
            )

        serializer = PublicFinalBillSerializer(
            final_bill,
            context={"request": request},
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK,
        )

class PublicEstimateDetailView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get_estimate(self, public_token, lock=False):
        queryset = Estimate.objects.prefetch_related(
            "items__decision_logs"
        )

        if lock:
            queryset = queryset.select_for_update()

        return get_object_or_404(
            queryset,
            public_token=public_token,
        )

    def get(self, request, public_token):
        estimate = self.get_estimate(public_token)

        if estimate.status not in [
            Estimate.Status.SENT,
            Estimate.Status.APPROVED,
            Estimate.Status.DECLINED,
        ]:
            raise ValidationError(
                "This estimate is no longer available for customer review."
            )

        return Response(
            PublicEstimateSerializer(estimate).data,
            status=status.HTTP_200_OK,
        )

    def post(self, request, public_token):
        item_id = request.data.get("item_id")
        decision = request.data.get("decision")
        customer_name = request.data.get("customer_name")
        notes = request.data.get("notes", "")

        if decision not in [
            EstimateItemDecisionLog.Decision.APPROVED,
            EstimateItemDecisionLog.Decision.DECLINED,
        ]:
            raise ValidationError({
                "decision": "Decision must be APPROVED or DECLINED."
            })

        if (
            not isinstance(item_id, int)
            or isinstance(item_id, bool)
            or item_id <= 0
        ):
            raise ValidationError({
                "item_id": "A valid estimate item ID is required."
            })

        if not isinstance(customer_name, str) or not customer_name.strip():
            raise ValidationError({
                "customer_name": "Customer name is required."
            })

        customer_name = customer_name.strip()

        if len(customer_name) > 150:
            raise ValidationError({
                "customer_name": "Customer name cannot exceed 150 characters."
            })

        if not isinstance(notes, str):
            raise ValidationError({
                "notes": "Notes must be text."
            })

        with transaction.atomic():
            estimate = self.get_estimate(
                public_token,
                lock=True,
            )

            if estimate.status != Estimate.Status.SENT:
                raise ValidationError(
                    "Only sent estimates can receive customer decisions."
                )

            estimate_item = get_object_or_404(
                EstimateItem.objects.select_for_update(),
                pk=item_id,
                estimate=estimate,
            )

            if EstimateItemDecisionLog.objects.filter(
                estimate_item=estimate_item,
            ).exists():
                raise ValidationError({
                    "decision": "A decision has already been recorded for this item."
                })

            if estimate_item.item_type == "WORK":
                if not estimate_item.job_work_item_id:
                    raise ValidationError({
                        "item": "The source work item is no longer available."
                    })

                source_item = get_object_or_404(
                    JobWorkItem.objects.select_for_update(),
                    pk=estimate_item.job_work_item_id,
                    job_card=estimate.job_card,
                )

                unit_price = source_item.labour_rate
                item_type = ConsentLog.ItemType.WORK

            elif estimate_item.item_type == "PART":
                if not estimate_item.job_part_item_id:
                    raise ValidationError({
                        "item": "The source part item is no longer available."
                    })

                source_item = get_object_or_404(
                    JobPartItem.objects.select_for_update(),
                    pk=estimate_item.job_part_item_id,
                    job_card=estimate.job_card,
                )

                unit_price = source_item.unit_price
                item_type = ConsentLog.ItemType.PART

            else:
                raise ValidationError({
                    "item": "Invalid estimate item type."
                })

            EstimateItemDecisionLog.objects.create(
                estimate_item=estimate_item,
                decision=decision,
                customer_name=customer_name,
                notes=notes,
                customer_ip=request.META.get("REMOTE_ADDR"),
            )

            previous_round = ConsentLog.objects.filter(
                job_card=estimate.job_card,
                **(
                    {"work_item": source_item}
                    if item_type == ConsentLog.ItemType.WORK
                    else {"part_item": source_item}
                ),
            ).aggregate(
                max_round=Max("consent_round")
            )["max_round"]

            ConsentLog.objects.create(
                job_card=estimate.job_card,
                item_type=item_type,
                work_item=(
                    source_item
                    if item_type == ConsentLog.ItemType.WORK
                    else None
                ),
                part_item=(
                    source_item
                    if item_type == ConsentLog.ItemType.PART
                    else None
                ),
                decision=decision,
                consent_channel=ConsentLog.ConsentChannel.ONLINE,
                consenting_person=customer_name,
                customer_ip=request.META.get("REMOTE_ADDR"),
                consent_round=(previous_round or 0) + 1,
                quantity=estimate_item.quantity,
                unit_price=estimate_item.unit_price,
                discount_amount=estimate_item.discount_amount,
                notes=notes,
            )

            source_item.consent_status = decision
            source_item.save(
                update_fields=["consent_status", "updated_at"]
            )

            remaining_items = estimate.items.exclude(
                decision_logs__isnull=False
            ).exists()

            if not remaining_items:
                has_approved_item = estimate.items.filter(
                    decision_logs__decision=(
                        EstimateItemDecisionLog.Decision.APPROVED
                    )
                ).exists()

                estimate.status = (
                    Estimate.Status.APPROVED
                    if has_approved_item
                    else Estimate.Status.DECLINED
                )

                estimate.save(
                    update_fields=["status", "updated_at"]
                )

        estimate = self.get_estimate(public_token)

        return Response(
            PublicEstimateSerializer(estimate).data,
            status=status.HTTP_200_OK,
        )
