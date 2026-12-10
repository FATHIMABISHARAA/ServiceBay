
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
    EstimateComplaint,

    EstimateItem,
    

)
from django.db import transaction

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
            "is_active",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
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
            "registration_number",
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

        if service_item and not service_item.is_active:
            raise serializers.ValidationError(
                {"service_item": "Selected service item is inactive."}
            )

        if part and not part.is_active:
            raise serializers.ValidationError(
                {"part": "Selected part is inactive."}
            )

        if service_item and part:

            existing_kits = ServicePartKit.objects.filter(
                service_item=service_item,
                part=part,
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
                            "to the selected service item."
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
            "description",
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

        if service_package and not service_package.is_active:
            raise serializers.ValidationError({
                "service_package": "Selected service package is inactive."
            })

        if service_item and not service_item.is_active:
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

        for entry in complaint_entries:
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
                    created_by=created_by,
                )

            else:
                JobComplaint.objects.create(
                    job_card=job_card,
                    complaint_item=None,
                    complaint_name=entry["custom_text"].strip(),
                    malayalam_name="",
                    is_custom=True,
                    created_by=created_by,
                )

        return job_card


    class Meta:
        model = JobCard

        
        fields = [
            "id",
            "job_card_number",
            "customer",
            "customer_name",
            "customer_phone",

            "vehicle",
            "vehicle_registration",
            "vehicle_model_name",
            "make_name",
            "vehicle_segment",
            "odometer_reading",
            "fuel_level_percent",
            "accessory_checklist",
            "signature",
            "received_at",
            "expected_delivery_at",
            "status",
            "advisor_notes",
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

            "vehicle_registration",
            "vehicle_model_name",
            "make_name",
            "vehicle_segment",
            "received_at",
            "status",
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

    service_item_name = serializers.CharField(
        source="service_item.name",
        read_only=True,
    )

    service_item_code = serializers.CharField(
        source="service_item.code",
        read_only=True,
    )

    class Meta:
        model = JobWorkItem

        fields = [
            "id",
            "job_card",
            "service_item",
            "service_item_name",
            "service_item_code",
            "quantity",
            "labour_rate",
            "discount_amount",
            "tax_percentage",
            "consent_status",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "job_card",
            "labour_rate",
            "tax_percentage",
            "consent_status",
            "created_at",
            "updated_at",
        ]

    def validate_service_item(self, value):
        if not value.is_active or value.is_deleted:
            raise serializers.ValidationError(
                "Selected service item is inactive or deleted."
            )

        return value


class JobPartItemSerializer(serializers.ModelSerializer):

    part_name = serializers.CharField(
        source="part.name",
        read_only=True,
    )

    part_code = serializers.CharField(
        source="part.code",
        read_only=True,
    )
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
            "quantity",
            "unit_price",
            "discount_amount",
            "tax_percentage",
            "consent_status",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "job_card",
            "unit_price",
            "tax_percentage",
            "consent_status",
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

class EstimateItemSerializer(serializers.ModelSerializer):
    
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
        ]

        read_only_fields = fields


class EstimateSerializer(serializers.ModelSerializer):
    items = EstimateItemSerializer(many=True, read_only=True)
    complaints = EstimateComplaintSerializer(many=True, read_only=True)
    job_card_number = serializers.CharField(
        source="job_card.job_card_number",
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
            "public_token",
            "status",
            "subtotal",
            "discount_total",
            "tax_total",
            "grand_total",
            "created_by",
            "created_at",
            "updated_at",
            "items",
            "complaints",
            "customer_decision",
            "customer_notes",
            "customer_decision_recorded_at",
        ]

        read_only_fields = fields


class PublicEstimateSerializer(serializers.ModelSerializer):
    items = EstimateItemSerializer(many=True, read_only=True)
    complaints = EstimateComplaintSerializer(many=True, read_only=True)
    job_card_number = serializers.CharField(
        source="job_card.job_card_number",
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
            "estimate_number",
            "job_card_number",
            "status",
            "subtotal",
            "discount_total",
            "tax_total",
            "grand_total",
            "created_at",

            "items",
            "complaints",
            "customer_decision",
            "customer_notes",
            "customer_decision_recorded_at",
        ]

        read_only_fields = fields
