import os
from openai import OpenAI
import json

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


SKILL_PROMPT = """
Extract skills, experience_level and seniority from each job description below. Return one object per job in the same order.

Return JSON in this exact format:
{{
  "results": [
    {{"skills": ["Python", "SQL"], "experience_level": "3+ years", "seniority": "mid"}},
    {{"skills": ["Java"], "experience_level": null, "seniority": "senior"}}
  ]
}}

Job Descriptions:
{text}
"""

def extract_info(text: str) -> dict:
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a job skill extraction engine. Given multiple job descriptions, extract skills and return structured data. Focus on technical skills, tools, frameworks, and experience levels. Return only valid JSON."},
            {"role": "user", "content": SKILL_PROMPT.format(text=text)}
        ],
        temperature=0,
        response_format={"type": "json_object"}
    )
    content = response.choices[0].message.content
    return json.loads(content)

path="apify/linkedin_clean_jobs.json"
with open(path, "r") as f:
    jobs=json.load(f)

for i in range(0, len(jobs), 10):
    batch = jobs[i:i+10]
    # Format descriptions with index for clarity
    text = "\n\n".join(f"[Job {idx+1}]\n{job.get('description', '')}" for idx, job in enumerate(batch))
    result = extract_info(text)
    extracted = result.get("results", [])
    for job, info in zip(batch, extracted):
        job["skills"] = info.get("skills", [])
        job["seniority"] = info.get("seniority")
        job["experience_level"] = info.get("experience_level")
    print(f"Processed jobs {i+1} to {i+len(batch)}")

# Save updated jobs back to file
with open(path, "w") as f:
    json.dump(jobs, f, indent=2)