import asyncio
from typing import Optional
from browser_use import Agent, Browser
from browser_use.llm.openai.chat import ChatOpenAI


class LinkedInHandler:
    """Handler for LinkedIn Easy Apply applications."""
    
    def __init__(self, llm: ChatOpenAI = None):
        self.llm = llm or ChatOpenAI(model="gpt-4o-mini")
    
    async def apply(
        self,
        job_url: str,
        credentials: dict,
        user_profile: dict,
        resume_path: str
    ) -> dict:
        """
        Apply to a LinkedIn job using Easy Apply.
        
        Returns:
            dict with keys: success, message, error
        """
        browser = Browser(
            headless=False,  # Set True for production
            disable_security=True
        )
        
        try:
            # Build the task prompt for browser-use agent
            task = self._build_task_prompt(job_url, credentials, user_profile, resume_path)
            
            agent = Agent(
                task=task,
                llm=self.llm,
                browser=browser,
                use_vision=False,  # Faster - use DOM instead of screenshots
                max_actions_per_step=10,  # More actions before re-evaluating
                use_thinking=False,  # Skip reasoning steps
            )
            
            result = await agent.run()
            
            # Check if application was successful
            if self._check_success(result):
                return {
                    "success": True,
                    "message": "Application submitted successfully",
                    "error": None
                }
            else:
                return {
                    "success": False,
                    "message": "Application may not have completed",
                    "error": str(result)
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": "Application failed",
                "error": str(e)
            }
        finally:
            await browser.stop()
    
    def _build_task_prompt(
        self,
        job_url: str,
        credentials: dict,
        user_profile: dict,
        resume_path: str
    ) -> str:
        """Build the task prompt for the browser-use agent."""
        
        return f"""
        You are on a LinkedIn job page. Your task is to apply for this job.
        
        STEP 1: Click the "Easy Apply" or "Apply" button on the page. It's usually a blue button. Click it NOW.
        
        STEP 2: After clicking:
        - If a modal/popup opens on LinkedIn, fill the form there.
        - If you are redirected to a company career portal, find and click the "Apply" or "Apply Now" button on that page too.
        
        STEP 3: Fill the application form (on LinkedIn or company portal):
        - Only fill EMPTY fields. If a field already has a value, skip it.
        - Name: {user_profile.get('name', '')}
        - Email: {credentials.get('email')}
        - Phone: {user_profile.get('phone', '')}
        - Resume: Upload from {resume_path}
        
        STEP 4: Click "Next" to go through each step. Click "Submit" or "Submit Application" at the end.
        
        If already applied, report that.
        """
    
    def _check_success(self, result) -> bool:
        """Check if the application was successful based on agent result."""
        if result is None:
            return False
        
        result_str = str(result).lower()
        success_indicators = [
            "application submitted",
            "successfully applied",
            "application sent",
            "thank you for applying",
            "application complete"
        ]
        
        failure_indicators = [
            "already applied",
            "captcha",
            "error",
            "failed",
            "not available"
        ]
        
        for indicator in success_indicators:
            if indicator in result_str:
                return True
        
        for indicator in failure_indicators:
            if indicator in result_str:
                return False
        
        # Default to uncertain
        return False
