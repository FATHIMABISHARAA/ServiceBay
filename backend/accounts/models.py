
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class User(AbstractUser):

    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        ADVISOR = "ADVISOR", "Advisor"
        TECHNICIAN = "TECHNICIAN", "Technician"

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.ADVISOR,
    )

    max_discount_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100),
        ],
    )

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
