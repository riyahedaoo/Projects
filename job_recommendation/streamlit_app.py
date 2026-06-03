import streamlit as st
import tempfile
import os
from user_profile.resume_parser import extract_resume_text

st.set_page_config(page_title="Job Recommender", layout="wide")

# ------------------ Sidebar Navigation ------------------
page = st.sidebar.radio(
    "Navigation",
    ["🎯 Find Jobs", "📊 Dashboard", "⚙️ Settings"],
    index=0
)

if page == "📊 Dashboard":
    from dashboard.pages.applications import render_dashboard
    render_dashboard()
    st.stop()

if page == "⚙️ Settings":
    from dashboard.pages.applications import render_settings
    render_settings()
    st.stop()

st.title("🎯 Job Recommendation System")
st.subheader("Step 1: Build Your Profile")

# ------------------ Resume Upload ------------------
st.markdown("### 📄 Upload Resume")
resume_file = st.file_uploader(
    "Upload your resume (PDF)",
    type=["pdf"]
)

@st.cache_data
def process_resume(file_bytes):
    """Cache resume processing to avoid repeated API calls"""
    from io import BytesIO
    from llm.skill_extraction import extract_skills, extract_profile_info
    pdf_file = BytesIO(file_bytes)
    text = extract_resume_text(pdf_file)
    skills = extract_skills(text)
    profile_info = extract_profile_info(text)
    return text, skills, profile_info

resume_text = ""
skills = None
profile_info = {}
if resume_file:
    with st.spinner("Extracting resume text..."):
        resume_text, skills, profile_info = process_resume(resume_file.getvalue())
    st.success("Resume uploaded successfully")
    # Store profile info in session state for auto-fill
    if "extracted_profile" not in st.session_state:
        st.session_state["extracted_profile"] = profile_info

# ------------------ Preferences ------------------
st.markdown("### ⚙️ Preferences")

preference_description = st.text_area(
    "Tell us about your work preferences (company type, work pace, risk tolerance, etc.)",
    height=100,
    placeholder="e.g., I prefer working in a fast-paced startup environment with high ownership and growth opportunities..."
)

@st.cache_data
def get_preferences(text):
    from llm.preference_parser import parse_preferences
    return parse_preferences(text)

preference_data = {}
if preference_description:
    preference_data = get_preferences(preference_description)

roles = st.multiselect(
    "Preferred Role(s)",
    ["Software Engineer", "Data Scientist", "ML Engineer", "Backend Engineer"]
)

locations = st.multiselect(
    "Preferred Locations",
    ["Bangalore", "Pune", "Hyderabad", "Remote"]
)

seniority = st.multiselect(
    "Seniority Level",
    ["junior", "mid", "senior", "manager"],
    default=[skills['seniority']] if skills and skills.get('seniority') else []
)

experience = st.slider(
    "Years of Experience",
    min_value=0,
    max_value=15,
    value=skills['years_experience'] if skills and 'years_experience' in skills else 2
)

ctc_range = st.slider(
    "Expected CTC (LPA)",
    min_value=3,
    max_value=100,
    value=(10, 25)
)

# Pre-populate with extracted skills, user can edit/add more
default_skills = ", ".join(skills.get('core_skills', []) + skills.get('frameworks', []) + skills.get('tools', [])) if skills else ""
skills_input = st.text_input(
    "Key Skills (comma-separated)",
    value=default_skills
)

# ------------------ Build Profile ------------------
if st.button("✅ Build Profile"):
    if not resume_text:
        st.error("Please upload your resume")
    else:
        user_profile = {
            "resume_text": resume_text,
            "roles": [r.lower() for r in roles],
            "locations": locations,
            "experience_years": experience,
            "ctc_min": ctc_range[0],
            "ctc_max": ctc_range[1],
            "skills": [s.strip().lower() for s in skills_input.split(",") if s],
            "company_type" : preference_data.get("company_type", "any"),
            "work_pace" : preference_data.get("work_pace", "moderate"),
            "risk_tolerance" : preference_data.get("risk_tolerance", "medium"),
            "ownership" : preference_data.get("ownership", "medium"),
            "stability" : preference_data.get("stability", "medium")
        }

        st.session_state["user_profile"] = user_profile
        st.success("User profile created")

# ------------------ Profile Preview ------------------
if "user_profile" in st.session_state:
    st.markdown("### 👤 Profile Summary")
    profile_display = {k: v for k, v in st.session_state["user_profile"].items() if k != "resume_text" and k != "skills"}
    st.json(profile_display)

if "user_profile" in st.session_state:
    if st.button("🚀 Find Matching Jobs"):
        with st.spinner("Finding best jobs for you..."):
            from workflow.job_graph import job_graph
            state = job_graph.invoke({
                "resume_text": resume_text,
                "preference_text": str(st.session_state["user_profile"])
            })
            # Store results in session state so they persist across reruns
            st.session_state["job_results"] = state.get("final_results", [])[:10]

# Display job results if they exist in session state
if "job_results" in st.session_state and st.session_state["job_results"]:
    st.subheader("🔎 Recommended Jobs")
    
    # Initialize selected_jobs if not exists
    if "selected_jobs" not in st.session_state:
        st.session_state["selected_jobs"] = []

    for idx, job in enumerate(st.session_state["job_results"]):
        gap = job.get("gap_analysis", {})
        
        # Calculate match score out of 10 with weighted components
        skill_score = gap.get("skill_match_score", 0)  # 0-1
        
        # Seniority match bonus (0 or 1)
        seniority_match = 1 if job.get("seniority") else 0.5  # Give partial credit if no seniority specified
        
        # Experience match bonus (0 or 1)  
        exp_match = 1 if job.get("experience_level") else 0.5  # Give partial credit if no exp specified
        
        # Weighted score: skills 30%, seniority 35%, experience 35%
        weighted_score = (skill_score * 0.3) + (seniority_match * 0.35) + (exp_match * 0.35)
        match_score = round(weighted_score * 10, 1)
        
        # Display job card
        st.markdown(f"### {job.get('title', 'N/A')}")
        st.markdown(f"**🏢 Company:** {job.get('company', 'N/A')}")
        st.markdown(f"**📍 Location:** {job.get('location', 'N/A')}")
        st.markdown(f"**⭐ Match Score:** {match_score}/10")
        
        # Show seniority and experience if available
        if job.get("seniority"):
            st.markdown(f"**📊 Seniority:** {job.get('seniority')}")
        if job.get("experience_level"):
            st.markdown(f"**🕐 Experience:** {job.get('experience_level')}")
        
        # Show matched skills
        matched = gap.get("matched_skills", [])
        if matched:
            st.markdown(f"**✅ Your Matching Skills:** {', '.join(matched)}")
        
        # Show missing skills
        missing = gap.get("missing_skills", [])
        if missing:
            st.markdown(f"**❌ Skills to Learn:** {', '.join(missing[:5])}")
        
        # Job link
        job_url = job.get("url", "")
        if job_url:
            st.markdown(f"[🔗 View Job Posting]({job_url})")
        
        # Build job data for selection
        job_data = {
            "title": job.get("title", ""),
            "company": job.get("company", ""),
            "url": job_url,
            "location": job.get("location", "")
        }
        
        # Check if this job is already selected
        is_selected = job_data in st.session_state["selected_jobs"]
        
        # Add checkbox for selection (use idx for unique key)
        job_key = f"select_{idx}_{job.get('title', '')}_{job.get('company', '')}"
        if st.checkbox("Select for Auto-Apply", key=job_key, value=is_selected):
            if job_data not in st.session_state["selected_jobs"]:
                st.session_state["selected_jobs"].append(job_data)
        else:
            # Remove if unchecked
            if job_data in st.session_state["selected_jobs"]:
                st.session_state["selected_jobs"].remove(job_data)
        
        st.markdown("---")

# ------------------ Auto-Apply Section ------------------
if "selected_jobs" in st.session_state and st.session_state["selected_jobs"]:
    st.markdown("---")
    st.subheader("🤖 Auto-Apply to Selected Jobs")
    
    st.markdown(f"**{len(st.session_state['selected_jobs'])} jobs selected**")
    
    # Show selected jobs
    with st.expander("View Selected Jobs"):
        for job in st.session_state["selected_jobs"]:
            st.markdown(f"- {job['title']} at {job['company']}")
    
    # Additional profile info needed for applications - auto-filled from resume
    st.markdown("### Additional Info for Applications")
    st.caption("ℹ️ Fields are auto-filled from your resume. Please verify and edit if needed.")
    
    # Get extracted profile from session state
    extracted = st.session_state.get("extracted_profile", {})
    
    col1, col2 = st.columns(2)
    with col1:
        full_name = st.text_input("Full Name", value=extracted.get("name") or "", key="apply_name")
        email = st.text_input("Email", value=extracted.get("email") or "", key="apply_email")
        phone = st.text_input("Phone", value=extracted.get("phone") or "", key="apply_phone")
    with col2:
        current_company = st.text_input("Current Company", value=extracted.get("current_company") or "", key="apply_company")
        current_title = st.text_input("Current Title", value=extracted.get("current_title") or "", key="apply_title")
        linkedin_url = st.text_input("LinkedIn URL", value=extracted.get("linkedin_url") or "", key="apply_linkedin")
    
    # Start auto-apply
    if st.button("🚀 Start Auto-Apply", type="primary"):
        if not full_name or not email:
            st.error("Please fill in at least your name and email")
        elif not resume_file:
            st.error("Please upload your resume first")
        else:
            # Save resume to temp file
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                tmp.write(resume_file.getvalue())
                resume_path = tmp.name
            
            # Build complete user profile for applications
            apply_profile = {
                "name": full_name,
                "email": email,
                "phone": phone,
                "current_company": current_company,
                "current_title": current_title,
                "linkedin_url": linkedin_url,
                "experience_years": st.session_state.get("user_profile", {}).get("experience_years", 2),
                "skills": st.session_state.get("user_profile", {}).get("skills", []),
                "location": ", ".join(st.session_state.get("user_profile", {}).get("locations", []))
            }
            
            st.info("Starting auto-apply process... This may take a few minutes.")
            
            from browser_automation.agent import JobApplicationAgent
            from tracking.models import ApplicationStatus
            
            agent = JobApplicationAgent()
            
            progress_bar = st.progress(0)
            status_text = st.empty()
            results_container = st.container()
            
            import asyncio
            
            async def run_applications():
                results = []
                total = len(st.session_state["selected_jobs"])
                
                for i, job in enumerate(st.session_state["selected_jobs"]):
                    status_text.markdown(f"**Applying to:** {job['title']} at {job['company']}...")
                    
                    result = await agent.apply_to_job(job, apply_profile, resume_path)
                    results.append(result)
                    
                    progress_bar.progress((i + 1) / total)
                    
                    with results_container:
                        if result["success"]:
                            st.success(f"✅ {job['title']} at {job['company']}: Applied!")
                        else:
                            st.error(f"❌ {job['title']} at {job['company']}: {result.get('error', 'Failed')}")
                    
                    # Small delay between applications
                    if i < total - 1:
                        await asyncio.sleep(5)
                
                return results
            
            # Run the async function
            results = asyncio.run(run_applications())
            
            # Clean up temp file
            os.unlink(resume_path)
            
            # Summary
            successful = sum(1 for r in results if r["success"])
            st.markdown("---")
            st.markdown(f"### ✅ Application Summary")
            st.markdown(f"**{successful}/{len(results)}** applications submitted successfully")
            st.markdown("View detailed status in the **📊 Dashboard**")
            
            # Clear selected jobs
            st.session_state["selected_jobs"] = []
