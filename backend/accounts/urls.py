
from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path("csrf/", views.csrf_token, name="csrf-token"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("me/", views.current_user, name="current-user"),

    # Staff Management
    path(
        "staff/",
        views.StaffListCreateView.as_view(),
        name="staff-list-create",
    ),
    path(
        "staff/<int:pk>/",
        views.StaffDetailView.as_view(),
        name="staff-detail",
    ),
]
