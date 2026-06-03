import faiss
import pickle
import numpy as np
import os

# Get the directory where this file is located
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Lazy loading to avoid blocking imports
_model = None
_index = None
_metadata = None

def _get_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model

def _get_index():
    global _index
    if _index is None:
        index_path = os.path.join(_BASE_DIR, "linkedin_jobs.faiss")
        _index = faiss.read_index(index_path)
    return _index

def _get_metadata():
    global _metadata
    if _metadata is None:
        metadata_path = os.path.join(_BASE_DIR, "linkedin_jobs_metadata.pkl")
        with open(metadata_path, "rb") as f:
            _metadata = pickle.load(f)
    return _metadata

def _parse_experience(exp_str):
    """Extract numeric experience from strings like '5 years', '4-8 years', '5+'"""
    if not exp_str:
        return None
    import re
    numbers = re.findall(r'\d+', str(exp_str))
    if numbers:
        return int(numbers[0])  # Return first/minimum number
    return None


def retrieve_jobs(
    user_profile_text: str, 
    top_k: int = 50,
    user_experience: int = None,
    user_seniority: list = None,
    user_skills: list = None
):
    """
    Retrieve jobs with optional filtering by experience, seniority, and skills.
    
    Args:
        user_profile_text: Resume/profile text for semantic search
        top_k: Number of candidates to retrieve from FAISS
        user_experience: User's years of experience (filters jobs requiring <= this)
        user_seniority: List of acceptable seniority levels e.g. ['junior', 'mid', 'senior']
        user_skills: List of user skills for skill match scoring
    """
    model = _get_model()
    index = _get_index()
    metadata = _get_metadata()
    
    # Get more candidates for filtering
    emb = model.encode([user_profile_text])
    scores, indices = index.search(np.array(emb).astype("float32"), min(top_k * 2, len(metadata)))

    results = []
    for score, idx in zip(scores[0], indices[0]):
        job = metadata[idx].copy()
        job["similarity_score"] = float(score)
        
        # Filter by seniority if specified
        if user_seniority:
            job_seniority = job.get("seniority")
            if job_seniority and job_seniority.lower() not in [s.lower() for s in user_seniority]:
                continue
        
        # Filter by experience if specified
        if user_experience is not None:
            job_exp = _parse_experience(job.get("experience_level"))
            if job_exp and job_exp > user_experience + 2:  # Allow 2 years flexibility
                continue
        
        # Calculate skill match score if user skills provided
        if user_skills:
            job_skills = job.get("skills", [])
            job_skills_lower = [s.lower() for s in job_skills]
            user_skills_lower = [s.lower() for s in user_skills]
            matched = len(set(user_skills_lower) & set(job_skills_lower))
            job["skill_match_count"] = matched
            job["skill_match_ratio"] = matched / max(len(job_skills), 1)
        
        results.append(job)
        
        if len(results) >= top_k:
            break

    # Sort by skill match if available, else by similarity
    if user_skills:
        results.sort(key=lambda x: (x.get("skill_match_count", 0), x.get("similarity_score", 0)), reverse=True)
    
    return results

