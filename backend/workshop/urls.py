from django.urls import path

from .views import (
    WorkshopSettingsView,
    AuditLogListView,
    CustomerListCreateView,
    CustomerDetailView,
    ServiceCategoryListCreateView,
    ServiceCategoryDetailView,
    ServiceCategoryDeleteView,
    ServiceItemListCreateView,
    ServiceItemDetailView,
    ServiceItemDeleteView,
)

urlpatterns = [
    path("settings/", WorkshopSettingsView.as_view(), name="workshop-settings"),
    path("audit-logs/", AuditLogListView.as_view(), name="audit-logs"),

    path("customers/", CustomerListCreateView.as_view(), name="customer-list-create"),
    path("customers/<int:pk>/", CustomerDetailView.as_view(), name="customer-detail"),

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
]