
from django.contrib.auth import get_user_model
from django.contrib.auth import authenticate, login, logout
from django.middleware.csrf import get_token

from django.views.decorators.csrf import csrf_protect

from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .serializers import StaffSerializer
from .permissions import IsAdmin

from workshop.audit import record_audit_log


User = get_user_model()


@api_view(["GET"])
@permission_classes([AllowAny])
def csrf_token(request):
    token = get_token(request)

    return Response({
        "success": True,
        "message": "CSRF token generated.",
        "csrfToken": token,
    })


@api_view(["POST"])
@permission_classes([AllowAny])
@csrf_protect
def login_view(request):
    identifier = (
        request.data.get("username")
        or request.data.get("identifier")
        or ""
    ).strip()

    password = request.data.get("password")

    if not identifier or not password:
        return Response(
            {
                "success": False,
                "message": "Username or phone number and password are required.",
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Check whether the identifier is a registered phone number.
    phone_user = User.objects.filter(
        phone_number=identifier
    ).first()

    # If it is a phone number, authenticate using that user's username.
    login_username = (
        phone_user.username if phone_user else identifier
    )

    user = authenticate(
        request,
        username=login_username,
        password=password,
    )

    if user is None:
        return Response(
            {
                "success": False,
                "message": "Invalid username/phone number or password.",
            },
            status=status.HTTP_401_UNAUTHORIZED,
        )

    if not user.is_active:
        return Response(
            {
                "success": False,
                "message": "Your account is inactive.",
            },
            status=status.HTTP_403_FORBIDDEN,
        )

    if user.role not in [
        User.Role.ADMIN,
        User.Role.ADVISOR,
        User.Role.TECHNICIAN,
    ]:
        return Response(
            {
                "success": False,
                "message": "You are not authorized to access ServiceBay.",
            },
            status=status.HTTP_403_FORBIDDEN,
        )

    login(request, user)

    record_audit_log(
        actor=user,
        action="LOGIN",
        description=f"{user.username} logged in.",
        target_type="User",
        target_id=user.id,
    )

    return Response({
        "success": True,
        "message": "Login successful.",
        "user": {
            "id": user.id,
            "username": user.username,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "role": user.role,
        },
    })

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout_view(request):

    user = request.user

    record_audit_log(
        actor=user,
        action="LOGOUT",
        description=f"{user.username} logged out.",
        target_type="User",
        target_id=user.id,
    )

    logout(request)

    return Response({
        "success": True,
        "message": "Logout successful.",
    })


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def current_user(request):

    user = request.user

    return Response({
        "success": True,
        "user": {
            "id": user.id,
            "username": user.username,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "email": user.email,
            "role": user.role,
        },
    })


class StaffListCreateView(generics.ListCreateAPIView):
    serializer_class = StaffSerializer
    permission_classes = [IsAdmin]

    def get_queryset(self):
        return User.objects.filter(
            role__in=[
                User.Role.ADVISOR,
                User.Role.TECHNICIAN,
            ],
            is_superuser=False,
        ).order_by("id")

    def perform_create(self, serializer):
        staff = serializer.save()

        record_audit_log(
            actor=self.request.user,
            action="STAFF_CREATED",
            description=f"Created staff account: {staff.username}",
            target_type="Staff",
            target_id=staff.id,
            metadata={
                "username": staff.username,
                "role": staff.role,
            },
        )


class StaffDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = StaffSerializer
    permission_classes = [IsAdmin]

    queryset = User.objects.filter(
        role__in=[
            User.Role.ADVISOR,
            User.Role.TECHNICIAN,
        ],
        is_superuser=False,
    )

    http_method_names = [
        "get",
        "put",
        "patch",
        "head",
        "options",
    ]

    def perform_update(self, serializer):
        staff = self.get_object()
        previous_active_status = staff.is_active

        staff = serializer.save()

        if previous_active_status and not staff.is_active:
            action = "STAFF_DEACTIVATED"
            description = f"Deactivated staff account: {staff.username}"

        elif not previous_active_status and staff.is_active:
            action = "STAFF_REACTIVATED"
            description = f"Reactivated staff account: {staff.username}"

        else:
            action = "STAFF_UPDATED"
            description = f"Updated staff account: {staff.username}"

        record_audit_log(
            actor=self.request.user,
            action=action,
            description=description,
            target_type="Staff",
            target_id=staff.id,
            metadata={
                "username": staff.username,
                "role": staff.role,
                "previous_active_status": previous_active_status,
                "current_active_status": staff.is_active,
            },
        )
