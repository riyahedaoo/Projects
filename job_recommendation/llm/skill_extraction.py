import os
from openai import OpenAI
import json

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


SKILL_PROMPT = """
Extract skills from the following text.

Return STRICT JSON in this format:
{{
  "core_skills": [],
  "frameworks": [],
  "tools": [],
  "domains": [],
  "years_experience": null,
  "seniority": "junior|mid|senior"
}}

Text:
{text}
"""

PROFILE_PROMPT = """
Extract personal and professional details from the following resume text.

Return STRICT JSON in this format:
{{
  "name": null,
  "email": null,
  "phone": null,
  "linkedin_url": null,
  "current_company": null,
  "current_title": null,
  "location": null
}}

Only extract information that is clearly present in the text. Use null for missing fields.

Resume:
{text}
"""

def extract_skills(text: str) -> dict:
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a resume and job skill extraction engine."},
            {"role": "user", "content": SKILL_PROMPT.format(text=text)}
        ],
        temperature=0,
        response_format={"type": "json_object"}
    )
    content = response.choices[0].message.content
    return json.loads(content)


def extract_profile_info(text: str) -> dict:
    """Extract personal and professional details from resume text."""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a resume parser that extracts contact and professional information."},
            {"role": "user", "content": PROFILE_PROMPT.format(text=text)}
        ],
        temperature=0,
        response_format={"type": "json_object"}
    )
    content = response.choices[0].message.content
    return json.loads(content)
