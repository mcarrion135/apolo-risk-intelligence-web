from pathlib import Path
from typing import Any
from .audit import AuditRepository, evaluation_to_audit_fields
from .review import HumanReviewRepository

class TraceabilityService:
    def __init__(
        self,
        audit_path: Path,
        review_path: Path,
        model_version: str = "APOLO-1.0",
    ):
        self.audit = AuditRepository(audit_path)
        self.reviews = HumanReviewRepository(review_path)
        self.model_version = model_version

    def register_evaluation(self, result: Any, actor: str = "sistema"):
        fields = evaluation_to_audit_fields(result)
        return self.audit.append(
            event_type="evaluacion",
            actor=actor,
            model_version=self.model_version,
            metadata={"source": "application_service"},
            **fields,
        )

    def register_human_review(
        self,
        *,
        evaluation_id: str,
        client_reference: str,
        reviewer: str,
        original_decision: str,
        final_decision: str,
        reason: str,
        evidence_checked: str,
    ):
        review = self.reviews.create(
            evaluation_id=evaluation_id,
            client_reference=client_reference,
            reviewer=reviewer,
            original_decision=original_decision,
            final_decision=final_decision,
            reason=reason,
            evidence_checked=evidence_checked,
        )
        event = self.audit.append(
            event_type="revision_humana",
            evaluation_id=evaluation_id,
            client_reference=client_reference,
            actor=reviewer,
            model_version=self.model_version,
            decision=original_decision,
            human_review_required=True,
            human_review_status=review.status,
            human_review_decision=review.final_decision,
            human_review_reason=review.reason,
            metadata={
                "review_id": review.review_id,
                "evidence_checked": review.evidence_checked,
            },
        )
        return {"review": review, "audit_event": event}
