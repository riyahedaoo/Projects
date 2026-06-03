import os
from apify_client import ApifyClient
import time
import json

client = ApifyClient(os.getenv("APIFY_API_TOKEN"))

roles = ["data scientist"]
locations = ["Bangalore", "Pune"]
experience_levels = ["3","4"]

def fetch_linkedin_jobs():
    all_jobs = []

    for role in roles:
        for location in locations:
            for exp_level in experience_levels:
                print(f"🔍 Fetching {role} in {location} with experience level {exp_level}")

                run = client.actor("bebity/linkedin-jobs-scraper").call(
                    run_input={
                            "contractType": "F",
                            "experienceLevel": exp_level,
                            "location": location,
                            "proxy": {
                                "useApifyProxy": True,
                                "apifyProxyGroups": [
                                    "RESIDENTIAL"
                                ]
                            },
                            "publishedAt": "r86400",
                            "rows": 15,
                            "title":role
                            }
                )

                dataset_id = run["defaultDatasetId"]
                jobs = list(client.dataset(dataset_id).iterate_items())

                for job in jobs:
                    all_jobs.append(job)

                # VERY IMPORTANT: cool-down
                time.sleep(15)

    return all_jobs


raw_jobs = fetch_linkedin_jobs()
with open("apify/linkedin_raw_jobs.json", "w") as f:
    json.dump(raw_jobs, f, indent=2)
