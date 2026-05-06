import re
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


class User(AbstractUser):
    ROLE_ADMIN = "admin"
    ROLE_STEWARD = "steward"
    ROLE_VIEWER = "viewer"

    ROLE_CHOICES = [
        (ROLE_ADMIN, "系统管理员"),
        (ROLE_STEWARD, "数据管理员"),
        (ROLE_VIEWER, "查看者"),
    ]

    role = models.CharField(
        max_length=20, choices=ROLE_CHOICES, default=ROLE_VIEWER
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "users"
        verbose_name = "用户"
        verbose_name_plural = "用户表"

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


class MasterCustomer(models.Model):
    GOLDEN_SOURCE_MANUAL = "manual"
    GOLDEN_SOURCE_MERGE = "merge"

    GOLDEN_SOURCE_CHOICES = [
        (GOLDEN_SOURCE_MANUAL, "手动创建"),
        (GOLDEN_SOURCE_MERGE, "合并生成"),
    ]

    customer_name = models.CharField(max_length=200, verbose_name="企业名称")
    customer_name_normalized = models.CharField(
        max_length=200, verbose_name="规范化企业名称", db_index=True
    )
    tax_id = models.CharField(
        max_length=50, blank=True, null=True, verbose_name="统一社会信用代码/税号", db_index=True
    )
    legal_person = models.CharField(
        max_length=100, blank=True, null=True, verbose_name="法人"
    )
    phone = models.CharField(
        max_length=50, blank=True, null=True, verbose_name="联系电话"
    )
    email = models.EmailField(blank=True, null=True, verbose_name="电子邮箱")
    address = models.TextField(blank=True, null=True, verbose_name="地址")
    industry = models.CharField(
        max_length=100, blank=True, null=True, verbose_name="所属行业"
    )
    golden_source = models.CharField(
        max_length=20,
        choices=GOLDEN_SOURCE_CHOICES,
        default=GOLDEN_SOURCE_MANUAL,
        verbose_name="数据来源",
    )
    is_active = models.BooleanField(default=True, verbose_name="是否有效")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        db_table = "master_customers"
        verbose_name = "主客户"
        verbose_name_plural = "主客户表"
        ordering = ["-created_at"]

    def __str__(self):
        return self.customer_name

    @staticmethod
    def normalize_name(name: str) -> str:
        if not name:
            return ""
        name = name.upper()
        name = re.sub(r"[^\u4e00-\u9fffA-Z0-9]", "", name)
        name = name.replace("有限责任公司", "").replace("有限公司", "")
        name = name.replace("股份有限公司", "").replace("股份公司", "")
        name = name.replace("集团", "").replace("公司", "")
        return name.strip()


class SourceCustomerRecord(models.Model):
    SOURCE_CRM = "CRM"
    SOURCE_ERP = "ERP"
    SOURCE_AFTER_SALE = "AFTER_SALE"
    SOURCE_MANUAL = "MANUAL"

    SOURCE_SYSTEM_CHOICES = [
        (SOURCE_CRM, "CRM系统"),
        (SOURCE_ERP, "ERP系统"),
        (SOURCE_AFTER_SALE, "售后系统"),
        (SOURCE_MANUAL, "手动录入"),
    ]

    STATUS_PENDING = "pending"
    STATUS_MERGED = "merged"
    STATUS_DISCARDED = "discarded"

    STATUS_CHOICES = [
        (STATUS_PENDING, "待处理"),
        (STATUS_MERGED, "已合并"),
        (STATUS_DISCARDED, "已废弃"),
    ]

    source_system = models.CharField(
        max_length=20,
        choices=SOURCE_SYSTEM_CHOICES,
        default=SOURCE_MANUAL,
        verbose_name="来源系统",
        db_index=True,
    )
    source_id = models.CharField(
        max_length=100, blank=True, null=True, verbose_name="来源系统ID", db_index=True
    )
    customer_name = models.CharField(max_length=200, verbose_name="企业名称")
    customer_name_normalized = models.CharField(
        max_length=200, verbose_name="规范化企业名称", db_index=True
    )
    tax_id = models.CharField(
        max_length=50, blank=True, null=True, verbose_name="统一社会信用代码/税号", db_index=True
    )
    legal_person = models.CharField(
        max_length=100, blank=True, null=True, verbose_name="法人"
    )
    phone = models.CharField(
        max_length=50, blank=True, null=True, verbose_name="联系电话"
    )
    email = models.EmailField(blank=True, null=True, verbose_name="电子邮箱")
    address = models.TextField(blank=True, null=True, verbose_name="地址")
    industry = models.CharField(
        max_length=100, blank=True, null=True, verbose_name="所属行业"
    )
    contact_person = models.CharField(
        max_length=100, blank=True, null=True, verbose_name="联系人"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
        verbose_name="状态",
        db_index=True,
    )
    master_customer = models.ForeignKey(
        MasterCustomer,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="source_records",
        verbose_name="关联主客户",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        db_table = "source_customer_records"
        verbose_name = "来源客户记录"
        verbose_name_plural = "来源客户记录表"
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.get_source_system_display()}] {self.customer_name}"

    def save(self, *args, **kwargs):
        self.customer_name_normalized = MasterCustomer.normalize_name(self.customer_name)
        super().save(*args, **kwargs)


class DuplicateCandidate(models.Model):
    STATUS_NEW = "new"
    STATUS_REVIEWED = "reviewed"
    STATUS_RESOLVED = "resolved"
    STATUS_DISMISSED = "dismissed"

    STATUS_CHOICES = [
        (STATUS_NEW, "新发现"),
        (STATUS_REVIEWED, "已查看"),
        (STATUS_RESOLVED, "已处理"),
        (STATUS_DISMISSED, "已忽略"),
    ]

    MATCH_TAX_ID = "tax_id"
    MATCH_NAME_PHONE = "name_phone"
    MATCH_NAME_EMAIL = "name_email"
    MATCH_NAME_ONLY = "name_only"

    MATCH_REASON_CHOICES = [
        (MATCH_TAX_ID, "税号完全匹配"),
        (MATCH_NAME_PHONE, "名称相似+电话匹配"),
        (MATCH_NAME_EMAIL, "名称相似+邮箱匹配"),
        (MATCH_NAME_ONLY, "名称高度相似"),
    ]

    source_record_1 = models.ForeignKey(
        SourceCustomerRecord,
        on_delete=models.CASCADE,
        related_name="candidate_as_first",
        verbose_name="来源记录1",
    )
    source_record_2 = models.ForeignKey(
        SourceCustomerRecord,
        on_delete=models.CASCADE,
        related_name="candidate_as_second",
        verbose_name="来源记录2",
    )
    match_reason = models.CharField(
        max_length=30,
        choices=MATCH_REASON_CHOICES,
        verbose_name="匹配原因",
    )
    match_score = models.DecimalField(
        max_digits=5, decimal_places=2, verbose_name="匹配分数"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_NEW,
        verbose_name="状态",
        db_index=True,
    )
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="reviewed_candidates",
        verbose_name="查看人",
    )
    reviewed_at = models.DateTimeField(blank=True, null=True, verbose_name="查看时间")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        db_table = "duplicate_candidates"
        verbose_name = "疑似重复候选"
        verbose_name_plural = "疑似重复候选表"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["source_record_1", "source_record_2"],
                name="unique_duplicate_pair",
            ),
        ]

    def __str__(self):
        return f"{self.source_record_1} <-> {self.source_record_2} ({self.get_match_reason_display()})"

    def mark_reviewed(self, user: User):
        self.status = self.STATUS_REVIEWED
        self.reviewed_by = user
        self.reviewed_at = timezone.now()
        self.save()


class MergeRequest(models.Model):
    STATUS_PENDING = "pending"
    STATUS_APPROVED = "approved"
    STATUS_REJECTED = "rejected"
    STATUS_MERGED = "merged"

    STATUS_CHOICES = [
        (STATUS_PENDING, "待审批"),
        (STATUS_APPROVED, "已批准"),
        (STATUS_REJECTED, "已拒绝"),
        (STATUS_MERGED, "已合并"),
    ]

    candidate = models.ForeignKey(
        DuplicateCandidate,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="merge_requests",
        verbose_name="关联候选",
    )
    source_record_ids = models.JSONField(
        default=list,
        verbose_name="待合并来源记录ID列表",
    )
    primary_source_record = models.ForeignKey(
        SourceCustomerRecord,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="as_primary_merge",
        verbose_name="主来源记录",
    )
    master_customer = models.ForeignKey(
        MasterCustomer,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="merge_requests",
        verbose_name="生成的主客户",
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
        verbose_name="状态",
        db_index=True,
    )
    requested_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="requested_merges",
        verbose_name="申请人",
    )
    requested_at = models.DateTimeField(auto_now_add=True, verbose_name="申请时间")
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="reviewed_merges",
        verbose_name="审批人",
    )
    reviewed_at = models.DateTimeField(blank=True, null=True, verbose_name="审批时间")
    review_comment = models.TextField(blank=True, null=True, verbose_name="审批意见")
    executed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="executed_merges",
        verbose_name="执行人",
    )
    executed_at = models.DateTimeField(blank=True, null=True, verbose_name="执行时间")
    field_diff = models.JSONField(
        blank=True, null=True, verbose_name="字段差异记录"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        db_table = "merge_requests"
        verbose_name = "合并请求"
        verbose_name_plural = "合并请求表"
        ordering = ["-created_at"]

    def __str__(self):
        return f"合并请求 #{self.id} - {self.get_status_display()}"

    def get_source_records(self):
        if not self.source_record_ids:
            return []
        from django.db.models import Case, When
        order = Case(*[When(pk=pk, then=pos) for pos, pk in enumerate(self.source_record_ids)])
        return list(
            SourceCustomerRecord.objects.filter(id__in=self.source_record_ids)
            .order_by(order)
        )

    def set_source_records(self, records):
        self.source_record_ids = [r.id for r in records]

    def approve(self, user: User, comment: str = ""):
        if self.status != self.STATUS_PENDING:
            raise ValueError("只能审批待审批状态的合并请求")
        self.status = self.STATUS_APPROVED
        self.reviewed_by = user
        self.reviewed_at = timezone.now()
        self.review_comment = comment
        self.save()

    def reject(self, user: User, comment: str = ""):
        if self.status != self.STATUS_PENDING:
            raise ValueError("只能拒绝待审批状态的合并请求")
        self.status = self.STATUS_REJECTED
        self.reviewed_by = user
        self.reviewed_at = timezone.now()
        self.review_comment = comment
        self.save()


class AuditLog(models.Model):
    ACTION_CREATE = "create"
    ACTION_UPDATE = "update"
    ACTION_DELETE = "delete"
    ACTION_MERGE = "merge"
    ACTION_APPROVE = "approve"
    ACTION_REJECT = "reject"
    ACTION_DETECT = "detect"

    ACTION_CHOICES = [
        (ACTION_CREATE, "创建"),
        (ACTION_UPDATE, "更新"),
        (ACTION_DELETE, "删除"),
        (ACTION_MERGE, "合并"),
        (ACTION_APPROVE, "审批通过"),
        (ACTION_REJECT, "审批拒绝"),
        (ACTION_DETECT, "重复检测"),
    ]

    TARGET_SOURCE_CUSTOMER = "source_customer"
    TARGET_MASTER_CUSTOMER = "master_customer"
    TARGET_DUPLICATE_CANDIDATE = "duplicate_candidate"
    TARGET_MERGE_REQUEST = "merge_request"
    TARGET_SYSTEM = "system"

    TARGET_TYPE_CHOICES = [
        (TARGET_SOURCE_CUSTOMER, "来源客户"),
        (TARGET_MASTER_CUSTOMER, "主客户"),
        (TARGET_DUPLICATE_CANDIDATE, "重复候选"),
        (TARGET_MERGE_REQUEST, "合并请求"),
        (TARGET_SYSTEM, "系统"),
    ]

    action = models.CharField(
        max_length=20,
        choices=ACTION_CHOICES,
        verbose_name="操作类型",
        db_index=True,
    )
    target_type = models.CharField(
        max_length=30,
        choices=TARGET_TYPE_CHOICES,
        verbose_name="目标类型",
        db_index=True,
    )
    target_id = models.BigIntegerField(
        blank=True, null=True, verbose_name="目标ID", db_index=True
    )
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="audit_logs",
        verbose_name="操作用户",
    )
    description = models.TextField(verbose_name="操作描述")
    details = models.JSONField(
        blank=True, null=True, verbose_name="详细信息"
    )
    ip_address = models.GenericIPAddressField(
        blank=True, null=True, verbose_name="IP地址"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="操作时间")

    class Meta:
        db_table = "audit_logs"
        verbose_name = "审计日志"
        verbose_name_plural = "审计日志表"
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.created_at}] {self.get_action_display()} - {self.description}"

    @classmethod
    def log(
        cls,
        action: str,
        target_type: str,
        target_id: int = None,
        user: User = None,
        description: str = "",
        details: dict = None,
        ip_address: str = None,
    ):
        return cls.objects.create(
            action=action,
            target_type=target_type,
            target_id=target_id,
            user=user,
            description=description,
            details=details or {},
            ip_address=ip_address,
        )
