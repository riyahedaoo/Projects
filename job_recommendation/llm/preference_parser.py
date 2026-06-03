import os
from openai import OpenAI
import json

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

PREFERENCE_PROMPT = """
User job preference description:
"{text}"

Convert this into structured job preferences.

Return STRICT JSON:
{{
  "company_type": "startup|enterprise|government|any",
  "work_pace": "fast|moderate|slow",
  "risk_tolerance": "high|medium|low",
  "ownership": "high|medium|low",
  "stability": "high|medium|low"
}}
"""

def parse_preferences(text: str) -> dict:
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You interpret vague job preferences."},
            {"role": "user", "content": PREFERENCE_PROMPT.format(text=text)}
        ],
        temperature=0,
        response_format={"type": "json_object"}
    )

    return json.loads(response.choices[0].message.content)
