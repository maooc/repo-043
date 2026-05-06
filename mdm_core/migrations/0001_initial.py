import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("auth", "0012_alter_user_first_name_max_length"),
    ]

    operations = [
        migrations.CreateModel(
            name="User",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("password", models.CharField(max_length=128, verbose_name="password")),
                ("last_login", models.DateTimeField(blank=True, null=True, verbose_name="last login")),
                (
                    "is_superuser",
                    models.BooleanField(
                        default=False,
                        help_text="Designates that this user has all permissions without explicitly assigning them.",
                        verbose_name="superuser status",
                    ),
                ),
                ("username", models.CharField(max_length=150, unique=True, verbose_name="username")),
                ("first_name", models.CharField(blank=True, max_length=150, verbose_name="first name")),
                ("last_name", models.CharField(blank=True, max_length=150, verbose_name="last name")),
                ("email", models.EmailField(blank=True, max_length=254, verbose_name="email address")),
                (
                    "is_staff",
                    models.BooleanField(
                        default=False,
                        help_text="Designates whether the user can log into this admin site.",
                        verbose_name="staff status",
                    ),
                ),
                (
                    "is_active",
                    models.BooleanField(
                        default=True,
                        help_text="Designates whether this user should be treated as active. Unselect this instead of deleting accounts.",
                        verbose_name="active",
                    ),
                ),
                ("date_joined", models.DateTimeField(default=django.utils.timezone.now, verbose_name="date joined")),
                (
                    "role",
                    models.CharField(
                        choices=[("admin", "系统管理员"), ("steward", "数据管理员"), ("viewer", "查看者")],
                        default="viewer",
                        max_length=20,
                    ),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "groups",
                    models.ManyToManyField(
                        blank=True,
                        help_text="The groups this user belongs to. A user will get all permissions granted to each of their groups.",
                        related_name="user_set",
                        related_query_name="user",
                        to="auth.Group",
                        verbose_name="groups",
                    ),
                ),
                (
                    "user_permissions",
                    models.ManyToManyField(
                        blank=True,
                        help_text="Specific permissions for this user.",
                        related_name="user_set",
                        related_query_name="user",
                        to="auth.Permission",
                        verbose_name="user permissions",
                    ),
                ),
            ],
            options={
                "verbose_name": "用户",
                "verbose_name_plural": "用户表",
                "db_table": "users",
            },
        ),
        migrations.CreateModel(
            name="MasterCustomer",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("customer_name", models.CharField(max_length=200, verbose_name="企业名称")),
                (
                    "customer_name_normalized",
                    models.CharField(db_index=True, max_length=200, verbose_name="规范化企业名称"),
                ),
                (
                    "tax_id",
                    models.CharField(
                        blank=True, db_index=True, max_length=50, null=True, verbose_name="统一社会信用代码/税号"
                    ),
                ),
                (
                    "legal_person",
                    models.CharField(blank=True, max_length=100, null=True, verbose_name="法人"),
                ),
                (
                    "phone",
                    models.CharField(blank=True, max_length=50, null=True, verbose_name="联系电话"),
                ),
                (
                    "email",
                    models.EmailField(blank=True, max_length=254, null=True, verbose_name="电子邮箱"),
                ),
                ("address", models.TextField(blank=True, null=True, verbose_name="地址")),
                (
                    "industry",
                    models.CharField(blank=True, max_length=100, null=True, verbose_name="所属行业"),
                ),
                (
                    "golden_source",
                    models.CharField(
                        choices=[("manual", "手动创建"), ("merge", "合并生成")],
                        default="manual",
                        max_length=20,
                        verbose_name="数据来源",
                    ),
                ),
                ("is_active", models.BooleanField(default=True, verbose_name="是否有效")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="创建时间")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="更新时间")),
            ],
            options={
                "verbose_name": "主客户",
                "verbose_name_plural": "主客户表",
                "db_table": "master_customers",
                "ordering": ["-created_at"],
            },
        ),
        migrations.CreateModel(
            name="SourceCustomerRecord",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "source_system",
                    models.CharField(
                        choices=[
                            ("CRM", "CRM系统"),
                            ("ERP", "ERP系统"),
                            ("AFTER_SALE", "售后系统"),
                            ("MANUAL", "手动录入"),
                        ],
                        db_index=True,
                        default="MANUAL",
                        max_length=20,
                        verbose_name="来源系统",
                    ),
                ),
                (
                    "source_id",
                    models.CharField(
                        blank=True, db_index=True, max_length=100, null=True, verbose_name="来源系统ID"
                    ),
                ),
                ("customer_name", models.CharField(max_length=200, verbose_name="企业名称")),
                (
                    "customer_name_normalized",
                    models.CharField(db_index=True, max_length=200, verbose_name="规范化企业名称"),
                ),
                (
                    "tax_id",
                    models.CharField(
                        blank=True, db_index=True, max_length=50, null=True, verbose_name="统一社会信用代码/税号"
                    ),
                ),
                (
                    "legal_person",
                    models.CharField(blank=True, max_length=100, null=True, verbose_name="法人"),
                ),
                (
                    "phone",
                    models.CharField(blank=True, max_length=50, null=True, verbose_name="联系电话"),
                ),
                (
                    "email",
                    models.EmailField(blank=True, max_length=254, null=True, verbose_name="电子邮箱"),
                ),
                ("address", models.TextField(blank=True, null=True, verbose_name="地址")),
                (
                    "industry",
                    models.CharField(blank=True, max_length=100, null=True, verbose_name="所属行业"),
                ),
                (
                    "contact_person",
                    models.CharField(blank=True, max_length=100, null=True, verbose_name="联系人"),
                ),
                (
                    "status",
                    models.CharField(
                        choices=[("pending", "待处理"), ("merged", "已合并"), ("discarded", "已废弃")],
                        db_index=True,
                        default="pending",
                        max_length=20,
                        verbose_name="状态",
                    ),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="创建时间")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="更新时间")),
                (
                    "master_customer",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="source_records",
                        to="mdm_core.mastercustomer",
                        verbose_name="关联主客户",
                    ),
                ),
            ],
            options={
                "verbose_name": "来源客户记录",
                "verbose_name_plural": "来源客户记录表",
                "db_table": "source_customer_records",
                "ordering": ["-created_at"],
            },
        ),
        migrations.CreateModel(
            name="DuplicateCandidate",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "match_reason",
                    models.CharField(
                        choices=[
                            ("tax_id", "税号完全匹配"),
                            ("name_phone", "名称相似+电话匹配"),
                            ("name_email", "名称相似+邮箱匹配"),
                            ("name_only", "名称高度相似"),
                        ],
                        max_length=30,
                        verbose_name="匹配原因",
                    ),
                ),
                ("match_score", models.DecimalField(decimal_places=2, max_digits=5, verbose_name="匹配分数")),
                (
                    "status",
                    models.CharField(
                        choices=[
                            ("new", "新发现"),
                            ("reviewed", "已查看"),
                            ("resolved", "已处理"),
                            ("dismissed", "已忽略"),
                        ],
                        db_index=True,
                        default="new",
                        max_length=20,
                        verbose_name="状态",
                    ),
                ),
                ("reviewed_at", models.DateTimeField(blank=True, null=True, verbose_name="查看时间")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="创建时间")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="更新时间")),
                (
                    "reviewed_by",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="reviewed_candidates",
                        to="mdm_core.user",
                        verbose_name="查看人",
                    ),
                ),
                (
                    "source_record_1",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="candidate_as_first",
                        to="mdm_core.sourcecustomerrecord",
                        verbose_name="来源记录1",
                    ),
                ),
                (
                    "source_record_2",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="candidate_as_second",
                        to="mdm_core.sourcecustomerrecord",
                        verbose_name="来源记录2",
                    ),
                ),
            ],
            options={
                "verbose_name": "疑似重复候选",
                "verbose_name_plural": "疑似重复候选表",
                "db_table": "duplicate_candidates",
                "ordering": ["-created_at"],
                "constraints": [
                    models.UniqueConstraint(
                        fields=["source_record_1", "source_record_2"], name="unique_duplicate_pair"
                    )
                ],
            },
        ),
        migrations.CreateModel(
            name="MergeRequest",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "status",
                    models.CharField(
                        choices=[
                            ("pending", "待审批"),
                            ("approved", "已批准"),
                            ("rejected", "已拒绝"),
                            ("merged", "已合并"),
                        ],
                        db_index=True,
                        default="pending",
                        max_length=20,
                        verbose_name="状态",
                    ),
                ),
                ("requested_at", models.DateTimeField(auto_now_add=True, verbose_name="申请时间")),
                ("reviewed_at", models.DateTimeField(blank=True, null=True, verbose_name="审批时间")),
                ("review_comment", models.TextField(blank=True, null=True, verbose_name="审批意见")),
                ("executed_at", models.DateTimeField(blank=True, null=True, verbose_name="执行时间")),
                ("field_diff", models.JSONField(blank=True, null=True, verbose_name="字段差异记录")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="创建时间")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="更新时间")),
                ("source_record_ids", models.JSONField(default=list, verbose_name="待合并来源记录ID列表")),
                (
                    "candidate",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="merge_requests",
                        to="mdm_core.duplicatecandidate",
                        verbose_name="关联候选",
                    ),
                ),
                (
                    "executed_by",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="executed_merges",
                        to="mdm_core.user",
                        verbose_name="执行人",
                    ),
                ),
                (
                    "master_customer",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="merge_requests",
                        to="mdm_core.mastercustomer",
                        verbose_name="生成的主客户",
                    ),
                ),
                (
                    "primary_source_record",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="as_primary_merge",
                        to="mdm_core.sourcecustomerrecord",
                        verbose_name="主来源记录",
                    ),
                ),
                (
                    "requested_by",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="requested_merges",
                        to="mdm_core.user",
                        verbose_name="申请人",
                    ),
                ),
                (
                    "reviewed_by",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="reviewed_merges",
                        to="mdm_core.user",
                        verbose_name="审批人",
                    ),
                ),
            ],
            options={
                "verbose_name": "合并请求",
                "verbose_name_plural": "合并请求表",
                "db_table": "merge_requests",
                "ordering": ["-created_at"],
            },
        ),
        migrations.CreateModel(
            name="AuditLog",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "action",
                    models.CharField(
                        choices=[
                            ("create", "创建"),
                            ("update", "更新"),
                            ("delete", "删除"),
                            ("merge", "合并"),
                            ("approve", "审批通过"),
                            ("reject", "审批拒绝"),
                            ("detect", "重复检测"),
                        ],
                        db_index=True,
                        max_length=20,
                        verbose_name="操作类型",
                    ),
                ),
                (
                    "target_type",
                    models.CharField(
                        choices=[
                            ("source_customer", "来源客户"),
                            ("master_customer", "主客户"),
                            ("duplicate_candidate", "重复候选"),
                            ("merge_request", "合并请求"),
                            ("system", "系统"),
                        ],
                        db_index=True,
                        max_length=30,
                        verbose_name="目标类型",
                    ),
                ),
                (
                    "target_id",
                    models.BigIntegerField(blank=True, db_index=True, null=True, verbose_name="目标ID"),
                ),
                ("description", models.TextField(verbose_name="操作描述")),
                ("details", models.JSONField(blank=True, null=True, verbose_name="详细信息")),
                (
                    "ip_address",
                    models.GenericIPAddressField(blank=True, null=True, verbose_name="IP地址"),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="操作时间")),
                (
                    "user",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="audit_logs",
                        to="mdm_core.user",
                        verbose_name="操作用户",
                    ),
                ),
            ],
            options={
                "verbose_name": "审计日志",
                "verbose_name_plural": "审计日志表",
                "db_table": "audit_logs",
                "ordering": ["-created_at"],
            },
        ),
    ]
