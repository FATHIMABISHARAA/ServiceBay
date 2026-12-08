
from django.contrib.auth import get_user_model, password_validation
from django.core.exceptions import ValidationError as DjangoValidationError

from rest_framework import serializers


User = get_user_model()


class StaffSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        required=False,
        min_length=8,
        trim_whitespace=False,
    )

    class Meta:
        model = User

        fields = [
            "id",
            "username",
            "phone_number",

            "first_name",
            "last_name",
            "email",
            "role",
            "phone_number",
            "max_discount_percentage",
            "is_active",
            "password",
        ]

        read_only_fields = ["id"]

    def validate_role(self, value):
        allowed_roles = [
            User.Role.ADVISOR,
            User.Role.TECHNICIAN,
        ]

        if value not in allowed_roles:
            raise serializers.ValidationError(
                "Only Advisor and Technician roles can be assigned here."
            )

        return value

    def validate_password(self, value):
        try:
            password_validation.validate_password(
                value,
                user=self.instance,
            )
        except DjangoValidationError as error:
            raise serializers.ValidationError(error.messages)

        return value

    def create(self, validated_data):
        password = validated_data.pop("password", None)

        if not password:
            raise serializers.ValidationError({
                "password": "Password is required when creating a staff account."
            })

        user = User.objects.create_user(
            password=password,
            **validated_data,
        )

        return user

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)

        for field, value in validated_data.items():
            setattr(instance, field, value)

        if password:
            instance.set_password(password)

        instance.save()

        return instance
    def validate_phone_number(self, value):
        if not value:
            return None

        value = value.strip()

        if not value.isdigit() or not 10 <= len(value) <= 15:
            raise serializers.ValidationError(
                "Enter a valid phone number containing 10 to 15 digits."
            )

        queryset = User.objects.filter(phone_number=value)

        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)

        if queryset.exists():
            raise serializers.ValidationError(
                "This phone number is already assigned to another staff member."
            )

        return value
