import asyncio
from typing import Optional
from browser_use import Agent, Browser
from browser_use.llm.openai.chat import ChatOpenAI


class LeverHandler:
    """Handler for Lever ATS job applications."""
    
    def __init__(self, llm: ChatOpenAI = None):
        self.llm = llm or ChatOpenAI(model="gpt-4o-mini")
    
    async def apply(
        self,
        job_url: str,
        user_profile: dict,
        resume_path: str
    ) -> dict:
        """
        Apply to a job on Lever ATS.
        
        Lever typically has a simple form:
        - Name, Email, Phone
        - Resume upload
        - Optional: LinkedIn, Website, Cover Letter
        - Custom questions
        """
        browser = Browser(
            headless=False,
            disable_security=True
        )
        
        try:
            task = self._build_task_prompt(job_url, user_profile, resume_path)
            
            agent = Agent(
                task=task,
                llm=self.llm,
                browser=browser,
                use_vision=False,
                max_actions_per_step=10,
                use_thinking=False,
            )
            
            result = await agent.run()
            
            if self._check_success(result):
                return {
                    "success": True,
                    "message": "Application submitted successfully via Lever",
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
        user_profile: dict,
        resume_path: str
    ) -> str:
        """Build the task prompt for Lever applications."""
        
        return f"""
        Apply to this job on Lever ATS:
        
        **Job URL:** {job_url}
        
        **Step 1: Navigate to the job posting**
        - Go to {job_url}
        - Wait for the page to load
        - Look for "Apply" or "Apply for this job" button
        - Click it to open the application form
        
        **Step 2: Fill the application form**
        Use this information:
        
        - Full Name: {user_profile.get('name', 'Not provided')}
        - Email: {user_profile.get('email', 'Not provided')}
        - Phone: {user_profile.get('phone', 'Not provided')}
        - Current Company: {user_profile.get('current_company', 'Not provided')}
        - Current Title: {user_profile.get('current_title', 'Not provided')}
        - LinkedIn URL: {user_profile.get('linkedin_url', 'Not provided')}
        - Portfolio/Website: {user_profile.get('website', 'Not provided')}
        - Location: {user_profile.get('location', 'Not provided')}
        
        **Step 3: Upload Resume**
        - Find the resume upload field
        - Upload the file from: {resume_path}
        
        **Step 4: Handle additional questions**
        Common questions and how to answer:
        - "How did you hear about us?" → "Job Board" or "LinkedIn"
        - "Are you authorized to work?" → "Yes" (if applicable)
        - "Do you require sponsorship?" → Based on profile or "No"
        - "Years of experience?" → {user_profile.get('experience_years', '2')}
        - "Expected salary?" → {user_profile.get('expected_salary', 'Negotiable')}
        - "Earliest start date?" → "2 weeks" or "Immediately"
        
        For skills-related questions, reference these skills:
        {', '.join(user_profile.get('skills', []))}
        
        **Step 5: Submit**
        - Review all filled fields
        - Click "Submit Application" or "Apply"
        - Wait for confirmation page/message
        
        **Important:**
        - Fill all required fields (usually marked with *)
        - If a field is optional and you don't have the info, leave it blank
        - Report any errors or issues encountered
        """
    
    def _check_success(self, result) -> bool:
        """Check if the Lever application was successful."""
        if result is None:
            return False
        
        result_str = str(result).lower()
        success_indicators = [
            "application submitted",
            "thank you for applying",
            "application received",
            "successfully submitted",
            "we have received your application"
        ]
        
        for indicator in success_indicators:
            if indicator in result_str:
                return True
        
        return False
