"""
Input parser: extracts merchant, category, and amount from user queries.
Uses merchant_map first (free, instant). Falls back to OpenAI only when needed.
"""

import json
import re
from openai import OpenAI

from merchant_map import lookup_merchant, MERCHANT_CATEGORY_MAP

VALID_CATEGORIES = [
    "food_dining", "shopping_online", "shopping_offline",
    "travel", "travel_flights", "travel_hotels",
    "fuel", "utilities", "entertainment", "general",
]

SYSTEM_PROMPT = """You are a payment transaction parser for Indian credit card users.
Given a user query about a spending transaction, extract:
1. merchant - the merchant/brand name (e.g., "Zomato", "Amazon", "Shell")
2. category - one of: food_dining, shopping_online, shopping_offline, travel, travel_flights, travel_hotels, fuel, utilities, entertainment, general
3. amount - the transaction amount in INR (numeric only)

Rules:
- If user mentions a merchant, extract it exactly.
- If user describes a category without a merchant (e.g., "dinner 2000"), set merchant to "" and pick the best category.
- If amount is missing, set it to 0.
- Always respond with valid JSON only, no explanation.

Example inputs and outputs:
"zomato 800" → {"merchant": "Zomato", "category": "food_dining", "amount": 800}
"amazon 5000" → {"merchant": "Amazon", "category": "shopping_online", "amount": 5000}
"grocery 1500" → {"merchant": "", "category": "shopping_offline", "amount": 1500}
"flight booking 15000" → {"merchant": "", "category": "travel_flights", "amount": 15000}
"uber 350" → {"merchant": "Uber", "category": "travel", "amount": 350}
"dinner 2000" → {"merchant": "", "category": "food_dining", "amount": 2000}
"""


def _extract_amount(text: str) -> float | None:
    """Try to extract a numeric amount from the text."""
    numbers = re.findall(r"[\d,]+\.?\d*", text.replace(",", ""))
    if numbers:
        try:
            return float(numbers[-1])
        except ValueError:
            return None
    return None


def parse_with_local(query: str) -> dict | None:
    """
    Try to parse entirely locally using merchant_map.
    Returns {"merchant", "category", "amount"} or None if uncertain.
    """
    text = query.strip().lower()
    amount = _extract_amount(text)

    # Try to match a known merchant from the query
    # Sort by length descending so "air india" matches before "air"
    for merchant_key in sorted(MERCHANT_CATEGORY_MAP.keys(), key=len, reverse=True):
        if merchant_key in text:
            result = lookup_merchant(merchant_key)
            if result and amount is not None:
                return {
                    "merchant": result["merchant"],
                    "category": result["category"],
                    "amount": amount,
                }
    return None


def parse_with_openai(query: str, client: OpenAI) -> dict:
    """
    Fall back to OpenAI for parsing ambiguous queries.
    """
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": query},
        ],
        temperature=0,
        max_tokens=150,
    )
    content = response.choices[0].message.content.strip()
    # Strip markdown code fences if present
    if content.startswith("```"):
        content = re.sub(r"^```(?:json)?\s*", "", content)
        content = re.sub(r"\s*```$", "", content)
    parsed = json.loads(content)

    # Validate category
    if parsed.get("category") not in VALID_CATEGORIES:
        parsed["category"] = "general"
    parsed["amount"] = float(parsed.get("amount", 0))
    parsed["merchant"] = parsed.get("merchant", "").strip()
    return parsed


def parse_query(query: str, client: OpenAI | None = None) -> dict:
    """
    Main entry point. Tries local parse first, then OpenAI.
    Returns {"merchant": str, "category": str, "amount": float}
    """
    local = parse_with_local(query)
    if local:
        return local

    if client is None:
        # No OpenAI client, do best-effort local
        amount = _extract_amount(query) or 0.0
        return {"merchant": "", "category": "general", "amount": amount}

    return parse_with_openai(query, client)
