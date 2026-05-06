from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (
    User,
    MasterCustomer,
    SourceCustomerRecord,
    DuplicateCandidate,
    MergeRequest,
    AuditLog,
)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ["id", "username", "email", "role", "is_staff", "is_active", "created_at"]
    list_filter = ["role", "is_staff", "is_active"]
    search_fields = ["username", "email"]
    ordering = ["-created_at"]
    fieldsets = BaseUserAdmin.fieldsets + (
        (None, {"fields": ("role",)}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        (None, {"fields": ("role",)}),
    )


@admin.register(MasterCustomer)
class MasterCustomerAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "customer_name",
        "tax_id",
        "legal_person",
        "phone",
        "golden_source",
        "is_active",
        "created_at",
    ]
    list_filter = ["golden_source", "is_active", "industry"]
    search_fields = ["customer_name", "tax_id", "phone", "email"]
    ordering = ["-created_at"]
    readonly_fields = ["customer_name_normalized", "created_at", "updated_at"]


@admin.register(SourceCustomerRecord)
class SourceCustomerRecordAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "source_system",
        "customer_name",
        "tax_id",
        "phone",
        "status",
        "master_customer",
        "created_at",
    ]
    list_filter = ["source_system", "status"]
    search_fields = ["customer_name", "tax_id", "phone", "email", "source_id"]
    ordering = ["-created_at"]
    readonly_fields = ["customer_name_normalized", "created_at", "updated_at"]
    raw_id_fields = ["master_customer"]


@admin.register(DuplicateCandidate)
class DuplicateCandidateAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "source_record_1",
        "source_record_2",
        "match_reason",
        "match_score",
        "status",
        "reviewed_by",
        "created_at",
    ]
    list_filter = ["match_reason", "status"]
    search_fields = [
        "source_record_1__customer_name",
        "source_record_2__customer_name",
    ]
    ordering = ["-created_at"]
    readonly_fields = ["created_at", "updated_at"]
    raw_id_fields = ["source_record_1", "source_record_2", "reviewed_by"]


@admin.register(MergeRequest)
class MergeRequestAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "candidate",
        "primary_source_record",
        "master_customer",
        "status",
        "requested_by",
        "requested_at",
    ]
    list_filter = ["status"]
    search_fields = [
        "primary_source_record__customer_name",
        "master_customer__customer_name",
    ]
    ordering = ["-created_at"]
    readonly_fields = ["field_diff", "created_at", "updated_at"]
    raw_id_fields = [
        "candidate",
        "primary_source_record",
        "master_customer",
        "requested_by",
        "reviewed_by",
        "executed_by",
    ]


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "action",
        "target_type",
        "target_id",
        "user",
        "description",
        "created_at",
    ]
    list_filter = ["action", "target_type"]
    search_fields = ["description", "user__username"]
    ordering = ["-created_at"]
    readonly_fields = [
        "action",
        "target_type",
        "target_id",
        "user",
        "description",
        "details",
        "ip_address",
        "created_at",
    ]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
