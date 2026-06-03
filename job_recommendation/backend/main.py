from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from user_profile.resume_parser import extract_resume_text
from llm.skill_extraction import extract_skills
from llm.preference_parser import parse_preferences
from workflow.job_graph import job_graph

app = FastAPI(title="Job Recommendation API")

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class UserProfile(BaseModel):
    resume_text: str
    roles: List[str] = []
    locations: List[str] = []
    seniority: List[str] = []
    experience_years: int = 0
    skills: List[str] = []
    preference_description: str = ""


class JobResult(BaseModel):
    title: str
    company: str
    location: str
    url: str
    seniority: Optional[str]
    experience_level: Optional[str]
    skills: List[str]
    matched_skills: List[str]
    missing_skills: List[str]
    match_score: float


@app.post("/api/parse-resume")
async def parse_resume(file: UploadFile = File(...)):
    """Parse uploaded resume and extract skills"""
    from io import BytesIO
    
    contents = await file.read()
    pdf_file = BytesIO(contents)
    
    resume_text = extract_resume_text(pdf_file)
    skills = extract_skills(resume_text)
    
    return {
        "resume_text": resume_text,
        "skills": skills
    }


@app.post("/api/parse-preferences")
async def parse_prefs(description: str = Form(...)):
    """Parse preference description"""
    preferences = parse_preferences(description)
    return preferences


@app.post("/api/find-jobs")
async def find_jobs(profile: UserProfile):
    """Find matching jobs based on user profile"""
    
    # Run the job graph
    state = job_graph.invoke({
        "resume_text": profile.resume_text,
        "preference_text": profile.preference_description or str(profile.dict())
    })
    
    results = []
    for job in state.get("final_results", [])[:10]:
        gap = job.get("gap_analysis", {})
        
        # Calculate match score
        skill_score = gap.get("skill_match_score", 0)
        seniority_match = 1 if job.get("seniority") else 0.5
        exp_match = 1 if job.get("experience_level") else 0.5
        weighted_score = (skill_score * 0.3) + (seniority_match * 0.35) + (exp_match * 0.35)
        match_score = round(weighted_score * 10, 1)
        
        results.append(JobResult(
            title=job.get("title", "N/A"),
            company=job.get("company", "N/A"),
            location=job.get("location", "N/A"),
            url=job.get("url", ""),
            seniority=job.get("seniority"),
            experience_level=job.get("experience_level"),
            skills=job.get("skills", []),
            matched_skills=gap.get("matched_skills", []),
            missing_skills=gap.get("missing_skills", [])[:5],
            match_score=match_score
        ))
    
    return {"jobs": results}


@app.get("/api/health")
async def health():
    return {"status": "ok"}


# ============== ADDITIONAL TOOL ENDPOINTS ==============

class SkillGapRequest(BaseModel):
    user_skills: List[str]
    job_skills: List[str]


class SearchBySkillRequest(BaseModel):
    skills: List[str]
    top_k: int = 10


@app.post("/api/extract-skills")
async def extract_skills_endpoint(text: str = Form(...)):
    """Extract skills from any text (resume or job description)"""
    skills = extract_skills(text)
    return {"skills": skills}


@app.post("/api/analyze-skill-gap")
async def analyze_skill_gap(request: SkillGapRequest):
    """Analyze skill gap between user skills and job requirements"""
    user_set = set(s.lower() for s in request.user_skills)
    job_set = set(s.lower() for s in request.job_skills)
    
    matched = list(user_set & job_set)
    missing = list(job_set - user_set)
    extra = list(user_set - job_set)
    
    match_score = len(matched) / len(job_set) if job_set else 0
    
    return {
        "matched_skills": matched,
        "missing_skills": missing,
        "extra_skills": extra,
        "match_score": round(match_score, 2),
        "match_percentage": f"{round(match_score * 100)}%"
    }


@app.post("/api/search-by-skill")
async def search_by_skill(request: SearchBySkillRequest):
    """Search jobs by specific skills"""
    from job_search.job_retriever import retrieve_jobs
    
    query = " ".join(request.skills)
    jobs = retrieve_jobs(query, top_k=request.top_k, user_skills=request.skills)
    
    results = []
    for job in jobs:
        user_set = set(s.lower() for s in request.skills)
        job_skills = job.get("skills", [])
        job_set = set(s.lower() for s in job_skills)
        matched = list(user_set & job_set)
        
        results.append({
            "title": job.get("title", "N/A"),
            "company": job.get("company", "N/A"),
            "location": job.get("location", "N/A"),
            "url": job.get("url", ""),
            "skills": job_skills,
            "matched_skills": matched,
            "match_count": len(matched)
        })
    
    return {"jobs": results}


@app.get("/api/jobs/all")
async def get_all_jobs():
    """Get all jobs in the database"""
    import pickle
    
    metadata_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "job_metadata.pkl")
    
    if os.path.exists(metadata_path):
        with open(metadata_path, "rb") as f:
            metadata = pickle.load(f)
        return {"jobs": metadata, "count": len(metadata)}
    
    return {"jobs": [], "count": 0}


@app.get("/api/jobs/stats")
async def get_job_stats():
    """Get job statistics"""
    import pickle
    from collections import Counter
    
    metadata_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "job_metadata.pkl")
    
    if not os.path.exists(metadata_path):
        return {"error": "No job data found"}
    
    with open(metadata_path, "rb") as f:
        metadata = pickle.load(f)
    
    all_skills = []
    for job in metadata:
        all_skills.extend(job.get("skills", []))
    
    stats = {
        "total_jobs": len(metadata),
        "by_seniority": dict(Counter(job.get("seniority", "Unknown") for job in metadata)),
        "by_location": dict(Counter(job.get("location", "Unknown") for job in metadata)),
        "top_skills": dict(Counter(s.lower() for s in all_skills).most_common(20))
    }
    
    return stats


@app.get("/api/jobs/search")
async def search_jobs(q: str, limit: int = 10):
    """Search jobs by title or company"""
    import pickle
    
    metadata_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "job_metadata.pkl")
    
    if not os.path.exists(metadata_path):
        return {"jobs": []}
    
    with open(metadata_path, "rb") as f:
        metadata = pickle.load(f)
    
    q_lower = q.lower()
    results = [
        job for job in metadata
        if q_lower in job.get("title", "").lower() or q_lower in job.get("company", "").lower()
    ][:limit]
    
    return {"jobs": results, "count": len(results)}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
