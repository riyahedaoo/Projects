import asyncio
from typing import Optional
from browser_use import Agent, Browser
from browser_use.llm.openai.chat import ChatOpenAI


class GenericHandler:
    """Handler for generic company career pages using LLM-powered form filling."""
    
    def __init__(self, llm: ChatOpenAI = None):
        self.llm = llm or ChatOpenAI(model="gpt-4o-mini")
    
    async def apply(
        self,
        job_url: str,
        user_profile: dict,
        resume_path: str
    ) -> dict:
        """
        Apply to a job on any generic career page.
        
        Uses LLM to intelligently navigate and fill forms.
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
        user_profile: dict,
        resume_path: str
    ) -> str:
        """Build a flexible task prompt for generic career pages."""
        
        skills_str = ', '.join(user_profile.get('skills', []))
        
        return f"""
        Apply to this job posting:
        
        **Job URL:** {job_url}
        
        **Your Task:**
        Navigate to the job posting and complete the application process.
        
        **Applicant Information to Use:**
        - Full Name: {user_profile.get('name', 'Not provided')}
        - First Name: {user_profile.get('first_name', user_profile.get('name', '').split()[0] if user_profile.get('name') else '')}
        - Last Name: {user_profile.get('last_name', user_profile.get('name', '').split()[-1] if user_profile.get('name') else '')}
        - Email: {user_profile.get('email', 'Not provided')}
        - Phone: {user_profile.get('phone', 'Not provided')}
        - Location: {user_profile.get('location', 'Not provided')}
        - Current Company: {user_profile.get('current_company', 'Not provided')}
        - Current Title: {user_profile.get('current_title', 'Not provided')}
        - Years of Experience: {user_profile.get('experience_years', 'Not provided')}
        - LinkedIn: {user_profile.get('linkedin_url', 'Not provided')}
        - Portfolio/Website: {user_profile.get('website', 'Not provided')}
        - Skills: {skills_str}
        - Resume Path: {resume_path}
        
        **General Instructions:**
        
        1. **Navigate to the job page**
           - Go to {job_url}
           - Look for an "Apply", "Apply Now", or similar button
           - Click it to start the application
        
        2. **Handle Login/Account Creation if Required**
           - If the site requires an account, look for "Apply as Guest" option first
           - If no guest option, report that account creation is required
        
        3. **Fill the Application Form**
           - Identify all form fields on the page
           - Match fields to the applicant information above
           - Fill each field appropriately
           - For dropdowns, select the most appropriate option
        
        4. **Upload Resume**
           - Find the resume/CV upload field
           - Upload the file from: {resume_path}
        
        5. **Answer Additional Questions**
           For common questions, use these guidelines:
           - Work authorization: "Yes, I am authorized to work"
           - Sponsorship required: {user_profile.get('requires_sponsorship', 'No')}
           - Salary expectations: {user_profile.get('expected_salary', 'Negotiable based on role')}
           - Start date: {user_profile.get('start_date', 'Within 2-4 weeks')}
           - How did you hear about us: "LinkedIn" or "Job Board"
           - Why this company: "I'm excited about the opportunity to apply my skills and grow with the team"
        
        6. **Handle Multi-Step Forms**
           - If the form has multiple pages, complete each page
           - Click "Next", "Continue", or similar to proceed
           - Don't skip required fields
        
        7. **Submit the Application**
           - Review all entered information
           - Click the final "Submit" button
           - Wait for confirmation
        
        8. **Report the Outcome**
           - If successful, report "Application submitted successfully"
           - If failed, report the specific error or issue
           - If the page requires account creation, report that
        
        **Important:**
        - Be patient with page loads
        - If a CAPTCHA appears, report it
        - If you can't find the apply button, explore the page
        - Some sites redirect to external ATS - follow the redirect
        """
    
    def _check_success(self, result) -> bool:
        """Check if the application was successful."""
        if result is None:
            return False
        
        result_str = str(result).lower()
        success_indicators = [
            "application submitted",
            "thank you for applying",
            "application received",
            "successfully submitted",
            "application complete",
            "we have received",
            "thanks for applying",
            "application sent"
        ]
        
        failure_indicators = [
            "account required",
            "login required",
            "captcha",
            "error",
            "failed",
            "could not"
        ]
        
        for indicator in success_indicators:
            if indicator in result_str:
                return True
        
        return False
