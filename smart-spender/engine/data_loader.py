"""
Loads all CSV data into memory as dictionaries for fast lookup.
"""

import csv
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")


def _load_csv(filename: str) -> list[dict]:
    filepath = os.path.join(DATA_DIR, filename)
    with open(filepath, "r") as f:
        reader = csv.DictReader(f)
        return list(reader)


def load_cards() -> dict[int, dict]:
    """Returns {card_id: card_row}"""
    rows = _load_csv("cards.csv")
    return {int(r["id"]): r for r in rows}


def load_card_rewards() -> list[dict]:
    """Returns list of reward rules with typed fields."""
    rows = _load_csv("card_rewards.csv")
    typed = []
    for r in rows:
        typed.append({
            "id": int(r["id"]),
            "card_id": int(r["card_id"]),
            "category": r["category"].strip(),
            "merchant": r["merchant"].strip() if r["merchant"] else "",
            "reward_type": r["reward_type"].strip(),
            "reward_rate": float(r["reward_rate"]),
            "is_excluded": r["is_excluded"].strip().lower() == "true",
            "cap_amount": float(r["cap_amount"]) if r["cap_amount"].strip() else None,
            "cap_period": r["cap_period"].strip() if r["cap_period"] else None,
            "combined_cap_group": r["combined_cap_group"].strip() if r["combined_cap_group"] else None,
            "condition": r["condition"].strip() if r["condition"] else None,
            "display_note": r["display_note"].strip() if r["display_note"] else "",
        })
    return typed


def load_users() -> dict[int, dict]:
    """Returns {user_id: user_row}"""
    rows = _load_csv("users.csv")
    return {int(r["id"]): r for r in rows}


def load_user_cards() -> dict[int, list[int]]:
    """Returns {user_id: [card_id, ...]}"""
    rows = _load_csv("user_cards.csv")
    mapping: dict[int, list[int]] = {}
    for r in rows:
        uid = int(r["user_id"])
        cid = int(r["card_id"])
        mapping.setdefault(uid, []).append(cid)
    return mapping
