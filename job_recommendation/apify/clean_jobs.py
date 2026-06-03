import json

def normalize_linkedin_job(job):
    return {
        "job_id": job.get("jobUrl") or job.get("url"),
        "title": job.get("title", "").strip(),
        "company": job.get("companyName", "").strip(),
        "location": job.get("location", "").strip(),
        "description": job.get("description", "").strip(),
        "source": "linkedin",
        "url": job.get("jobUrl") or job.get("url")
    }

def dedupe_jobs():
    path="apify/linkedin_raw_jobs.json"
    with open(path, "r") as f:
        raw_jobs=json.load(f)
    seen = set()
    clean_jobs = []

    for job in raw_jobs:
        job_id = job.get("jobUrl") or job.get("url")
        if not job_id:
            continue

        if job_id not in seen:
            seen.add(job_id)
            clean_jobs.append(normalize_linkedin_job(job))

    return clean_jobs

clean_jobs = dedupe_jobs()
with open("apify/linkedin_clean_jobs.json", "w") as f:
    json.dump(clean_jobs, f, indent=2)