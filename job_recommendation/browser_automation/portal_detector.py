from enum import Enum
from urllib.parse import urlparse


class PortalType(Enum):
    LINKEDIN = "linkedin"
    LEVER = "lever"
    GREENHOUSE = "greenhouse"
    GENERIC = "generic"


def detect_portal(url: str) -> PortalType:
    """Detect the job portal type from URL."""
    parsed = urlparse(url.lower())
    domain = parsed.netloc
    path = parsed.path
    
    # LinkedIn
    if "linkedin.com" in domain:
        return PortalType.LINKEDIN
    
    # Lever ATS
    if "lever.co" in domain or "jobs.lever.co" in domain:
        return PortalType.LEVER
    
    # Greenhouse ATS
    if "greenhouse.io" in domain or "boards.greenhouse.io" in domain:
        return PortalType.GREENHOUSE
    
    # Check path patterns for embedded ATS
    if "/jobs.lever.co/" in url or "lever.co" in url:
        return PortalType.LEVER
    
    if "/boards.greenhouse.io/" in url or "greenhouse.io" in url:
        return PortalType.GREENHOUSE
    
    # Default to generic handler
    return PortalType.GENERIC


def get_portal_name(portal_type: PortalType) -> str:
    """Get human-readable portal name."""
    names = {
        PortalType.LINKEDIN: "LinkedIn",
        PortalType.LEVER: "Lever",
        PortalType.GREENHOUSE: "Greenhouse",
        PortalType.GENERIC: "Company Career Page"
    }
    return names.get(portal_type, "Unknown")
