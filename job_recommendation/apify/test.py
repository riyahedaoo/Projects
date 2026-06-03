import faiss, pickle, numpy as np
from sentence_transformers import SentenceTransformer

index = faiss.read_index("linkedin_jobs.faiss")
jobs = pickle.load(open("linkedin_jobs_metadata.pkl", "rb"))

model = SentenceTransformer("all-MiniLM-L6-v2")

query = "data scientist python machine learning"
q_emb = model.encode([query], normalize_embeddings=True)

D, I = index.search(np.array(q_emb), 5)

for idx in I[0]:
    job = jobs[idx]
    print(f"{job['title']} | {job['company']} | {job['location']}")
