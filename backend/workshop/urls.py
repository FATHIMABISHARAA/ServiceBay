from django.urls import path

from .views import (
    WorkshopSettingsView,
    AuditLogListView,
    ServiceCategoryListCreateView,
    ServiceCategoryDetailView,
    ServiceCategoryDeleteView,
    ServiceItemListCreateView,
    ServiceItemDetailView,
    ServiceItemDeleteView,
    PartListCreateView,
    PartDetailView,
    PartDeleteView,
    VehicleMakeListCreateView,
    VehicleMakeDetailView,
    VehicleMakeDeleteView,
    VehicleModelListCreateView,
    VehicleModelDetailView,
    VehicleModelDeleteView,
    ComplaintCategoryListCreateView,
    ComplaintCategoryDetailView,
    ComplaintCategoryDeleteView,
    ComplaintItemListCreateView,
    ComplaintItemDetailView,
    ComplaintItemDeleteView,
    ComplaintServiceMapListCreateView,
    ComplaintServiceMapDetailView,
    ComplaintServiceMapDeleteView,
    ServicePartKitListCreateView,
    ServicePartKitDetailView,
    ServicePartKitDeleteView,
    ServicePackageListCreateView,
    ServicePackageDetailView,
    ServicePackageDeleteView,
    ServicePackageItemListCreateView,
    ServicePackageItemDetailView,
    ServicePackageItemDeleteView,
    CustomerListCreateView,
    CustomerDetailView,
    CustomerDeleteView,
    VehicleListCreateView,
    VehicleDetailView,
    VehicleDeleteView,
    CompleteJobCardReceivingView,
    JobCardListCreateView,
    JobCardDetailView,
    JobPhotoListCreateView,
    JobWorkItemListCreateView,
    ApplyServicePackageView,
    JobPartItemListCreateView,
    OptionalKitPartSelectionView,

    JobItemConsentView,
    EstimateGenerateView,
    FinalBillGenerateView,
    FinalBillListView,
    FinalBillSendView,
    FinalBillPDFView,
    PublicFinalBillDetailView,
    PublicEstimateDetailView,

    EstimateSendView,
    EstimateListView,
    EstimatePDFView,
    JobWorkItemDetailView,
    ConsentRequestCreateView,
    PublicConsentRequestDetailView,
    TechnicianJobCardListView,
    TechnicianFindingCreateView,
    TechnicianWorkSubmitView,
    
    AdvisorReviewTechnicianFindingView,
    AdvisorReviewTechnicianWorkView,
    TechnicianRepairStartView,
    TechnicianRepairSubmitView,
    AdvisorRepairReviewView,



)

urlpatterns = [
    path("settings/", WorkshopSettingsView.as_view(), name="workshop-settings"),
    path("audit-logs/", AuditLogListView.as_view(), name="audit-logs"),

        # Customers
    path(
        "customers/",
        CustomerListCreateView.as_view(),
        name="customer-list-create",
    ),

    path(
        "customers/<int:pk>/",
        CustomerDetailView.as_view(),
        name="customer-detail",
    ),

    path(
        "customers/<int:pk>/delete/",
        CustomerDeleteView.as_view(),
        name="customer-delete",
    ),

    # Vehicles
    path(
        "vehicles/",
        VehicleListCreateView.as_view(),
        name="vehicle-list-create",
    ),

    path(
        "vehicles/<int:pk>/",
        VehicleDetailView.as_view(),
        name="vehicle-detail",
    ),

    path(
        "vehicles/<int:pk>/delete/",
        VehicleDeleteView.as_view(),
        name="vehicle-delete",
    ),

            # Service Categories
    path(
        "service-categories/",
        ServiceCategoryListCreateView.as_view(),
        name="service-category-list-create",
    ),

    path(
        "service-categories/<int:pk>/",
        ServiceCategoryDetailView.as_view(),
        name="service-category-detail",
    ),

    path(
        "service-categories/<int:pk>/delete/",
        ServiceCategoryDeleteView.as_view(),
        name="service-category-delete",
    ),
        # Service Items
    path(
        "service-items/",
        ServiceItemListCreateView.as_view(),
        name="service-item-list-create",
    ),

    path(
        "service-items/<int:pk>/",
        ServiceItemDetailView.as_view(),
        name="service-item-detail",
    ),

    path(
        "service-items/<int:pk>/delete/",
        ServiceItemDeleteView.as_view(),
        name="service-item-delete",
    ),
        # Parts
    path(
        "parts/",
        PartListCreateView.as_view(),
        name="part-list-create",
    ),

    path(
        "parts/<int:pk>/",
        PartDetailView.as_view(),
        name="part-detail",
    ),

    path(
        "parts/<int:pk>/delete/",
        PartDeleteView.as_view(),
        name="part-delete",
    ),
        # Vehicle Makes
    path(
        "vehicle-makes/",
        VehicleMakeListCreateView.as_view(),
        name="vehicle-make-list-create",
    ),

    path(
        "vehicle-makes/<int:pk>/",
        VehicleMakeDetailView.as_view(),
        name="vehicle-make-detail",
    ),

    path(
        "vehicle-makes/<int:pk>/delete/",
        VehicleMakeDeleteView.as_view(),
        name="vehicle-make-delete",
    ),
        # Vehicle Models
    path(
        "vehicle-models/",
        VehicleModelListCreateView.as_view(),
        name="vehicle-model-list-create",
    ),

    path(
        "vehicle-models/<int:pk>/",
        VehicleModelDetailView.as_view(),
        name="vehicle-model-detail",
    ),

    path(
        "vehicle-models/<int:pk>/delete/",
        VehicleModelDeleteView.as_view(),
        name="vehicle-model-delete",
    ),
        # Complaint Categories
    path(
        "complaint-categories/",
        ComplaintCategoryListCreateView.as_view(),
        name="complaint-category-list-create",
    ),

    path(
        "complaint-categories/<int:pk>/",
        ComplaintCategoryDetailView.as_view(),
        name="complaint-category-detail",
    ),

    path(
        "complaint-categories/<int:pk>/delete/",
        ComplaintCategoryDeleteView.as_view(),
        name="complaint-category-delete",
    ),

    # Complaint Items
    path(
        "complaint-items/",
        ComplaintItemListCreateView.as_view(),
        name="complaint-item-list-create",
    ),

    path(
        "complaint-items/<int:pk>/",
        ComplaintItemDetailView.as_view(),
        name="complaint-item-detail",
    ),

    path(
        "complaint-items/<int:pk>/delete/",
        ComplaintItemDeleteView.as_view(),
        name="complaint-item-delete",
    ),

    # Complaint Service Mappings
    path(
        "complaint-service-maps/",
        ComplaintServiceMapListCreateView.as_view(),
        name="complaint-service-map-list-create",
    ),

    path(
        "complaint-service-maps/<int:pk>/",
        ComplaintServiceMapDetailView.as_view(),
        name="complaint-service-map-detail",
    ),

    path(
        "complaint-service-maps/<int:pk>/delete/",
        ComplaintServiceMapDeleteView.as_view(),
        name="complaint-service-map-delete",
    ),
    path(
    "service-part-kits/",
    ServicePartKitListCreateView.as_view(),
    name="service-part-kit-list-create",
    ),

    path(
        "service-part-kits/<int:pk>/",
        ServicePartKitDetailView.as_view(),
        name="service-part-kit-detail",
    ),

    path(
        "service-part-kits/<int:pk>/delete/",
        ServicePartKitDeleteView.as_view(),
        name="service-part-kit-delete",
    ),
    # Service Packages
    path(
        "service-packages/",
        ServicePackageListCreateView.as_view(),
    ),
    path(
        "service-packages/<int:pk>/",
        ServicePackageDetailView.as_view(),
    ),
    path(
        "service-packages/<int:pk>/delete/",
        ServicePackageDeleteView.as_view(),
    ),

    # Service Package Items
    path(
        "service-package-items/",
        ServicePackageItemListCreateView.as_view(),
    ),
    path(
        "service-package-items/<int:pk>/",
        ServicePackageItemDetailView.as_view(),
    ),
    path(
        "service-package-items/<int:pk>/delete/",
        ServicePackageItemDeleteView.as_view(),
    ),

    path(
    "job-cards/",
    JobCardListCreateView.as_view(),
    name="job-card-list-create",
    ),

    path(
        "job-cards/<int:pk>/",
        JobCardDetailView.as_view(),
        name="job-card-detail",
    ),
    path(
        "job-cards/<int:job_card_id>/photos/",
        JobPhotoListCreateView.as_view(),
        name="job-card-photos",
    ),
    path(
        "job-cards/<int:job_card_id>/complete-receiving/",
        CompleteJobCardReceivingView.as_view(),
        name="job-card-complete-receiving",
    ),

    path(
        "job-cards/<int:job_card_id>/work-items/",
        JobWorkItemListCreateView.as_view(),
        name="job-work-items",
    ),

    path(
        "job-cards/<int:job_card_id>/apply-service-package/",
        ApplyServicePackageView.as_view(),
        name="apply-service-package",
    ),
    path(
        "job-cards/<int:job_card_id>/work-items/<int:item_id>/",
        JobWorkItemDetailView.as_view(),
        name="job-work-item-detail",
    ),
    path(
        "job-cards/<int:job_card_id>/part-items/",
        JobPartItemListCreateView.as_view(),
        name="job-part-items",
    ),

    path(
        "job-cards/<int:job_card_id>/part-items/<int:item_id>/selection/",
        OptionalKitPartSelectionView.as_view(),
        name="optional-kit-part-selection",
    ),
    
    
    path(
        "job-cards/<int:job_card_id>/<str:item_type>/<int:item_id>/consent/",
        JobItemConsentView.as_view(),
        name="job-item-consent",
    ),
    path(
        "job-cards/<int:job_card_id>/consent-requests/",
        ConsentRequestCreateView.as_view(),
        name="create-consent-request",
    ),
    path(
        "job-cards/<int:job_card_id>/generate-estimate/",
        EstimateGenerateView.as_view(),
        name="generate-estimate",
        ),

    path(
        "job-cards/<int:job_card_id>/final-bill/",
        FinalBillGenerateView.as_view(),
        name="final-bill-generate",
    ),
    path(
        "final-bills/",
        FinalBillListView.as_view(),
        name="final-bill-list",
    ),
    path(
        "final-bills/<int:final_bill_id>/send/",
        FinalBillSendView.as_view(),
        name="final-bill-send",
    ),
    path(
        "final-bills/<int:final_bill_id>/pdf/",
        FinalBillPDFView.as_view(),
        name="final-bill-pdf",
    ),
    path(
        "public/estimates/<uuid:public_token>/",
        PublicEstimateDetailView.as_view(),
        name="public-estimate-detail",
    ),
    path(
        "public/final-bills/<uuid:public_token>/",
        PublicFinalBillDetailView.as_view(),
        name="public-final-bill-detail",
    ),
    path(
        "estimates/<int:estimate_id>/send/",
        EstimateSendView.as_view(),
        name="estimate-send",
    ),

    path(
        "estimates/<int:estimate_id>/pdf/",
        EstimatePDFView.as_view(),
        name="estimate-pdf",
    ),
    path(
        "estimates/",
        EstimateListView.as_view(),
        name="estimate-list",
    ),
    path(
    "public/consent/<uuid:token>/",
    PublicConsentRequestDetailView.as_view(),
    name="public-consent-detail",
),
        # Technician endpoints
    path(
        "technician/job-cards/",
        TechnicianJobCardListView.as_view(),
        name="technician-job-card-list",
    ),
    path(
        "technician/job-cards/<int:job_card_id>/repair-items/<str:item_type>/<int:item_id>/start/",
        TechnicianRepairStartView.as_view(),
        name="technician-repair-start",
    ),
    path(
        "technician/job-cards/<int:job_card_id>/repair-items/<str:item_type>/<int:item_id>/submit/",
        TechnicianRepairSubmitView.as_view(),
        name="technician-repair-submit",
    ),
    path(
        "technician/job-cards/<int:job_card_id>/findings/",
        TechnicianFindingCreateView.as_view(),
        name="technician-finding-create",
    ),
    path(
        "technician/job-cards/<int:job_card_id>/submit/",
        TechnicianWorkSubmitView.as_view(),
        name="technician-work-submit",
    ),
       
    path(
        "job-cards/<int:job_card_id>/work-items/<int:item_id>/review/",
        AdvisorReviewTechnicianFindingView.as_view(),
        name="review-technician-finding",
    ),

    path(
        "job-cards/<int:job_card_id>/technician-review/",
        AdvisorReviewTechnicianWorkView.as_view(),
        name="review-technician-work",
    ),
    path(
        "job-cards/<int:job_card_id>/repair-items/<str:item_type>/<int:item_id>/review/",
        AdvisorRepairReviewView.as_view(),
        name="advisor-repair-review",
    ),
]
