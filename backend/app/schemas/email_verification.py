from datetime import datetime

from pydantic import BaseModel


class EmailVerificationSummary(BaseModel):
    total_founders: int
    founders_with_email: int
    source_backed_emails: int
    email_coverage: float
    status_counts: dict[str, int]
    evidence_records: int
    mailbox_verified_count: int = 0


class FounderEmailResponse(BaseModel):
    founder_id: int
    founder_name: str
    startup_name: str
    email: str | None = None
    email_status: str
    email_confidence: float
    email_source: str
    email_checked_at: datetime | None = None
    mailbox_verified: bool = False
    evidence: list[dict]
    limitations: list[str]


class CompanyContactResponse(BaseModel):
    startup_id: int
    startup_name: str
    contacts: list[dict]
    total_contacts: int