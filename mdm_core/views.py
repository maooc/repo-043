from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from django.db import transaction
from drf_spectacular.utils import extend_schema, OpenApiResponse

from .models import (
    MasterCustomer,
    SourceCustomerRecord,
    DuplicateCandidate,
    MergeRequest,
    AuditLog,
)
from .serializers import (
    SourceCustomerRecordSerializer,
    MasterCustomerSerializer,
    DuplicateCandidateSerializer,
    MergeRequestSerializer,
    AuditLogSerializer,
    CreateMergeRequestSerializer,
    ReviewMergeRequestSerializer,
)
from .services import DuplicateDetectionService, MergeService


class HealthCheckViewSet(viewsets.ViewSet):
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        summary="健康检查",
        description="检查系统运行状态",
        responses={
            200: OpenApiResponse(
                description="系统正常",
                response={"type": "object", "properties": {"status": {"type": "string"}}},
            )
        },
    )
    def list(self, request):
        return Response({"status": "ok", "message": "MDM系统运行正常"})


class SourceCustomerRecordViewSet(viewsets.ModelViewSet):
    queryset = SourceCustomerRecord.objects.all().select_related(
        "master_customer"
    )
    serializer_class = SourceCustomerRecordSerializer
    filterset_fields = ["source_system", "status"]
    search_fields = ["customer_name", "tax_id", "phone", "email"]
    ordering_fields = ["created_at", "updated_at"]

    @extend_schema(summary="创建来源客户", description="录入或导入一条新的来源客户记录")
    def create(self, request, *args, **kwargs):
        response = super().create(request, *args, **kwargs)
        if response.status_code == status.HTTP_201_CREATED:
            record = SourceCustomerRecord.objects.get(id=response.data["id"])
            AuditLog.log(
                action=AuditLog.ACTION_CREATE,
                target_type=AuditLog.TARGET_SOURCE_CUSTOMER,
                target_id=record.id,
                user=request.user,
                description=f"创建来源客户: {record.customer_name}",
                details={
                    "source_system": record.source_system,
                    "customer_name": record.customer_name,
                    "tax_id": record.tax_id,
                },
            )
        return response

    @extend_schema(summary="来源客户列表", description="分页查询所有来源客户记录，支持过滤和搜索")
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(summary="来源客户详情", description="获取单条来源客户记录的详细信息")
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)


class DuplicateCandidateViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = DuplicateCandidate.objects.all().select_related(
        "source_record_1",
        "source_record_2",
        "reviewed_by",
    )
    serializer_class = DuplicateCandidateSerializer
    filterset_fields = ["status", "match_reason"]
    ordering_fields = ["created_at", "match_score"]

    @extend_schema(summary="疑似重复列表", description="分页查询所有疑似重复候选")
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(summary="候选详情", description="获取单个疑似重复候选的详细信息，包含两条记录详情")
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @extend_schema(
        summary="触发重复识别",
        description="对所有待处理的来源客户记录执行重复检测，生成疑似重复候选",
        responses={
            200: OpenApiResponse(
                description="检测完成",
                response={
                    "type": "object",
                    "properties": {
                        "status": {"type": "string"},
                        "candidates_created": {"type": "integer"},
                    },
                },
            )
        },
    )
    @action(detail=False, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    @transaction.atomic
    def detect(self, request):
        count = DuplicateDetectionService.detect_duplicates()
        return Response(
            {
                "status": "completed",
                "candidates_created": count,
                "message": f"完成重复检测，新发现 {count} 个疑似重复候选",
            }
        )


class MergeRequestViewSet(viewsets.ModelViewSet):
    queryset = MergeRequest.objects.all().select_related(
        "primary_source_record",
        "master_customer",
        "requested_by",
        "reviewed_by",
        "executed_by",
        "candidate",
    )
    serializer_class = MergeRequestSerializer
    filterset_fields = ["status"]
    ordering_fields = ["created_at", "requested_at"]

    @extend_schema(summary="合并请求列表", description="分页查询所有合并请求")
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(summary="合并请求详情", description="获取单个合并请求的详细信息")
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @extend_schema(
        summary="创建合并请求",
        description="从疑似重复候选或指定记录ID创建合并请求，需要指定主来源记录",
        request=CreateMergeRequestSerializer,
        responses={201: MergeRequestSerializer},
    )
    @action(detail=False, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    @transaction.atomic
    def create_request(self, request):
        serializer = CreateMergeRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        candidate_id = serializer.validated_data.get("candidate_id")
        record_ids = serializer.validated_data.get("record_ids")
        primary_record_id = serializer.validated_data["primary_record_id"]

        if candidate_id:
            candidate = DuplicateCandidate.objects.get(id=candidate_id)
            merge_request = MergeService.create_merge_request(
                candidate=candidate,
                primary_record_id=primary_record_id,
                user=request.user,
            )
        else:
            merge_request = MergeService.create_merge_request_from_records(
                record_ids=record_ids,
                primary_record_id=primary_record_id,
                user=request.user,
            )

        return Response(
            MergeRequestSerializer(merge_request).data,
            status=status.HTTP_201_CREATED,
        )

    @extend_schema(
        summary="审批合并请求",
        description="审批合并请求，可批准或拒绝",
        request=ReviewMergeRequestSerializer,
        responses={200: MergeRequestSerializer},
    )
    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    @transaction.atomic
    def review(self, request, pk=None):
        merge_request = self.get_object()
        serializer = ReviewMergeRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        action_type = serializer.validated_data["action"]
        comment = serializer.validated_data.get("comment", "")

        if action_type == "approve":
            merge_request.approve(request.user, comment)
            AuditLog.log(
                action=AuditLog.ACTION_APPROVE,
                target_type=AuditLog.TARGET_MERGE_REQUEST,
                target_id=merge_request.id,
                user=request.user,
                description=f"批准合并请求 #{merge_request.id}",
                details={"comment": comment},
            )
        else:
            merge_request.reject(request.user, comment)
            AuditLog.log(
                action=AuditLog.ACTION_REJECT,
                target_type=AuditLog.TARGET_MERGE_REQUEST,
                target_id=merge_request.id,
                user=request.user,
                description=f"拒绝合并请求 #{merge_request.id}",
                details={"comment": comment},
            )

        return Response(MergeRequestSerializer(merge_request).data)

    @extend_schema(
        summary="执行合并",
        description="执行已批准的合并请求，生成主客户并关联所有来源记录",
        responses={200: MergeRequestSerializer},
    )
    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    @transaction.atomic
    def execute(self, request, pk=None):
        merge_request = self.get_object()

        try:
            master = MergeService.execute_merge(merge_request, request.user)
        except ValueError as e:
            return Response(
                {"error": str(e)}, status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            {
                "status": "merged",
                "master_customer": MasterCustomerSerializer(master).data,
                "merge_request": MergeRequestSerializer(merge_request).data,
            }
        )


class MasterCustomerViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = MasterCustomer.objects.all()
    serializer_class = MasterCustomerSerializer
    filterset_fields = ["golden_source", "is_active"]
    search_fields = ["customer_name", "tax_id", "phone", "email"]
    ordering_fields = ["created_at", "updated_at"]

    @extend_schema(summary="主客户列表", description="分页查询所有主客户")
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(summary="主客户详情", description="获取单个主客户的详细信息，包含关联的来源记录数量")
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.all().select_related("user")
    serializer_class = AuditLogSerializer
    filterset_fields = ["action", "target_type", "target_id"]
    search_fields = ["description"]
    ordering_fields = ["created_at"]

    @extend_schema(summary="合并日志/审计日志", description="分页查询所有审计日志，包含合并过程的完整记录")
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(summary="日志详情", description="获取单条审计日志的详细信息")
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)
