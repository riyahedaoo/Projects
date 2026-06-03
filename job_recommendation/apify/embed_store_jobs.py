from sentence_transformers import SentenceTransformer
import faiss
import pickle
import json
import numpy as np

model = SentenceTransformer("all-MiniLM-L6-v2")

def embed_jobs(jobs):
    texts = [
        f"{job['title']} at {job['company']}. {job['description']}"
        for job in jobs
    ]
    embeddings = model.encode(
        texts,
        show_progress_bar=True,
        normalize_embeddings=True
    )
    return embeddings

def save_faiss(embeddings, jobs, prefix="linkedin_jobs"):
    dim = embeddings.shape[1]

    index = faiss.IndexFlatIP(dim)
    index.add(np.array(embeddings))

    faiss.write_index(index, f"{prefix}.faiss")

    with open(f"{prefix}_metadata.pkl", "wb") as f:
        pickle.dump(jobs, f)

    print(f"✅ Saved {len(jobs)} jobs to FAISS")


path="apify/linkedin_clean_jobs.json"
with open(path, "r") as f:
    jobs=json.load(f)
    
embeddings = embed_jobs(jobs)
save_faiss(embeddings, jobs)