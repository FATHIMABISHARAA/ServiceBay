
from rest_framework import serializers
from .models import (
    AuditLog,
    WorkshopSettings,
    Customer,
    ServiceCategory,
    ServiceItem,
    ServiceItemPrice,
)

class WorkshopSettingsSerializer(serializers.ModelSerializer):

    class Meta:
        model = WorkshopSettings
        fields = [
            "id",
            "workshop_name",
            "phone",
            "email",
            "address",
            "opening_time",
            "closing_time",
            "financial_year",
            "tax_percentage",
            "updated_at",
        ]
        read_only_fields = ["id", "updated_at"]

    def validate(self, attrs):
        opening_time = attrs.get(
            "opening_time",
            getattr(self.instance, "opening_time", None),
        )

        closing_time = attrs.get(
            "closing_time",
            getattr(self.instance, "closing_time", None),
        )

        if opening_time and closing_time:
            if closing_time <= opening_time:
                raise serializers.ValidationError({
                    "closing_time": "Closing time must be later than opening time."
                })

        return attrs


class AuditLogSerializer(serializers.ModelSerializer):

    actor_username = serializers.CharField(
        source="actor.username",
        read_only=True,
        allow_null=True,
    )

    action_display = serializers.CharField(
        source="get_action_display",
        read_only=True,
    )

    class Meta:
        model = AuditLog
        fields = [
            "id",
            "actor",
            "actor_username",
            "action",
            "action_display",
            "target_type",
            "target_id",
            "description",
            "metadata",
            "created_at",
        ]
        read_only_fields = fields

class CustomerSerializer(serializers.ModelSerializer):

    class Meta:
        model = Customer

        fields = [
            "id",
            "name",
            "phone",
            "alternate_phone",
            "email",
            "address",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]



class ServiceCategorySerializer(serializers.ModelSerializer):

    class Meta:
        model = ServiceCategory
        fields = [
            "id",
            "name",
            "icon_reference",
            "sort_order",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]

class ServiceItemPriceSerializer(serializers.ModelSerializer):

    vehicle_segment_display = serializers.CharField(
        source="get_vehicle_segment_display",
        read_only=True,
    )

    class Meta:
        model = ServiceItemPrice
        fields = [
            "id",
            "vehicle_segment",
            "vehicle_segment_display",
            "labour_rate",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]


class ServiceItemSerializer(serializers.ModelSerializer):

    category_name = serializers.CharField(
        source="category.name",
        read_only=True,
    )

    vehicle_prices = ServiceItemPriceSerializer(
        many=True,
        required=False,
    )

    class Meta:
        model = ServiceItem
        fields = [
            "id",
            "category",
            "category_name",
            "code",
            "name",
            "malayalam_name",
            "sac_code",
            "tax_percentage",
            "standard_hours",
            "requires_parts",
            "is_common",
            "sort_order",
            "is_active",
            "vehicle_prices",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]

    def create(self, validated_data):
        vehicle_prices_data = validated_data.pop(
            "vehicle_prices",
            [],
        )

        service_item = ServiceItem.objects.create(
            **validated_data
        )

        for price_data in vehicle_prices_data:
            ServiceItemPrice.objects.create(
                service_item=service_item,
                **price_data,
            )

        return service_item

    def update(self, instance, validated_data):
        vehicle_prices_data = validated_data.pop(
            "vehicle_prices",
            None,
        )

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()

        if vehicle_prices_data is not None:
            for price_data in vehicle_prices_data:
                ServiceItemPrice.objects.update_or_create(
                    service_item=instance,
                    vehicle_segment=price_data["vehicle_segment"],
                    defaults={
                        "labour_rate": price_data["labour_rate"],
                    },
                )

        return instance
