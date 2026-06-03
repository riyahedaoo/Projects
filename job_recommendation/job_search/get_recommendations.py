from user_profile.user_profile_embedding import embed_user_profile
from job_search.job_retriever import load_faiss, retrieve_jobs
from job_search.rank_jobs import rank_jobs

def get_job_recommendations(user_profile, top_k=10):
    user_embedding = embed_user_profile(user_profile)

    index, jobs = load_faiss()

    retrieved = retrieve_jobs(
        user_embedding, index, jobs, top_k=30
    )

    ranked = rank_jobs(retrieved, user_profile)

    return ranked[:top_k]
