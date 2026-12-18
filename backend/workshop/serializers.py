
from rest_framework import serializers
from .models import (
    AuditLog,
    WorkshopSettings,
    Customer,
    ServiceCategory,
    ServiceItem,
    ServiceItemPrice,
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
    JobWorkItem,
    JobPartItem,
    ConsentLog,
    Estimate,
    EstimateAdvisedItem,
    EstimateComplaint,
    EstimateItem,
    EstimateItemDecisionLog,
    FinalBill,
    FinalBillItem,

    ServicePartKit,
    WorkshopSettings,
)
from django.db import transaction
from django.db.models import Sum
from decimal import Decimal

class WorkshopSettingsSerializer(serializers.ModelSerializer):

    class Meta:
        model = WorkshopSettings
        fields = [
            "id",
            "workshop_name",
            "phone",
            "email",
            "address",
            "logo",
            "gstin",
            "job_number_prefix",
            "estimate_number_prefix",
            "estimate_validity_days",
            "terms_text",
            "auto_approval_enabled",
            "auto_approval_threshold",
            "primary_colour",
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
            "code",
            "name",
            "phone",
            "whatsapp_number",
            "alternate_phone",
            "email",
            "address",
            "gstin",
            "customer_type",
            "is_active",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "code",
            "created_at",
            "updated_at",
        ]


class VehicleSerializer(serializers.ModelSerializer):

    customer_name = serializers.CharField(
        source="customer.name",
        read_only=True,
    )

    customer_phone = serializers.CharField(
        source="customer.phone",
        read_only=True,
    )

    vehicle_model_name = serializers.CharField(
        source="vehicle_model.name",
        read_only=True,
    )

    make_name = serializers.CharField(
        source="vehicle_model.make.name",
        read_only=True,
    )

    vehicle_segment = serializers.CharField(
        source="vehicle_model.vehicle_segment",
        read_only=True,
    )

    vehicle_segment_display = serializers.CharField(
        source="vehicle_model.get_vehicle_segment_display",
        read_only=True,
    )

    class Meta:
        model = Vehicle

        fields = [
            "id",
            "customer",
            "customer_name",
            "customer_phone",
            "vehicle_model",
            "vehicle_model_name",
            "make_name",
            "vehicle_segment",
            "vehicle_segment_display",
            "registration_number",
            "variant",
            "year",
            "fuel_type",
            "transmission",
            "chassis_number",
            "engine_number",
            "current_odometer",
            "colour",
            "is_active",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "customer_name",
            "customer_phone",
            "vehicle_model_name",
            "make_name",
            "vehicle_segment",
            "vehicle_segment_display",
            "created_at",
            "updated_at",
        ]

    def validate_registration_number(self, value):
        normalized = value.upper().replace(" ", "").replace("-", "").strip()
        if not normalized:
            raise serializers.ValidationError("Registration number is required.")
        return normalized

    def validate(self, attrs):
        if "registration_number" in attrs:
            normalized = attrs["registration_number"]
            qs = Vehicle.objects.filter(
                registration_number=normalized,
                is_deleted=False,
            ).select_related("customer")
            if self.instance:
                qs = qs.exclude(pk=self.instance.pk)
            existing = qs.first()
            if existing:
                raise serializers.ValidationError({
                    "registration_number": (
                        f"Vehicle {normalized} is already registered to "
                        f"{existing.customer.name} ({existing.customer.phone})."
                    ),
                    "existing_vehicle_id": existing.id,
                    "existing_customer_id": existing.customer_id,
                    "existing_customer_name": existing.customer.name,
                })

        if self.instance and "customer" in attrs:
            new_customer = attrs["customer"]
            if new_customer.id != self.instance.customer_id:
                request = self.context.get("request")
                user = request.user if request else None
                if not user or (not user.is_superuser and user.role != "ADMIN"):
                    raise serializers.ValidationError({
                        "customer": "Only an Administrator can transfer a vehicle to another customer."
                    })
        return attrs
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

    def validate(self, attrs):
        vehicle_prices = attrs.get("vehicle_prices", [])

        segments = [
            price["vehicle_segment"]
            for price in vehicle_prices
        ]

        if len(segments) != len(set(segments)):
            raise serializers.ValidationError({
                "vehicle_prices": (
                    "Duplicate vehicle segments are not allowed."
                )
            })

        return attrs

    def create(self, validated_data):
        vehicle_prices_data = validated_data.pop(
            "vehicle_prices",
            [],
        )

        request = self.context.get("request")
        user = request.user if request else None

        with transaction.atomic():

            service_item = ServiceItem.objects.create(
                **validated_data
            )

            for price_data in vehicle_prices_data:
                ServiceItemPrice.objects.create(
                    service_item=service_item,
                    created_by=user,
                    **price_data,
                )

        return service_item

    def update(self, instance, validated_data):
        vehicle_prices_data = validated_data.pop(
            "vehicle_prices",
            None,
        )

        request = self.context.get("request")
        user = request.user if request else None

        with transaction.atomic():

            for attr, value in validated_data.items():
                setattr(instance, attr, value)

            instance.save()

            if vehicle_prices_data is not None:

                for price_data in vehicle_prices_data:

                    segment = price_data["vehicle_segment"]

                    existing_price = ServiceItemPrice.objects.filter(
                        service_item=instance,
                        vehicle_segment=segment,
                    ).first()

                    if existing_price:

                        if existing_price.is_deleted:
                            raise serializers.ValidationError({
                                "vehicle_prices": (
                                    f"The {segment} price is soft-deleted "
                                    "and cannot be updated."
                                )
                            })

                        existing_price.labour_rate = (
                            price_data["labour_rate"]
                        )

                        existing_price.save(
                            update_fields=[
                                "labour_rate",
                                "updated_at",
                            ]
                        )

                    else:
                        ServiceItemPrice.objects.create(
                            service_item=instance,
                            created_by=user,
                            **price_data,
                        )

        return instance
class PartSerializer(serializers.ModelSerializer):

    class Meta:
        model = Part

        fields = [
            "id",
            "code",
            "name",
            "part_number",
            "hsn_code",
            "unit_of_measure",
            "selling_price",
            "tax_rate",
            "is_active",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]

class VehicleMakeSerializer(serializers.ModelSerializer):

    class Meta:
        model = VehicleMake

        fields = [
            "id",
            "name",
            "is_active",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]

class VehicleModelSerializer(serializers.ModelSerializer):

    make_name = serializers.CharField(
        source="make.name",
        read_only=True,
    )

    vehicle_segment_display = serializers.CharField(
        source="get_vehicle_segment_display",
        read_only=True,
    )

    class Meta:
        model = VehicleModel

        fields = [
            "id",
            "make",
            "make_name",
            "name",
            "vehicle_segment",
            "vehicle_segment_display",
            "is_active",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]

class ComplaintCategorySerializer(serializers.ModelSerializer):

    class Meta:
        model = ComplaintCategory
        fields = [
            "id",
            "name",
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


class ComplaintItemSerializer(serializers.ModelSerializer):

    category_name = serializers.CharField(
        source="category.name",
        read_only=True,
    )

    class Meta:
        model = ComplaintItem
        fields = [
            "id",
            "category",
            "category_name",
            "name",
            "malayalam_name",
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


class ComplaintServiceMapSerializer(serializers.ModelSerializer):

    complaint_name = serializers.CharField(
        source="complaint_item.name",
        read_only=True,
    )

    service_name = serializers.CharField(
        source="service_item.name",
        read_only=True,
    )

    mapping_type_display = serializers.CharField(
        source="get_mapping_type_display",
        read_only=True,
    )

    class Meta:
        model = ComplaintServiceMap
        fields = [
            "id",
            "complaint_item",
            "complaint_name",
            "service_item",
            "service_name",
            "mapping_type",
            "mapping_type_display",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]

class ServicePartKitSerializer(serializers.ModelSerializer):

    service_item_name = serializers.CharField(
        source="service_item.name",
        read_only=True,
    )

    part_name = serializers.CharField(
        source="part.name",
        read_only=True,
    )

    part_code = serializers.CharField(
        source="part.code",
        read_only=True,
    )

    vehicle_segment_display = serializers.CharField(
        source="get_vehicle_segment_display",
        read_only=True,
    )

    class Meta:
        model = ServicePartKit
        fields = [
            "id",
            "service_item",
            "service_item_name",
            "part",
            "part_name",
            "part_code",
            "quantity",
            "is_optional",
            "vehicle_segment",
            "vehicle_segment_display",
            "is_active",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]

    def validate(self, attrs):

        service_item = attrs.get(
            "service_item",
            getattr(self.instance, "service_item", None),
        )

        part = attrs.get(
            "part",
            getattr(self.instance, "part", None),
        )

        vehicle_segment = attrs.get(
            "vehicle_segment",
            getattr(self.instance, "vehicle_segment", ""),
        ) or ""

        if service_item and (
            not service_item.is_active
            or service_item.is_deleted
        ):
            raise serializers.ValidationError(
                {
                    "service_item": (
                        "Selected service item is inactive or deleted."
                    )
                }
            )

        if part and (
            not part.is_active
            or part.is_deleted
        ):
            raise serializers.ValidationError(
                {
                    "part": "Selected part is inactive or deleted."
                }
            )

        if service_item and part:

            existing_kits = ServicePartKit.objects.filter(
                service_item=service_item,
                part=part,
                vehicle_segment=vehicle_segment,
                is_deleted=False,
            )

            if self.instance:
                existing_kits = existing_kits.exclude(
                    pk=self.instance.pk
                )

            if existing_kits.exists():
                raise serializers.ValidationError(
                    {
                        "part": (
                            "This part is already added "
                            "to the selected service item for this segment."
                        )
                    }
                )

        return attrs

class ServicePackageSerializer(serializers.ModelSerializer):

    class Meta:
        model = ServicePackage
        fields = [
            "id",
            "name",
            "code",
            "description",
            "applicable_segment",
            "fuel_type",
            "odometer_from",
            "odometer_to",
            "is_free_service",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]

    def validate_name(self, value):
        queryset = ServicePackage.objects.filter(
            name__iexact=value,
            is_deleted=False,
        )

        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)

        if queryset.exists():
            raise serializers.ValidationError(
                "A service package with this name already exists."
            )

        return value

class ServicePackageItemSerializer(serializers.ModelSerializer):

    service_package_name = serializers.CharField(
        source="service_package.name",
        read_only=True,
    )

    service_item_name = serializers.CharField(
        source="service_item.name",
        read_only=True,
    )

    class Meta:
        model = ServicePackageItem
        fields = [
            "id",
            "service_package",
            "service_package_name",
            "service_item",
            "service_item_name",
            "quantity",
            "is_pre_ticked",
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

    def validate(self, attrs):
        service_package = attrs.get(
            "service_package",
            getattr(self.instance, "service_package", None),
        )

        service_item = attrs.get(
            "service_item",
            getattr(self.instance, "service_item", None),
        )

        if service_package:
            if service_package.is_deleted:
                raise serializers.ValidationError({
                    "service_package": "Selected service package is deleted."
                })

            if not service_package.is_active:
                raise serializers.ValidationError({
                    "service_package": "Selected service package is inactive."
                })

        if service_item:
            if service_item.is_deleted:
                raise serializers.ValidationError({
                    "service_item": "Selected service item is deleted."
                })

            if not service_item.is_active:
                raise serializers.ValidationError({
                    "service_item": "Selected service item is inactive."
                })

        if service_package and service_item:
            existing_items = ServicePackageItem.objects.filter(
                service_package=service_package,
                service_item=service_item,
                is_deleted=False,
            )

            if self.instance:
                existing_items = existing_items.exclude(
                    pk=self.instance.pk
                )

            if existing_items.exists():
                raise serializers.ValidationError({
                    "service_item": (
                        "This service item is already included "
                        "in the selected package."
                    )
                })

        return attrs

class JobComplaintInputSerializer(serializers.Serializer):
    complaint_item = serializers.IntegerField(
        required=False,
        min_value=1,
    )

    custom_text = serializers.CharField(
        required=False,
        allow_blank=False,
        max_length=200,
        trim_whitespace=True,
    )

    def validate(self, attrs):
        complaint_item_id = attrs.get("complaint_item")
        custom_text = attrs.get("custom_text")

        if bool(complaint_item_id) == bool(custom_text):
            raise serializers.ValidationError(
                "Provide either a complaint item or custom text, not both."
            )

        return attrs


class JobComplaintSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobComplaint
        fields = [
            "id",
            "complaint_item",
            "complaint_name",
            "malayalam_name",
            "is_custom",
            "created_at",
        ]
        read_only_fields = fields


class JobCardSerializer(serializers.ModelSerializer):
    complaints = JobComplaintSerializer(
        many=True,
        read_only=True,
    )
    complaint_entries = JobComplaintInputSerializer(
        many=True,
        required=False,
        write_only=True,
    )

    customer_name = serializers.CharField(
        source="customer.name",
        read_only=True,
    )

    customer_phone = serializers.CharField(
        source="customer.phone",
        read_only=True,
    )

    customer_whatsapp = serializers.CharField(
        source="customer.whatsapp_number",
        read_only=True,
    )

    vehicle_registration = serializers.CharField(
        source="vehicle.registration_number",
        read_only=True,
    )

    vehicle_model_name = serializers.CharField(
        source="vehicle.vehicle_model.name",
        read_only=True,
    )

    make_name = serializers.CharField(
        source="vehicle.vehicle_model.make.name",
        read_only=True,
    )

    vehicle_segment = serializers.CharField(
        source="vehicle.vehicle_model.vehicle_segment",
        read_only=True,
    )

    vehicle_fuel_type = serializers.CharField(
        source="vehicle.fuel_type",
        read_only=True,
    )

    advisor_name = serializers.SerializerMethodField()
    pending_count = serializers.SerializerMethodField()
    pending_total = serializers.SerializerMethodField()
    suggested_services = serializers.SerializerMethodField()
    suggested_packages = serializers.SerializerMethodField()

    def get_advisor_name(self, obj):
        user = obj.advisor or obj.created_by
        if not user:
            return ""
        full = f"{user.first_name} {user.last_name}".strip()
        return full or user.username

    def get_pending_count(self, obj):
        work_pending = obj.work_items.filter(
            consent_status=JobWorkItem.ConsentStatus.PENDING
        ).count()
        part_pending = obj.part_items.filter(
            consent_status=JobPartItem.ConsentStatus.PENDING,
            is_selected=True,
        ).count()
        return work_pending + part_pending

    def get_pending_total(self, obj):
        from .services import calculate_line_amounts
        total = Decimal("0.00")
        for w in obj.work_items.filter(consent_status=JobWorkItem.ConsentStatus.PENDING):
            total += calculate_line_amounts(
                w.quantity, w.labour_rate, w.discount_amount, w.tax_percentage
            )[4]
        for p in obj.part_items.filter(
            consent_status=JobPartItem.ConsentStatus.PENDING,
            is_selected=True,
        ):
            total += calculate_line_amounts(
                p.quantity, p.unit_price, p.discount_amount, p.tax_percentage
            )[4]
        return str(total)

    def get_suggested_services(self, obj):
        complaint_ids = list(
            obj.complaints.filter(complaint_item__isnull=False).values_list(
                "complaint_item_id", flat=True
            )
        )
        if not complaint_ids:
            return []
        existing_service_ids = set(
            obj.work_items.filter(service_item__isnull=False).values_list(
                "service_item_id", flat=True
            )
        )
        segment = obj.vehicle.vehicle_model.vehicle_segment
        maps = (
            ComplaintServiceMap.objects.filter(
                complaint_item_id__in=complaint_ids,
                mapping_type=ComplaintServiceMap.MappingType.SUGGEST,
                is_active=True,
                is_deleted=False,
                service_item__is_active=True,
                service_item__is_deleted=False,
            )
            .select_related("service_item", "complaint_item")
            .order_by("service_item__name")
        )
        seen = set()
        results = []
        for m in maps:
            if m.service_item_id in seen or m.service_item_id in existing_service_ids:
                continue
            seen.add(m.service_item_id)
            price = ServiceItemPrice.objects.filter(
                service_item=m.service_item,
                vehicle_segment=segment,
                is_deleted=False,
            ).first()

            if not price:
                continue

            results.append({
                "service_item_id": m.service_item_id,
                "name": m.service_item.name,
                "malayalam_name": m.service_item.malayalam_name,
                "complaint_name": m.complaint_item.name,
                "labour_rate": str(price.labour_rate) if price else None,
            })
        return results

    def get_suggested_packages(self, obj):
        odo = obj.odometer_reading
        segment = obj.vehicle.vehicle_model.vehicle_segment
        fuel = obj.vehicle.fuel_type or ""
        pkgs = ServicePackage.objects.filter(
            is_active=True,
            is_deleted=False,
        )
        matches = []
        for pkg in pkgs:
            if pkg.odometer_from is not None and odo < pkg.odometer_from:
                continue
            if pkg.odometer_to is not None and odo > pkg.odometer_to:
                continue
            if pkg.applicable_segment and pkg.applicable_segment != segment:
                continue
            if pkg.fuel_type and fuel and pkg.fuel_type != fuel:
                continue
            if pkg.odometer_from is None and pkg.odometer_to is None:
                continue
            matches.append({
                "id": pkg.id,
                "name": pkg.name,
                "code": pkg.code,
                "odometer_from": pkg.odometer_from,
                "odometer_to": pkg.odometer_to,
                "is_free_service": pkg.is_free_service,
            })
        return matches

    def validate_complaint_entries(self, entries):
        complaint_ids = [
            entry["complaint_item"]
            for entry in entries
            if "complaint_item" in entry
        ]

        if len(complaint_ids) != len(set(complaint_ids)):
            raise serializers.ValidationError(
                "The same complaint cannot be selected more than once."
            )

        valid_ids = set(
            ComplaintItem.objects.filter(
                id__in=complaint_ids,
                is_active=True,
                is_deleted=False,
                category__is_active=True,
                category__is_deleted=False,
            ).values_list("id", flat=True)
        )

        invalid_ids = set(complaint_ids) - valid_ids

        if invalid_ids:
            raise serializers.ValidationError(
                "One or more selected complaints are inactive or unavailable."
            )

        return entries


    @transaction.atomic
    def create(self, validated_data):
        complaint_entries = validated_data.pop(
            "complaint_entries",
            [],
        )

        job_card = super().create(validated_data)

        request = self.context.get("request")
        created_by = request.user if request else None

        for idx, entry in enumerate(complaint_entries):
            complaint_item_id = entry.get("complaint_item")

            if complaint_item_id:
                complaint_item = ComplaintItem.objects.get(
                    id=complaint_item_id,
                    is_active=True,
                    is_deleted=False,
                    category__is_active=True,
                    category__is_deleted=False,
                )

                JobComplaint.objects.create(
                    job_card=job_card,
                    complaint_item=complaint_item,
                    complaint_name=complaint_item.name,
                    malayalam_name=complaint_item.malayalam_name,
                    is_custom=False,
                    sort_order=idx,
                    created_by=created_by,
                )

            else:
                JobComplaint.objects.create(
                    job_card=job_card,
                    complaint_item=None,
                    complaint_name=entry["custom_text"].strip(),
                    malayalam_name="",
                    is_custom=True,
                    sort_order=idx,
                    created_by=created_by,
                )

        # Auto-add mapped services for selected master complaints (COMP-6).
        selected_complaint_ids = [
            entry["complaint_item"]
            for entry in complaint_entries
            if entry.get("complaint_item")
        ]
        if selected_complaint_ids:
            from .services import (
                attach_service_part_kit,
                calculate_line_amounts,
                maybe_auto_approve_item,
                recalculate_job_card_totals,
            )

            segment = job_card.vehicle.vehicle_model.vehicle_segment
            auto_maps = (
                ComplaintServiceMap.objects.filter(
                    complaint_item_id__in=selected_complaint_ids,
                    mapping_type=ComplaintServiceMap.MappingType.AUTO_ADD,
                    is_active=True,
                    is_deleted=False,
                    service_item__is_active=True,
                    service_item__is_deleted=False,
                )
                .select_related("service_item")
                .order_by("id")
            )
            seen_service_ids = set()
            for mapping in auto_maps:
                if mapping.service_item_id in seen_service_ids:
                    continue
                price = ServiceItemPrice.objects.filter(
                    service_item=mapping.service_item,
                    vehicle_segment=segment,
                    is_deleted=False,
                ).first()
                if not price:
                    continue
                seen_service_ids.add(mapping.service_item_id)
                _, _, _, _, line_total = calculate_line_amounts(
                    Decimal("1.00"),
                    price.labour_rate,
                    Decimal("0.00"),
                    mapping.service_item.tax_percentage,
                )
                work_item = JobWorkItem.objects.create(
                    job_card=job_card,
                    service_item=mapping.service_item,
                    source=JobWorkItem.Source.COMPLAINT,
                    quantity=Decimal("1.00"),
                    labour_rate=price.labour_rate,
                    discount_percentage=Decimal("0.00"),
                    discount_amount=Decimal("0.00"),
                    tax_percentage=mapping.service_item.tax_percentage,
                    line_total=line_total,
                    added_by=created_by,
                    round_number=1,
                )
                attach_service_part_kit(job_card, work_item, segment)
                maybe_auto_approve_item(job_card, work_item, "work", created_by)
            recalculate_job_card_totals(job_card)

        return job_card


    class Meta:
        model = JobCard

        
        fields = [
            "id",
            "job_card_number",
            "customer",
            "customer_name",
            "customer_phone",
            "customer_whatsapp",

            "vehicle",
            "vehicle_registration",
            "vehicle_model_name",
            "make_name",
            "vehicle_segment",
            "vehicle_fuel_type",
            "odometer_reading",
            "fuel_level_percent",
            "accessory_checklist",
            "signature",
            "receiving_completed",
            "received_at",
            "expected_delivery_at",
            "status",
            "technician_status",
            "technician_submitted_at",
            "technician_reviewed_at",
            "advisor",
            "advisor_name",
            "advisor_notes",
            "discount_percentage",
            "discount_amount",
            "subtotal",
            "tax_amount",
            "grand_total",
            "public_token",
            "pending_count",
            "pending_total",
            "suggested_services",
            "suggested_packages",
            "complaints",
            "complaint_entries",
            "created_by",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "job_card_number",
            "customer_name",
            "customer_phone",
            "customer_whatsapp",

            "vehicle_registration",
            "vehicle_model_name",
            "make_name",
            "vehicle_segment",
            "vehicle_fuel_type",
            "received_at",
            "receiving_completed",
            "status",
            "technician_status",
            "technician_submitted_at",
            "technician_reviewed_at",
            "advisor",
            "advisor_name",
            "subtotal",
            "tax_amount",
            "grand_total",
            "public_token",
            "pending_count",
            "pending_total",
            "suggested_services",
            "suggested_packages",
            "created_by",
            "created_at",
            "updated_at",
        ]

    def validate(self, attrs):

        customer = attrs.get(
            "customer",
            getattr(self.instance, "customer", None),
        )

        vehicle = attrs.get(
            "vehicle",
            getattr(self.instance, "vehicle", None),
        )

        if customer:
            if not customer.is_active or customer.is_deleted:
                raise serializers.ValidationError({
                    "customer": "Selected customer is inactive or deleted."
                })

        if vehicle:
            if not vehicle.is_active or vehicle.is_deleted:
                raise serializers.ValidationError({
                    "vehicle": "Selected vehicle is inactive or deleted."
                })

        if customer and vehicle:
            if vehicle.customer_id != customer.id:
                raise serializers.ValidationError({
                    "vehicle": (
                        "This vehicle does not belong to the selected customer."
                    )
                })

        return attrs

    def validate_fuel_level_percent(self, value):
        if value % 10 != 0:
            raise serializers.ValidationError(
                "Fuel level must be in increments of 10%."
            )
        return value

class JobPhotoSerializer(serializers.ModelSerializer):

    class Meta:
        model = JobPhoto

        fields = [
            "id",
            "job_card",
            "photo",
            "photo_type",
            "caption",
            "uploaded_by",
            "uploaded_at",
        ]

        read_only_fields = [
            "id",
            "job_card",
            "uploaded_by",
            "uploaded_at",
        ]

    def validate(self, attrs):
        job_card = self.context["view"].get_job_card()
        photo_type = attrs.get("photo_type")

        required_angles = [
            "FRONT",
            "REAR",
            "LEFT",
            "RIGHT",
        ]

        if photo_type in required_angles:
            existing_photo = JobPhoto.objects.filter(
                job_card=job_card,
                photo_type=photo_type,
            )

            if self.instance:
                existing_photo = existing_photo.exclude(
                    pk=self.instance.pk
                )

            if existing_photo.exists():
                raise serializers.ValidationError({
                    "photo_type": (
                        f"A {photo_type} photo already exists "
                        "for this job card."
                    )
                })

        return attrs



class JobWorkItemSerializer(serializers.ModelSerializer):

    service_item = serializers.PrimaryKeyRelatedField(
        queryset=ServiceItem.objects.all(),
        required=False,
        allow_null=True,
    )

    service_item_name = serializers.SerializerMethodField()
    service_item_code = serializers.SerializerMethodField()
    malayalam_name = serializers.SerializerMethodField()
    service_category_name = serializers.SerializerMethodField()
    attached_parts_count = serializers.SerializerMethodField()
    added_by_name = serializers.SerializerMethodField()
    labour_rate = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        required=False,
        min_value=Decimal("0.00"),
    )

    def get_service_item_name(self, obj):
        return obj.service_item.name if obj.service_item_id else obj.custom_label

    def get_service_item_code(self, obj):
        return obj.service_item.code if obj.service_item_id else "CUSTOM"

    def get_malayalam_name(self, obj):
        return obj.service_item.malayalam_name if obj.service_item_id else ""

    def get_service_category_name(self, obj):
        if obj.service_item_id and obj.service_item.category_id:
            return obj.service_item.category.name
        return "Custom Work"

    def get_attached_parts_count(self, obj):
        return obj.part_items.filter(is_selected=True).count()

    def get_added_by_name(self, obj):
        if not obj.added_by:
            return ""
        full = f"{obj.added_by.first_name} {obj.added_by.last_name}".strip()
        return full or obj.added_by.username

    class Meta:
        model = JobWorkItem

        fields = [
            "id",
            "job_card",
            "service_item",
            "custom_label",
            "source",
            "service_item_name",
            "service_item_code",
            "malayalam_name",
            "service_category_name",
            "attached_parts_count",
            "quantity",
            "labour_rate",
            "discount_percentage",
            "discount_amount",
            "tax_percentage",
            "line_total",
            "consent_status",
            "repair_status",
            "repair_submitted_by",
            "repair_submitted_at",
            "repair_verified_by",
            "repair_verified_at",
            "repair_completion_notes",
            "repair_review_notes",
            "added_by",
            "added_by_name",
            "sort_order",
            "round_number",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "job_card",
            "tax_percentage",
            "line_total",
            "consent_status",
            "repair_status",
            "repair_submitted_by",
            "repair_submitted_at",
            "repair_verified_by",
            "repair_verified_at",
            "repair_completion_notes",
            "repair_review_notes",
            "added_by",
            "round_number",
            "created_at",
            "updated_at",
        ]

    def validate_service_item(self, value):
        if value is None:
            return value
        if not value.is_active or value.is_deleted:
            raise serializers.ValidationError(
                "Selected service item is inactive or deleted."
            )

        return value

    def validate(self, attrs):
        if self.instance is None:
            service_item = attrs.get("service_item")
            custom_label = (attrs.get("custom_label") or "").strip()
            if not service_item and not custom_label:
                raise serializers.ValidationError(
                    "Select a service item or enter a custom work description."
                )
            if custom_label:
                attrs["custom_label"] = custom_label
        return attrs


class JobPartItemSerializer(serializers.ModelSerializer):

    part_name = serializers.CharField(
        source="part.name",
        read_only=True,
    )

    part_code = serializers.CharField(
        source="part.code",
        read_only=True,
    )

    unit_of_measure = serializers.CharField(
        source="part.unit_of_measure",
        read_only=True,
    )

    is_optional_kit_part = serializers.SerializerMethodField()


    def get_is_optional_kit_part(self, obj):
        return bool(
            obj.service_part_kit_id
            and obj.service_part_kit.is_optional
        )
    is_kit_part = serializers.SerializerMethodField()

    def get_is_kit_part(self, obj):
        return bool(obj.service_part_kit_id)
    work_item = serializers.PrimaryKeyRelatedField(
        queryset=JobWorkItem.objects.all(),
        required=False,
        allow_null=True,
    )

    class Meta:
        model = JobPartItem

        fields = [
            "id",
            "job_card",
            "part",
            "work_item",
            "part_name",
            "part_code",
            "unit_of_measure",
            "quantity",
            "unit_price",
            "is_selected",
            "is_optional_kit_part",
            "is_kit_part",
            "discount_percentage",
            "discount_amount",
            "tax_percentage",
            "line_total",
            "consent_status",
            "repair_status",
            "repair_submitted_by",
            "repair_submitted_at",
            "repair_verified_by",
            "repair_verified_at",
            "repair_completion_notes",
            "repair_review_notes",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "job_card",
            "unit_price",
            "tax_percentage",
            "line_total",
            "consent_status",
            "repair_status",
            "repair_submitted_by",
            "repair_submitted_at",
            "repair_verified_by",
            "repair_verified_at",
            "repair_completion_notes",
            "repair_review_notes",
            "created_at",
            "updated_at",
        ]

    def validate_part(self, value):
        if not value.is_active or value.is_deleted:
            raise serializers.ValidationError(
                "Selected part is inactive or deleted."
            )

        return value
    def validate_work_item(self, value):
        if value is None:
            return value

        view = self.context.get("view")
        job_card_id = view.kwargs.get("job_card_id") if view else None

        if value.job_card_id != job_card_id:
            raise serializers.ValidationError(
                "Selected work item does not belong to this job card."
            )

        return value
class ConsentDecisionSerializer(serializers.Serializer):
    decision = serializers.ChoiceField(
        choices=ConsentLog.ConsentDecision.choices
    )

    notes = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=1000,
    )

    consent_channel = serializers.ChoiceField(
        choices=[
            ("PHONE", "Phone"),
            ("WHATSAPP", "WhatsApp"),
            ("IN_PERSON", "In Person"),
        ]
    )

    consenting_person = serializers.CharField(
        max_length=150,
        trim_whitespace=True,
    )
class EstimateComplaintSerializer(serializers.ModelSerializer):
    class Meta:
        model = EstimateComplaint
        fields = [
            "id",
            "complaint_name",
            "malayalam_name",
            "is_custom",
        ]
        read_only_fields = fields

class EstimateItemDecisionLogSerializer(serializers.ModelSerializer):

    class Meta:
        model = EstimateItemDecisionLog
        fields = [
            "id",
            "decision",
            "customer_name",
            "notes",
            "recorded_at",
        ]
        read_only_fields = fields

class EstimateItemSerializer(serializers.ModelSerializer):

    decision_logs = EstimateItemDecisionLogSerializer(
        many=True,
        read_only=True,
    )

    class Meta:
        model = EstimateItem
        fields = [
            "id",
            "item_type",
            "description",
            "quantity",
            "unit_price",
            "discount_amount",
            "tax_percentage",
            "tax_amount",
            "line_total",
            "created_at",
            "decision_logs",
        ]

        read_only_fields = fields


class EstimateAdvisedItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = EstimateAdvisedItem
        fields = [
            "id",
            "item_type",
            "description",
            "quantity",
            "consent_status",
        ]
        read_only_fields = fields


class EstimateSerializer(serializers.ModelSerializer):
    original_subtotal = serializers.DecimalField(
        source="subtotal",
        max_digits=12,
        decimal_places=2,
        read_only=True,
    )
    original_discount_total = serializers.DecimalField(
        source="discount_total",
        max_digits=12,
        decimal_places=2,
        read_only=True,
    )
    original_tax_total = serializers.DecimalField(
        source="tax_total",
        max_digits=12,
        decimal_places=2,
        read_only=True,
    )
    original_grand_total = serializers.DecimalField(
        source="grand_total",
        max_digits=12,
        decimal_places=2,
        read_only=True,
    )

    subtotal = serializers.SerializerMethodField()
    discount_total = serializers.SerializerMethodField()
    tax_total = serializers.SerializerMethodField()
    grand_total = serializers.SerializerMethodField()

    def get_subtotal(self, obj):
        return format(obj.get_revised_totals()["subtotal"], ".2f")

    def get_discount_total(self, obj):
        return format(obj.get_revised_totals()["discount_total"], ".2f")

    def get_tax_total(self, obj):
        return format(obj.get_revised_totals()["tax_total"], ".2f")

    def get_grand_total(self, obj):
        return format(obj.get_revised_totals()["grand_total"], ".2f")
    items = EstimateItemSerializer(many=True, read_only=True)
    complaints = EstimateComplaintSerializer(many=True, read_only=True)
    advised_items = EstimateAdvisedItemSerializer(many=True, read_only=True)
    job_card_number = serializers.CharField(
        source="job_card.job_card_number",
        read_only=True,
    )
    customer_name = serializers.CharField(
        source="job_card.customer.name",
        read_only=True,
    )
    customer_phone = serializers.CharField(
        source="job_card.customer.phone",
        read_only=True,
    )
    customer_whatsapp = serializers.CharField(
        source="job_card.customer.whatsapp_number",
        read_only=True,
    )
    vehicle_registration = serializers.CharField(
        source="job_card.vehicle.registration_number",
        read_only=True,
    )
    vehicle_model_name = serializers.CharField(
        source="job_card.vehicle.vehicle_model.name",
        read_only=True,
    )
    make_name = serializers.CharField(
        source="job_card.vehicle.vehicle_model.make.name",
        read_only=True,
    )

    customer_decision = serializers.CharField(
        source="customer_decision.decision",
        read_only=True,
        allow_null=True,
    )

    customer_notes = serializers.CharField(
        source="customer_decision.notes",
        read_only=True,
        allow_null=True,
    )

    customer_decision_recorded_at = serializers.DateTimeField(
        source="customer_decision.recorded_at",
        read_only=True,
        allow_null=True,
    )

    class Meta:
        model = Estimate
        fields = [
            "id",
            "estimate_number",
            "version",
            "job_card",
            "job_card_number",
            "customer_name",
            "customer_phone",
            "customer_whatsapp",
            "vehicle_registration",
            "make_name",
            "vehicle_model_name",
            "public_token",
            "status",
            "superseded",
            "valid_until",
            "terms_text",
            "original_subtotal",
            "original_discount_total",
            "original_tax_total",
            "original_grand_total",
            "subtotal",
            "discount_total",
            "tax_total",
            "grand_total",
            "created_by",
            "created_at",
            "updated_at",
            "items",
            "complaints",
            "advised_items",
            "customer_decision",
            "customer_notes",
            "customer_decision_recorded_at",
        ]

        read_only_fields = fields


class PublicEstimateSerializer(serializers.ModelSerializer):
    original_subtotal = serializers.DecimalField(
        source="subtotal",
        max_digits=12,
        decimal_places=2,
        read_only=True,
    )
    original_discount_total = serializers.DecimalField(
        source="discount_total",
        max_digits=12,
        decimal_places=2,
        read_only=True,
    )
    original_tax_total = serializers.DecimalField(
        source="tax_total",
        max_digits=12,
        decimal_places=2,
        read_only=True,
    )
    original_grand_total = serializers.DecimalField(
        source="grand_total",
        max_digits=12,
        decimal_places=2,
        read_only=True,
    )

    subtotal = serializers.SerializerMethodField()
    discount_total = serializers.SerializerMethodField()
    tax_total = serializers.SerializerMethodField()
    grand_total = serializers.SerializerMethodField()

    def get_subtotal(self, obj):
        return obj.get_revised_totals()["subtotal"]

    def get_discount_total(self, obj):
        return obj.get_revised_totals()["discount_total"]

    def get_tax_total(self, obj):
        return obj.get_revised_totals()["tax_total"]

    def get_grand_total(self, obj):
        return obj.get_revised_totals()["grand_total"]
    items = EstimateItemSerializer(many=True, read_only=True)
    complaints = EstimateComplaintSerializer(many=True, read_only=True)
    advised_items = EstimateAdvisedItemSerializer(many=True, read_only=True)
    job_card_number = serializers.CharField(
        source="job_card.job_card_number",
        read_only=True,
    )
    odometer_reading = serializers.IntegerField(
        source="job_card.odometer_reading",
        read_only=True,
    )
    customer_name = serializers.CharField(
        source="job_card.customer.name",
        read_only=True,
    )
    vehicle_registration = serializers.CharField(
        source="job_card.vehicle.registration_number",
        read_only=True,
    )
    vehicle_make = serializers.CharField(
        source="job_card.vehicle.vehicle_model.make.name",
        read_only=True,
    )
    vehicle_model = serializers.CharField(
        source="job_card.vehicle.vehicle_model.name",
        read_only=True,
    )
    workshop = serializers.SerializerMethodField()

    customer_decision = serializers.CharField(
        source="customer_decision.decision",
        read_only=True,
        allow_null=True,
    )

    customer_notes = serializers.CharField(
        source="customer_decision.notes",
        read_only=True,
        allow_null=True,
    )

    customer_decision_recorded_at = serializers.DateTimeField(
        source="customer_decision.recorded_at",
        read_only=True,
        allow_null=True,
    )

    def get_workshop(self, obj):
        ws = WorkshopSettings.objects.first()
        if not ws:
            return {"workshop_name": "ServiceBay Workshop"}
        request = self.context.get("request")
        logo_url = None
        if ws.logo and request:
            try:
                logo_url = request.build_absolute_uri(ws.logo.url)
            except Exception:
                logo_url = None
        return {
            "workshop_name": ws.workshop_name,
            "phone": ws.phone,
            "email": ws.email,
            "address": ws.address,
            "gstin": ws.gstin,
            "primary_colour": ws.primary_colour,
            "logo": logo_url,
        }

    class Meta:
        model = Estimate
        fields = [
            "estimate_number",
            "version",
            "job_card_number",
            "odometer_reading",
            "customer_name",
            "vehicle_registration",
            "vehicle_make",
            "vehicle_model",
            "workshop",
            "status",
            "valid_until",
            "terms_text",
            "original_subtotal",
            "original_discount_total",
            "original_tax_total",
            "original_grand_total",
            "subtotal",
            "discount_total",
            "tax_total",
            "grand_total",
            "created_at",
            "items",
            "complaints",
            "advised_items",
            "customer_decision",
            "customer_notes",
            "customer_decision_recorded_at",
        ]

        read_only_fields = fields

class FinalBillItemSerializer(serializers.ModelSerializer):

    class Meta:
        model = FinalBillItem
        fields = [
            "id",
            "item_type",
            "description",
            "quantity",
            "unit_price",
            "discount_amount",
            "tax_percentage",
            "tax_amount",
            "line_total",
            "created_at",
        ]
        read_only_fields = fields


class FinalBillSerializer(serializers.ModelSerializer):

    items = FinalBillItemSerializer(
        many=True,
        read_only=True,
    )

    job_card_number = serializers.CharField(
        source="job_card.job_card_number",
        read_only=True,
    )

    estimate_number = serializers.CharField(
        source="estimate.estimate_number",
        read_only=True,
    )

    customer_name = serializers.CharField(
        source="job_card.customer.name",
        read_only=True,
    )

    customer_phone = serializers.CharField(
        source="job_card.customer.phone",
        read_only=True,
    )

    customer_whatsapp = serializers.CharField(
        source="job_card.customer.whatsapp_number",
        read_only=True,
    )

    vehicle_registration = serializers.CharField(
        source="job_card.vehicle.registration_number",
        read_only=True,
    )

    vehicle_make = serializers.CharField(
        source="job_card.vehicle.vehicle_model.make.name",
        read_only=True,
    )

    vehicle_model = serializers.CharField(
        source="job_card.vehicle.vehicle_model.name",
        read_only=True,
    )

    created_by_username = serializers.CharField(
        source="created_by.username",
        read_only=True,
    )

    class Meta:
        model = FinalBill
        fields = [
            "id",
            "bill_number",
            "job_card",
            "job_card_number",
            "estimate",
            "estimate_number",
            "customer_name",
            "customer_phone",
            "customer_whatsapp",
            "vehicle_registration",
            "vehicle_make",
            "vehicle_model",
            "public_token",
            "status",
            "subtotal",
            "discount_total",
            "tax_total",
            "grand_total",
            "terms_text",
            "pdf_file",
            "created_by",
            "created_by_username",
            "sent_at",
            "created_at",
            "updated_at",
            "items",
        ]
        read_only_fields = fields


class PublicFinalBillSerializer(serializers.ModelSerializer):

    items = FinalBillItemSerializer(
        many=True,
        read_only=True,
    )

    job_card_number = serializers.CharField(
        source="job_card.job_card_number",
        read_only=True,
    )

    odometer_reading = serializers.IntegerField(
        source="job_card.odometer_reading",
        read_only=True,
    )

    customer_name = serializers.CharField(
        source="job_card.customer.name",
        read_only=True,
    )

    vehicle_registration = serializers.CharField(
        source="job_card.vehicle.registration_number",
        read_only=True,
    )

    vehicle_make = serializers.CharField(
        source="job_card.vehicle.vehicle_model.make.name",
        read_only=True,
    )

    vehicle_model = serializers.CharField(
        source="job_card.vehicle.vehicle_model.name",
        read_only=True,
    )

    workshop = serializers.SerializerMethodField()

    def get_workshop(self, obj):
        ws = WorkshopSettings.objects.first()

        if not ws:
            return {
                "workshop_name": "ServiceBay Workshop",
            }

        request = self.context.get("request")
        logo_url = None

        if ws.logo and request:
            try:
                logo_url = request.build_absolute_uri(
                    ws.logo.url
                )
            except Exception:
                logo_url = None

        return {
            "workshop_name": ws.workshop_name,
            "phone": ws.phone,
            "email": ws.email,
            "address": ws.address,
            "gstin": ws.gstin,
            "primary_colour": ws.primary_colour,
            "logo": logo_url,
        }

    class Meta:
        model = FinalBill
        fields = [
            "bill_number",
            "job_card_number",
            "odometer_reading",
            "customer_name",
            "vehicle_registration",
            "vehicle_make",
            "vehicle_model",
            "workshop",
            "status",
            "subtotal",
            "discount_total",
            "tax_total",
            "grand_total",
            "terms_text",
            "pdf_file",
            "sent_at",
            "created_at",
            "items",
        ]
        read_only_fields = fields


class ConsentLogSerializer(serializers.ModelSerializer):
    recorded_by_username = serializers.CharField(
        source="recorded_by.username",
        read_only=True,
        allow_null=True,
    )
    item_label = serializers.SerializerMethodField()

    def get_item_label(self, obj):
        if obj.work_item_id:
            return obj.work_item.display_name
        if obj.part_item_id:
            return obj.part_item.part.name
        return ""

    class Meta:
        model = ConsentLog
        fields = [
            "id",
            "item_type",
            "item_label",
            "event_type",
            "decision",
            "consent_channel",
            "consenting_person",
            "customer_ip",
            "consent_round",
            "quantity",
            "notes",
            "recorded_by_username",
            "recorded_at",
        ]
        read_only_fields = fields


class TechnicianServiceItemSerializer(serializers.ModelSerializer):
    """Strict price-free catalog serializer for Technician users (AUTH-3, CG-15)."""

    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = ServiceItem
        fields = [
            "id",
            "category",
            "category_name",
            "code",
            "name",
            "malayalam_name",
            "requires_parts",
            "is_common",
            "sort_order",
        ]
        read_only_fields = fields


class TechnicianWorkItemSerializer(serializers.ModelSerializer):
    """Strict price-free work item serializer for Technician users (AUTH-3, CG-15)."""

    service_item_name = serializers.SerializerMethodField()
    service_item_code = serializers.SerializerMethodField()
    service_category_name = serializers.SerializerMethodField()
    added_by_name = serializers.SerializerMethodField()

    def get_service_item_name(self, obj):
        return obj.service_item.name if obj.service_item_id else obj.custom_label

    def get_service_item_code(self, obj):
        return obj.service_item.code if obj.service_item_id else "CUSTOM"

    def get_service_category_name(self, obj):
        if obj.service_item_id and obj.service_item.category_id:
            return obj.service_item.category.name
        return "Custom Finding"

    def get_added_by_name(self, obj):
        if not obj.added_by:
            return ""
        full = f"{obj.added_by.first_name} {obj.added_by.last_name}".strip()
        return full or obj.added_by.username

    class Meta:
        model = JobWorkItem
        fields = [
            "id",
            "service_item",
            "custom_label",
            "source",
            "service_item_name",
            "service_item_code",
            "service_category_name",
            "quantity",
            "consent_status",
            "repair_status",
            "repair_submitted_at",
            "repair_verified_at",
            "repair_completion_notes",
            "repair_review_notes",
            "added_by_name",
            "round_number",
            "created_at",
        ]
        read_only_fields = fields

class TechnicianPartItemSerializer(serializers.ModelSerializer):
    """Strict price-free part serializer for Technician users."""

    part_name = serializers.CharField(
        source="part.name",
        read_only=True,
    )
    part_code = serializers.CharField(
        source="part.code",
        read_only=True,
    )
    unit_of_measure = serializers.CharField(
        source="part.unit_of_measure",
        read_only=True,
    )

    class Meta:
        model = JobPartItem
        fields = [
            "id",
            "part_name",
            "part_code",
            "unit_of_measure",
            "quantity",
            "is_selected",
            "consent_status",
            "repair_status",
            "repair_submitted_at",
            "repair_verified_at",
            "repair_completion_notes",
            "repair_review_notes",
            "created_at",
        ]
        read_only_fields = fields

class TechnicianJobCardSerializer(serializers.ModelSerializer):
    """Strict price-free job card serializer for Technician users (AUTH-3, CG-15)."""

    vehicle_registration = serializers.CharField(
        source="vehicle.registration_number",
        read_only=True,
    )
    vehicle_model_name = serializers.CharField(
        source="vehicle.vehicle_model.name",
        read_only=True,
    )
    make_name = serializers.CharField(
        source="vehicle.vehicle_model.make.name",
        read_only=True,
    )
    vehicle_segment = serializers.CharField(
        source="vehicle.vehicle_model.vehicle_segment",
        read_only=True,
    )
    complaints = JobComplaintSerializer(many=True, read_only=True)
    work_items = TechnicianWorkItemSerializer(many=True, read_only=True)
    part_items = TechnicianPartItemSerializer(many=True, read_only=True)
    photos = JobPhotoSerializer(many=True, read_only=True)

    class Meta:
        model = JobCard
        fields = [
            "id",
            "job_card_number",
            "vehicle_registration",
            "make_name",
            "vehicle_model_name",
            "vehicle_segment",
            "odometer_reading",
            "fuel_level_percent",
            "status",
            "technician_status",
            "technician_submitted_at",
            "technician_reviewed_at",

            "received_at",
            "expected_delivery_at",
            "complaints",
            "work_items",
            "part_items",
            "photos",
        ]
        read_only_fields = fields

class TechnicianFindingSerializer(serializers.ModelSerializer):
    """Safe input/output serializer for technician findings."""

    description = serializers.CharField(
        source="custom_label",
        min_length=5,
        max_length=200,
        trim_whitespace=True,
    )
    added_by_name = serializers.SerializerMethodField()

    class Meta:
        model = JobWorkItem
        fields = [
            "id",
            "description",
            "added_by_name",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "added_by_name",
            "created_at",
        ]

    def get_added_by_name(self, obj):
        if not obj.added_by:
            return ""
        full_name = (
            f"{obj.added_by.first_name} {obj.added_by.last_name}"
        ).strip()
        return full_name or obj.added_by.username

