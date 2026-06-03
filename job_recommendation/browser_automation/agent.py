import asyncio
from typing import Optional
from browser_use.llm.openai.chat import ChatOpenAI

from .portal_detector import detect_portal, PortalType
from .linkedin_handler import LinkedInHandler
from .lever_handler import LeverHandler
from .greenhouse_handler import GreenhouseHandler
from .generic_handler import GenericHandler
from credentials.vault import CredentialVault
from tracking.database import ApplicationTracker
from tracking.models import Application, ApplicationStatus


class JobApplicationAgent:
    """Main agent that orchestrates job applications across different portals."""
    
    def __init__(
        self,
        vault: CredentialVault = None,
        tracker: ApplicationTracker = None,
        llm: ChatOpenAI = None
    ):
        self.vault = vault or CredentialVault()
        self.tracker = tracker or ApplicationTracker()
        self.llm = llm or ChatOpenAI(model="gpt-4o-mini")
        
        # Initialize handlers
        self.linkedin_handler = LinkedInHandler(self.llm)
        self.lever_handler = LeverHandler(self.llm)
        self.greenhouse_handler = GreenhouseHandler(self.llm)
        self.generic_handler = GenericHandler(self.llm)
    
    async def apply_to_job(
        self,
        job: dict,
        user_profile: dict,
        resume_path: str
    ) -> dict:
        """
        Apply to a single job.
        
        Args:
            job: Job details with keys: url, title, company, location
            user_profile: User's profile information
            resume_path: Path to resume PDF
            
        Returns:
            dict with keys: success, message, error, portal_type
        """
        job_url = job.get("url") or job.get("job_url")
        
        if not job_url:
            return {
                "success": False,
                "message": "No job URL provided",
                "error": "Missing URL",
                "portal_type": None
            }
        
        # Check if already applied
        if self.tracker.is_already_applied(job_url):
            return {
                "success": False,
                "message": "Already applied to this job",
                "error": "Duplicate application",
                "portal_type": None
            }
        
        # Detect portal type
        portal_type = detect_portal(job_url)
        
        # Create application record
        application = Application(
            job_title=job.get("title", "Unknown"),
            company=job.get("company", "Unknown"),
            job_url=job_url,
            portal_type=portal_type.value,
            status=ApplicationStatus.IN_PROGRESS,
            resume_version=resume_path,
            location=job.get("location")
        )
        self.tracker.add_application(application)
        self.tracker.update_status(job_url, ApplicationStatus.IN_PROGRESS)
        
        try:
            # Route to appropriate handler
            if portal_type == PortalType.LINKEDIN:
                credentials = self.vault.get_credential("linkedin")
                if not credentials:
                    raise ValueError("LinkedIn credentials not found. Please add them in settings.")
                result = await self.linkedin_handler.apply(
                    job_url, credentials, user_profile, resume_path
                )
            
            elif portal_type == PortalType.LEVER:
                result = await self.lever_handler.apply(
                    job_url, user_profile, resume_path
                )
            
            elif portal_type == PortalType.GREENHOUSE:
                result = await self.greenhouse_handler.apply(
                    job_url, user_profile, resume_path
                )
            
            else:  # GENERIC
                result = await self.generic_handler.apply(
                    job_url, user_profile, resume_path
                )
            
            # Update tracking status
            if result.get("success"):
                self.tracker.update_status(job_url, ApplicationStatus.SUBMITTED)
            else:
                self.tracker.update_status(
                    job_url, 
                    ApplicationStatus.FAILED, 
                    result.get("error")
                )
            
            result["portal_type"] = portal_type.value
            return result
            
        except Exception as e:
            self.tracker.update_status(job_url, ApplicationStatus.FAILED, str(e))
            return {
                "success": False,
                "message": "Application failed with exception",
                "error": str(e),
                "portal_type": portal_type.value
            }
    
    async def apply_to_jobs_batch(
        self,
        jobs: list[dict],
        user_profile: dict,
        resume_path: str,
        delay_between: int = 30
    ) -> list[dict]:
        """
        Apply to multiple jobs sequentially.
        
        Args:
            jobs: List of job dictionaries
            user_profile: User's profile information
            resume_path: Path to resume PDF
            delay_between: Seconds to wait between applications (to avoid rate limiting)
            
        Returns:
            List of results for each job
        """
        results = []
        
        for i, job in enumerate(jobs):
            print(f"Applying to job {i+1}/{len(jobs)}: {job.get('title', 'Unknown')} at {job.get('company', 'Unknown')}")
            
            result = await self.apply_to_job(job, user_profile, resume_path)
            result["job"] = job
            results.append(result)
            
            # Wait between applications to avoid rate limiting
            if i < len(jobs) - 1 and delay_between > 0:
                print(f"Waiting {delay_between} seconds before next application...")
                await asyncio.sleep(delay_between)
        
        return results
    
    def get_application_stats(self) -> dict:
        """Get statistics about applications."""
        return self.tracker.get_stats()
    
    def get_all_applications(self, status: ApplicationStatus = None) -> list[Application]:
        """Get all tracked applications."""
        return self.tracker.get_all_applications(status)


def run_application_sync(
    job: dict,
    user_profile: dict,
    resume_path: str,
    vault: CredentialVault = None,
    tracker: ApplicationTracker = None
) -> dict:
    """Synchronous wrapper for applying to a single job."""
    agent = JobApplicationAgent(vault=vault, tracker=tracker)
    return asyncio.run(agent.apply_to_job(job, user_profile, resume_path))


def run_batch_applications_sync(
    jobs: list[dict],
    user_profile: dict,
    resume_path: str,
    delay_between: int = 30,
    vault: CredentialVault = None,
    tracker: ApplicationTracker = None
) -> list[dict]:
    """Synchronous wrapper for applying to multiple jobs."""
    agent = JobApplicationAgent(vault=vault, tracker=tracker)
    return asyncio.run(agent.apply_to_jobs_batch(jobs, user_profile, resume_path, delay_between))
