from rest_framework import serializers
from .models import (
    User,
    MasterCustomer,
    SourceCustomerRecord,
    DuplicateCandidate,
    MergeRequest,
    AuditLog,
)


class UserSerializer(serializers.ModelSerializer):
    role_display = serializers.CharField(source="get_role_display", read_only=True)

    class Meta:
        model = User
        fields = ["id", "username", "role", "role_display", "email", "is_active"]
        read_only_fields = ["id"]


class SourceCustomerRecordSerializer(serializers.ModelSerializer):
    source_system_display = serializers.CharField(
        source="get_source_system_display", read_only=True
    )
    status_display = serializers.CharField(
        source="get_status_display", read_only=True
    )
    master_customer_name = serializers.CharField(
        source="master_customer.customer_name", read_only=True, default=None
    )

    class Meta:
        model = SourceCustomerRecord
        fields = [
            "id",
            "source_system",
            "source_system_display",
            "source_id",
            "customer_name",
            "customer_name_normalized",
            "tax_id",
            "legal_person",
            "phone",
            "email",
            "address",
            "industry",
            "contact_person",
            "status",
            "status_display",
            "master_customer",
            "master_customer_name",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "customer_name_normalized",
            "status",
            "master_customer",
            "created_at",
            "updated_at",
        ]


class MasterCustomerSerializer(serializers.ModelSerializer):
    golden_source_display = serializers.CharField(
        source="get_golden_source_display", read_only=True
    )
    source_records_count = serializers.SerializerMethodField()

    class Meta:
        model = MasterCustomer
        fields = [
            "id",
            "customer_name",
            "customer_name_normalized",
            "tax_id",
            "legal_person",
            "phone",
            "email",
            "address",
            "industry",
            "golden_source",
            "golden_source_display",
            "is_active",
            "source_records_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_source_records_count(self, obj):
        return obj.source_records.count()


class DuplicateCandidateSerializer(serializers.ModelSerializer):
    match_reason_display = serializers.CharField(
        source="get_match_reason_display", read_only=True
    )
    status_display = serializers.CharField(
        source="get_status_display", read_only=True
    )
    source_record_1_detail = SourceCustomerRecordSerializer(
        source="source_record_1", read_only=True
    )
    source_record_2_detail = SourceCustomerRecordSerializer(
        source="source_record_2", read_only=True
    )
    reviewed_by_name = serializers.CharField(
        source="reviewed_by.username", read_only=True, default=None
    )

    class Meta:
        model = DuplicateCandidate
        fields = [
            "id",
            "source_record_1",
            "source_record_1_detail",
            "source_record_2",
            "source_record_2_detail",
            "match_reason",
            "match_reason_display",
            "match_score",
            "status",
            "status_display",
            "reviewed_by",
            "reviewed_by_name",
            "reviewed_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class MergeRequestSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(
        source="get_status_display", read_only=True
    )
    source_record_ids = serializers.ListField(
        child=serializers.IntegerField(), read_only=True
    )
    source_records_detail = serializers.SerializerMethodField()
    primary_source_record_detail = SourceCustomerRecordSerializer(
        source="primary_source_record", read_only=True
    )
    master_customer_detail = MasterCustomerSerializer(
        source="master_customer", read_only=True, default=None
    )
    requested_by_name = serializers.CharField(
        source="requested_by.username", read_only=True, default=None
    )
    reviewed_by_name = serializers.CharField(
        source="reviewed_by.username", read_only=True, default=None
    )
    executed_by_name = serializers.CharField(
        source="executed_by.username", read_only=True, default=None
    )

    class Meta:
        model = MergeRequest
        fields = [
            "id",
            "candidate",
            "source_record_ids",
            "source_records_detail",
            "primary_source_record",
            "primary_source_record_detail",
            "master_customer",
            "master_customer_detail",
            "status",
            "status_display",
            "requested_by",
            "requested_by_name",
            "requested_at",
            "reviewed_by",
            "reviewed_by_name",
            "reviewed_at",
            "review_comment",
            "executed_by",
            "executed_by_name",
            "executed_at",
            "field_diff",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at", "field_diff", "source_record_ids"]

    def get_source_records_detail(self, obj):
        records = obj.get_source_records()
        return SourceCustomerRecordSerializer(records, many=True).data


class AuditLogSerializer(serializers.ModelSerializer):
    action_display = serializers.CharField(
        source="get_action_display", read_only=True
    )
    target_type_display = serializers.CharField(
        source="get_target_type_display", read_only=True
    )
    user_name = serializers.CharField(
        source="user.username", read_only=True, default=None
    )

    class Meta:
        model = AuditLog
        fields = [
            "id",
            "action",
            "action_display",
            "target_type",
            "target_type_display",
            "target_id",
            "user",
            "user_name",
            "description",
            "details",
            "ip_address",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class CreateMergeRequestSerializer(serializers.Serializer):
    candidate_id = serializers.IntegerField(required=False, allow_null=True)
    record_ids = serializers.ListField(
        child=serializers.IntegerField(), required=False
    )
    primary_record_id = serializers.IntegerField()

    def validate(self, data):
        if not data.get("candidate_id") and not data.get("record_ids"):
            raise serializers.ValidationError(
                "必须提供 candidate_id 或 record_ids"
            )
        return data


class ReviewMergeRequestSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=["approve", "reject"])
    comment = serializers.CharField(required=False, allow_blank=True)
