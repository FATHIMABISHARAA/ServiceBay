from django.contrib.auth import get_user_model
from rest_framework import generics
from .serializers import StaffSerializer
from .permissions import IsAdmin

User = get_user_model()


from django.shortcuts import render
from django.views.decorators.csrf import csrf_protect
# Create your views here.

from django.contrib.auth import authenticate, login, logout
from django.middleware.csrf import get_token

from rest_framework import status
from rest_framework.decorators import (
    api_view,
    permission_classes,
)
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response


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

    username = request.data.get("username")
    password = request.data.get("password")

    if not username or not password:
        return Response(
            {
                "success": False,
                "message": "Username and password are required.",
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    user = authenticate(
        request,
        username=username,
        password=password,
    )

    if user is None:
        return Response(
            {
                "success": False,
                "message": "Invalid username or password.",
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

    if user.role not in ["ADMIN", "ADVISOR", "TECHNICIAN"]:
        return Response(
            {
                "success": False,
                "message": "You are not authorized to access ServiceBay.",
            },
            status=status.HTTP_403_FORBIDDEN,
        )

    login(request, user)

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
            is_superuser=False
        ).order_by("id")


class StaffDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = StaffSerializer
    permission_classes = [IsAdmin]
    queryset = User.objects.filter(
        is_superuser=False
    )

    http_method_names = [
        "get",
        "put",
        "patch",
        "head",
        "options",
    ]
