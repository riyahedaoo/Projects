from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


class ApplicationStatus(Enum):
    QUEUED = "queued"
    IN_PROGRESS = "in_progress"
    SUBMITTED = "submitted"
    FAILED = "failed"
    SKIPPED = "skipped"


class PortalType(Enum):
    LINKEDIN = "linkedin"
    LEVER = "lever"
    GREENHOUSE = "greenhouse"
    GENERIC = "generic"


@dataclass
class Application:
    job_title: str
    company: str
    job_url: str
    portal_type: str
    status: ApplicationStatus = ApplicationStatus.QUEUED
    id: Optional[int] = None
    applied_at: Optional[datetime] = None
    error_message: Optional[str] = None
    resume_version: Optional[str] = None
    location: Optional[str] = None
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "job_title": self.job_title,
            "company": self.company,
            "job_url": self.job_url,
            "portal_type": self.portal_type,
            "status": self.status.value if isinstance(self.status, ApplicationStatus) else self.status,
            "applied_at": self.applied_at.isoformat() if self.applied_at else None,
            "error_message": self.error_message,
            "resume_version": self.resume_version,
            "location": self.location
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Application":
        status = data.get("status", "queued")
        if isinstance(status, str):
            status = ApplicationStatus(status)
        
        applied_at = data.get("applied_at")
        if isinstance(applied_at, str):
            applied_at = datetime.fromisoformat(applied_at)
        
        return cls(
            id=data.get("id"),
            job_title=data["job_title"],
            company=data["company"],
            job_url=data["job_url"],
            portal_type=data["portal_type"],
            status=status,
            applied_at=applied_at,
            error_message=data.get("error_message"),
            resume_version=data.get("resume_version"),
            location=data.get("location")
        )
