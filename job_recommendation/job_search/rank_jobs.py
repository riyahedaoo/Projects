def rank_jobs(jobs, user_profile):
    ranked = []

    for job in jobs:
        score = job["similarity_score"]

        # Location boost
        if any(loc.lower() in job["location"].lower()
               for loc in user_profile["locations"]):
            score += 0.1

        # Role boost
        if any(role in job["title"].lower()
               for role in user_profile["roles"]):
            score += 0.15

        job["final_score"] = round(score, 4)
        ranked.append(job)

    ranked.sort(key=lambda x: x["final_score"], reverse=True)
    return ranked
    