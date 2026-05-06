import difflib
from typing import List, Tuple, Optional
from django.db import transaction
from django.utils import timezone
from .models import (
    SourceCustomerRecord,
    DuplicateCandidate,
    MergeRequest,
    MasterCustomer,
    AuditLog,
    User,
)


class DuplicateDetectionService:
    MIN_NAME_SIMILARITY = 0.7

    @classmethod
    def detect_duplicates(cls, records: Optional[List[SourceCustomerRecord]] = None) -> int:
        if records is None:
            records = list(
                SourceCustomerRecord.objects.filter(
                    status=SourceCustomerRecord.STATUS_PENDING
                ).order_by("id")
            )

        candidates_created = 0
        existing_pairs = set()

        existing_candidates = DuplicateCandidate.objects.values_list(
            "source_record_1_id", "source_record_2_id"
        )
        for r1_id, r2_id in existing_candidates:
            existing_pairs.add(tuple(sorted([r1_id, r2_id])))

        for i in range(len(records)):
            for j in range(i + 1, len(records)):
                record1 = records[i]
                record2 = records[j]

                pair_key = tuple(sorted([record1.id, record2.id]))
                if pair_key in existing_pairs:
                    continue

                match_result = cls._check_duplicate(record1, record2)
                if match_result:
                    match_reason, score = match_result
                    cls._create_candidate(
                        record1, record2, match_reason, score
                    )
                    candidates_created += 1
                    existing_pairs.add(pair_key)

        return candidates_created

    @classmethod
    def _check_duplicate(
        cls, r1: SourceCustomerRecord, r2: SourceCustomerRecord
    ) -> Optional[Tuple[str, float]]:
        if r1.tax_id and r2.tax_id and r1.tax_id.strip() == r2.tax_id.strip():
            return (DuplicateCandidate.MATCH_TAX_ID, 1.0)

        name_similarity = cls._calculate_name_similarity(
            r1.customer_name_normalized, r2.customer_name_normalized
        )

        if name_similarity >= cls.MIN_NAME_SIMILARITY:
            phone_match = cls._check_phone_match(r1.phone, r2.phone)
            if phone_match:
                return (DuplicateCandidate.MATCH_NAME_PHONE, 0.9)

            email_match = cls._check_email_match(r1.email, r2.email)
            if email_match:
                return (DuplicateCandidate.MATCH_NAME_EMAIL, 0.85)

            if name_similarity >= 0.9:
                return (DuplicateCandidate.MATCH_NAME_ONLY, name_similarity)

        return None

    @staticmethod
    def _calculate_name_similarity(name1: str, name2: str) -> float:
        if not name1 or not name2:
            return 0.0
        return difflib.SequenceMatcher(None, name1, name2).ratio()

    @staticmethod
    def _check_phone_match(phone1: Optional[str], phone2: Optional[str]) -> bool:
        if not phone1 or not phone2:
            return False
        phone1_clean = "".join(filter(str.isdigit, phone1))
        phone2_clean = "".join(filter(str.isdigit, phone2))
        return phone1_clean == phone2_clean and len(phone1_clean) >= 7

    @staticmethod
    def _check_email_match(email1: Optional[str], email2: Optional[str]) -> bool:
        if not email1 or not email2:
            return False
        return email1.strip().lower() == email2.strip().lower()

    @classmethod
    @transaction.atomic
    def _create_candidate(
        cls,
        r1: SourceCustomerRecord,
        r2: SourceCustomerRecord,
        match_reason: str,
        score: float,
    ) -> DuplicateCandidate:
        candidate = DuplicateCandidate.objects.create(
            source_record_1=r1,
            source_record_2=r2,
            match_reason=match_reason,
            match_score=score,
            status=DuplicateCandidate.STATUS_NEW,
        )

        AuditLog.log(
            action=AuditLog.ACTION_DETECT,
            target_type=AuditLog.TARGET_DUPLICATE_CANDIDATE,
            target_id=candidate.id,
            description=f"发现疑似重复: {r1.customer_name} <-> {r2.customer_name}, 原因: {candidate.get_match_reason_display()}",
            details={
                "record1_id": r1.id,
                "record2_id": r2.id,
                "match_reason": match_reason,
                "match_score": float(score),
            },
        )

        return candidate


class MergeService:
    @classmethod
    @transaction.atomic
    def create_merge_request(
        cls,
        candidate: DuplicateCandidate,
        primary_record_id: int,
        user: User,
    ) -> MergeRequest:
        records = [candidate.source_record_1, candidate.source_record_2]
        record_ids = [r.id for r in records]

        if primary_record_id not in record_ids:
            raise ValueError("主来源记录必须在候选记录中")

        primary_record = SourceCustomerRecord.objects.get(id=primary_record_id)

        merge_request = MergeRequest.objects.create(
            candidate=candidate,
            primary_source_record=primary_record,
            status=MergeRequest.STATUS_PENDING,
            requested_by=user,
            source_record_ids=record_ids,
        )

        candidate.status = DuplicateCandidate.STATUS_REVIEWED
        candidate.reviewed_by = user
        candidate.reviewed_at = timezone.now()
        candidate.save()

        AuditLog.log(
            action=AuditLog.ACTION_CREATE,
            target_type=AuditLog.TARGET_MERGE_REQUEST,
            target_id=merge_request.id,
            user=user,
            description=f"创建合并请求，主记录: {primary_record.customer_name}",
            details={
                "candidate_id": candidate.id,
                "primary_record_id": primary_record_id,
                "record_ids": record_ids,
            },
        )

        return merge_request

    @classmethod
    @transaction.atomic
    def create_merge_request_from_records(
        cls,
        record_ids: List[int],
        primary_record_id: int,
        user: User,
    ) -> MergeRequest:
        if len(record_ids) < 2:
            raise ValueError("至少需要2条记录才能合并")

        if primary_record_id not in record_ids:
            raise ValueError("主来源记录必须在待合并记录中")

        records = list(
            SourceCustomerRecord.objects.filter(
                id__in=record_ids,
                status=SourceCustomerRecord.STATUS_PENDING,
            )
        )

        if len(records) != len(record_ids):
            raise ValueError("部分记录不存在或已被处理")

        primary_record = SourceCustomerRecord.objects.get(id=primary_record_id)

        merge_request = MergeRequest.objects.create(
            primary_source_record=primary_record,
            status=MergeRequest.STATUS_PENDING,
            requested_by=user,
            source_record_ids=record_ids,
        )

        AuditLog.log(
            action=AuditLog.ACTION_CREATE,
            target_type=AuditLog.TARGET_MERGE_REQUEST,
            target_id=merge_request.id,
            user=user,
            description=f"创建合并请求（指定记录），主记录: {primary_record.customer_name}",
            details={
                "primary_record_id": primary_record_id,
                "record_ids": record_ids,
            },
        )

        return merge_request

    @classmethod
    @transaction.atomic
    def execute_merge(cls, merge_request: MergeRequest, user: User) -> MasterCustomer:
        if merge_request.status != MergeRequest.STATUS_APPROVED:
            raise ValueError("只能执行已批准的合并请求")

        primary = merge_request.primary_source_record
        records = merge_request.get_source_records()

        if primary not in records:
            raise ValueError("主记录不在待合并记录中")

        field_diff = cls._calculate_field_diff(records, primary)

        master = cls._create_master_customer(primary, records)

        for record in records:
            record.status = SourceCustomerRecord.STATUS_MERGED
            record.master_customer = master
            record.save()

        merge_request.status = MergeRequest.STATUS_MERGED
        merge_request.master_customer = master
        merge_request.executed_by = user
        merge_request.executed_at = timezone.now()
        merge_request.field_diff = field_diff
        merge_request.save()

        if merge_request.candidate:
            merge_request.candidate.status = DuplicateCandidate.STATUS_RESOLVED
            merge_request.candidate.save()

        AuditLog.log(
            action=AuditLog.ACTION_MERGE,
            target_type=AuditLog.TARGET_MASTER_CUSTOMER,
            target_id=master.id,
            user=user,
            description=f"执行合并，生成主客户: {master.customer_name}",
            details={
                "merge_request_id": merge_request.id,
                "primary_record_id": primary.id,
                "merged_record_ids": [r.id for r in records],
                "field_diff": field_diff,
            },
        )

        return master

    @staticmethod
    def _calculate_field_diff(
        records: List[SourceCustomerRecord], primary: SourceCustomerRecord
    ) -> dict:
        diff = {}
        fields_to_compare = [
            "customer_name",
            "tax_id",
            "legal_person",
            "phone",
            "email",
            "address",
            "industry",
        ]

        for field in fields_to_compare:
            primary_value = getattr(primary, field)
            values = {getattr(r, field) for r in records}

            if len(values) > 1:
                diff[field] = {
                    "primary": str(primary_value) if primary_value else None,
                    "all_values": [
                        {"record_id": r.id, "value": str(getattr(r, field)) if getattr(r, field) else None}
                        for r in records
                    ],
                }

        return diff

    @staticmethod
    def _create_master_customer(
        primary: SourceCustomerRecord, records: List[SourceCustomerRecord]
    ) -> MasterCustomer:
        def get_best_value(field: str):
            primary_value = getattr(primary, field)
            if primary_value:
                return primary_value
            for r in records:
                val = getattr(r, field)
                if val:
                    return val
            return None

        master = MasterCustomer.objects.create(
            customer_name=primary.customer_name,
            customer_name_normalized=primary.customer_name_normalized,
            tax_id=get_best_value("tax_id"),
            legal_person=get_best_value("legal_person"),
            phone=get_best_value("phone"),
            email=get_best_value("email"),
            address=get_best_value("address"),
            industry=get_best_value("industry"),
            golden_source=MasterCustomer.GOLDEN_SOURCE_MERGE,
        )

        return master
