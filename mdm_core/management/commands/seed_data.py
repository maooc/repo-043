from django.core.management.base import BaseCommand
from django.db import transaction
from mdm_core.models import (
    User,
    SourceCustomerRecord,
    MasterCustomer,
    DuplicateCandidate,
)
from mdm_core.services import DuplicateDetectionService


class Command(BaseCommand):
    help = "初始化种子数据：创建测试账号、来源客户数据"

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write("开始初始化种子数据...")

        self._create_users()
        self._create_source_customers()
        self._run_duplicate_detection()

        self.stdout.write(self.style.SUCCESS("种子数据初始化完成！"))
        self.stdout.write("\n测试账号：")
        self.stdout.write("  admin  (系统管理员): admin / admin123")
        self.stdout.write("  steward (数据管理员): steward / steward123")
        self.stdout.write("  viewer  (查看者): viewer / viewer123")

    def _create_users(self):
        self.stdout.write("  -> 创建测试账号...")

        admin_user, created = User.objects.get_or_create(
            username="admin",
            defaults={
                "email": "admin@mdm.com",
                "is_staff": True,
                "is_superuser": True,
                "role": User.ROLE_ADMIN,
            },
        )
        if created:
            admin_user.set_password("admin123")
            admin_user.save()
            self.stdout.write(f"    已创建: admin (系统管理员)")
        else:
            self.stdout.write(f"    已存在: admin (系统管理员)")

        steward_user, created = User.objects.get_or_create(
            username="steward",
            defaults={
                "email": "steward@mdm.com",
                "is_staff": True,
                "is_superuser": False,
                "role": User.ROLE_STEWARD,
            },
        )
        if created:
            steward_user.set_password("steward123")
            steward_user.save()
            self.stdout.write(f"    已创建: steward (数据管理员)")
        else:
            self.stdout.write(f"    已存在: steward (数据管理员)")

        viewer_user, created = User.objects.get_or_create(
            username="viewer",
            defaults={
                "email": "viewer@mdm.com",
                "is_staff": False,
                "is_superuser": False,
                "role": User.ROLE_VIEWER,
            },
        )
        if created:
            viewer_user.set_password("viewer123")
            viewer_user.save()
            self.stdout.write(f"    已创建: viewer (查看者)")
        else:
            self.stdout.write(f"    已存在: viewer (查看者)")

    def _create_source_customers(self):
        self.stdout.write("  -> 创建来源客户数据...")

        existing_count = SourceCustomerRecord.objects.count()
        if existing_count > 0:
            self.stdout.write(f"    已存在 {existing_count} 条来源客户记录，跳过创建")
            return

        customers = [
            {
                "source_system": SourceCustomerRecord.SOURCE_CRM,
                "source_id": "CRM-001",
                "customer_name": "上海华为技术有限公司",
                "tax_id": "913100006624319959",
                "legal_person": "徐直军",
                "phone": "021-68888888",
                "email": "contact@huawei-sh.com",
                "address": "上海市浦东新区张江高科技园区",
                "industry": "信息技术",
                "contact_person": "张经理",
            },
            {
                "source_system": SourceCustomerRecord.SOURCE_ERP,
                "source_id": "ERP-010",
                "customer_name": "上海华为技术公司",
                "tax_id": "913100006624319959",
                "legal_person": "徐直军",
                "phone": "021-68888888",
                "email": "erp-support@huawei.com",
                "address": "上海市浦东新区张江",
                "industry": "IT通信",
                "contact_person": "李工",
            },
            {
                "source_system": SourceCustomerRecord.SOURCE_AFTER_SALE,
                "source_id": "AS-050",
                "customer_name": "华为技术(上海)有限公司",
                "tax_id": "",
                "legal_person": "",
                "phone": "021-68888888",
                "email": "",
                "address": "上海市浦东新区",
                "industry": "",
                "contact_person": "王先生",
            },
            {
                "source_system": SourceCustomerRecord.SOURCE_CRM,
                "source_id": "CRM-002",
                "customer_name": "阿里巴巴集团控股有限公司",
                "tax_id": "91330000745824470A",
                "legal_person": "张勇",
                "phone": "0571-88888888",
                "email": "contact@alibaba.com",
                "address": "浙江省杭州市余杭区文一西路",
                "industry": "电子商务",
                "contact_person": "赵经理",
            },
            {
                "source_system": SourceCustomerRecord.SOURCE_ERP,
                "source_id": "ERP-011",
                "customer_name": "阿里集团",
                "tax_id": "91330000745824470A",
                "legal_person": "张勇",
                "phone": "0571-88888888",
                "email": "erp@alibaba-inc.com",
                "address": "杭州",
                "industry": "互联网",
                "contact_person": "孙工",
            },
            {
                "source_system": SourceCustomerRecord.SOURCE_MANUAL,
                "source_id": "MANUAL-001",
                "customer_name": "腾讯科技(深圳)有限公司",
                "tax_id": "91440300770880380B",
                "legal_person": "马化腾",
                "phone": "0755-86013388",
                "email": "contact@tencent.com",
                "address": "深圳市南山区高新科技园",
                "industry": "互联网服务",
                "contact_person": "周总",
            },
            {
                "source_system": SourceCustomerRecord.SOURCE_CRM,
                "source_id": "CRM-003",
                "customer_name": "百度在线网络技术(北京)有限公司",
                "tax_id": "911100007718589458",
                "legal_person": "李彦宏",
                "phone": "010-59928888",
                "email": "contact@baidu.com",
                "address": "北京市海淀区上地十街",
                "industry": "搜索引擎",
                "contact_person": "吴经理",
            },
            {
                "source_system": SourceCustomerRecord.SOURCE_AFTER_SALE,
                "source_id": "AS-051",
                "customer_name": "字节跳动有限公司",
                "tax_id": "",
                "legal_person": "张一鸣",
                "phone": "010-88888888",
                "email": "",
                "address": "北京市海淀区",
                "industry": "移动互联网",
                "contact_person": "郑工",
            },
        ]

        created_count = 0
        for data in customers:
            record = SourceCustomerRecord.objects.create(**data)
            created_count += 1

        self.stdout.write(f"    已创建 {created_count} 条来源客户记录")

    def _run_duplicate_detection(self):
        self.stdout.write("  -> 执行重复检测...")

        existing_candidates = DuplicateCandidate.objects.count()
        if existing_candidates > 0:
            self.stdout.write(f"    已存在 {existing_candidates} 个重复候选，跳过检测")
            return

        count = DuplicateDetectionService.detect_duplicates()
        self.stdout.write(f"    发现 {count} 个疑似重复候选")
