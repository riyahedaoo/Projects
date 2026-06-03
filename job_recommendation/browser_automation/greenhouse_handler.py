import asyncio
from typing import Optional
from browser_use import Agent, Browser
from browser_use.llm.openai.chat import ChatOpenAI


class GreenhouseHandler:
    """Handler for Greenhouse ATS job applications."""
    
    def __init__(self, llm: ChatOpenAI = None):
        self.llm = llm or ChatOpenAI(model="gpt-4o-mini")
    
    async def apply(
        self,
        job_url: str,
        user_profile: dict,
        resume_path: str
    ) -> dict:
        """
        Apply to a job on Greenhouse ATS.
        
        Greenhouse typically has:
        - Personal info section
        - Resume/Cover letter upload
        - Custom application questions
        - EEOC/Demographic questions (optional)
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
                    "message": "Application submitted successfully via Greenhouse",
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
        """Build the task prompt for Greenhouse applications."""
        
        return f"""
        Apply to this job on Greenhouse ATS:
        
        **Job URL:** {job_url}
        
        **Step 1: Navigate to the application**
        - Go to {job_url}
        - Wait for the page to load completely
        - Look for "Apply Now", "Apply for this job", or "Apply" button
        - Click it to start the application
        
        **Step 2: Fill Personal Information**
        - First Name: {user_profile.get('first_name', user_profile.get('name', '').split()[0] if user_profile.get('name') else 'Not provided')}
        - Last Name: {user_profile.get('last_name', user_profile.get('name', '').split()[-1] if user_profile.get('name') else 'Not provided')}
        - Email: {user_profile.get('email', 'Not provided')}
        - Phone: {user_profile.get('phone', 'Not provided')}
        - Location/Address: {user_profile.get('location', 'Not provided')}
        
        **Step 3: Upload Resume**
        - Find the resume upload section
        - Upload file from: {resume_path}
        - If there's a "Parse Resume" option, use it
        
        **Step 4: Fill Professional Information**
        - Current Company: {user_profile.get('current_company', 'Not provided')}
        - Current Title: {user_profile.get('current_title', 'Not provided')}
        - LinkedIn Profile: {user_profile.get('linkedin_url', 'Not provided')}
        - Portfolio/GitHub: {user_profile.get('website', 'Not provided')}
        
        **Step 5: Answer Application Questions**
        Common questions and suggested answers:
        
        - "Why do you want to work here?" → 
          "I'm excited about the opportunity to contribute my skills in {', '.join(user_profile.get('skills', ['software development'])[:3])} 
          to help the team achieve its goals. The role aligns well with my experience and career aspirations."
        
        - "Years of experience?" → {user_profile.get('experience_years', '2')}
        
        - "Are you legally authorized to work?" → "Yes"
        
        - "Will you require sponsorship?" → {user_profile.get('requires_sponsorship', 'No')}
        
        - "Expected salary?" → {user_profile.get('expected_salary', 'Open to discussion based on the role')}
        
        - "When can you start?" → {user_profile.get('start_date', 'Within 2-4 weeks')}
        
        - "How did you hear about this role?" → "LinkedIn" or "Job Board"
        
        **Step 6: Handle EEOC/Demographic Questions**
        - These are usually optional
        - You can select "Decline to self-identify" for all demographic questions
        - Or skip if possible
        
        **Step 7: Review and Submit**
        - Scroll through and verify all required fields are filled
        - Click "Submit Application" or "Submit"
        - Wait for the confirmation page
        
        **Important Notes:**
        - Required fields are usually marked with * or highlighted
        - If you encounter any errors, try to fix them
        - Some Greenhouse forms have multiple pages - click "Next" or "Continue"
        - Report the final status (success/failure)
        """
    
    def _check_success(self, result) -> bool:
        """Check if the Greenhouse application was successful."""
        if result is None:
            return False
        
        result_str = str(result).lower()
        success_indicators = [
            "application submitted",
            "thank you for applying",
            "application received",
            "successfully submitted",
            "we have received your application",
            "application complete",
            "thanks for applying"
        ]
        
        for indicator in success_indicators:
            if indicator in result_str:
                return True
        
        return False
