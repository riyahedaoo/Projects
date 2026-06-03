"""
Core reward matching engine.
Given a parsed transaction (merchant, category, amount) and a user's cards,
computes the best card to use based on reward rules only.
"""

from data_loader import load_cards, load_card_rewards, load_user_cards

# Threshold: if top two cards are within this % of each other, suggest both
DUAL_SUGGESTION_THRESHOLD = 0.20  # 20%


def _get_user_card_ids(user_id: int, user_cards: dict[int, list[int]]) -> list[int]:
    return user_cards.get(user_id, [])


def _find_best_rule(card_id: int, merchant: str, category: str,
                    rewards: list[dict]) -> dict | None:
    """
    Find the best applicable reward rule for a card given merchant + category.
    Priority: exact merchant match > category match > general fallback.
    Skips excluded rules and conditional rules that need special context.
    """
    card_rules = [r for r in rewards if r["card_id"] == card_id]

    # Skip rules with complex conditions the engine can't evaluate at query time
    SKIP_CONDITIONS = {
        "non_prime", "amazon_pay_partner", "google_pay",
        "monthly_spend_gt_150000", "monthly_spend_gt_20000",
        "monthly_spend_lte_20000", "monthly_spend_lte_150000",
        "travel_edge_portal", "international", "tata_neu_app_neupass",
        "tata_neu", "idfc_travel_shop",
    }

    def _is_eligible(rule: dict) -> bool:
        if rule["is_excluded"]:
            return False
        cond = rule["condition"]
        if cond:
            # If condition contains pipe-separated values, check each
            parts = cond.split("|")
            for part in parts:
                if part.strip() in SKIP_CONDITIONS:
                    return False
        return True

    # 1. Exact merchant match (highest priority)
    if merchant:
        merchant_lower = merchant.lower()
        merchant_rules = [
            r for r in card_rules
            if r["merchant"].lower() == merchant_lower and _is_eligible(r)
        ]
        if merchant_rules:
            return max(merchant_rules, key=lambda r: r["reward_rate"])

    # 2. Category match
    if category and category != "general":
        category_rules = [
            r for r in card_rules
            if r["category"] == category and not r["merchant"] and _is_eligible(r)
        ]
        if category_rules:
            return max(category_rules, key=lambda r: r["reward_rate"])

    # 3. General fallback
    general_rules = [
        r for r in card_rules
        if r["category"] == "general" and not r["merchant"] and _is_eligible(r)
    ]
    if general_rules:
        return max(general_rules, key=lambda r: r["reward_rate"])

    return None


def _compute_reward(rule: dict, amount: float) -> dict:
    """
    Compute the reward value for a given rule and transaction amount.
    Returns {reward_value, reward_type, effective_rate, capped, display_note}.
    """
    rate = rule["reward_rate"]
    raw_reward = amount * rate / 100.0

    capped = False
    effective_reward = raw_reward

    # Apply cap if present (simplified: assumes no prior usage this period)
    if rule["cap_amount"] is not None:
        if effective_reward > rule["cap_amount"]:
            effective_reward = rule["cap_amount"]
            capped = True

    return {
        "reward_value": round(effective_reward, 2),
        "reward_type": rule["reward_type"],
        "effective_rate": rate,
        "capped": capped,
        "cap_amount": rule["cap_amount"],
        "cap_period": rule["cap_period"],
        "display_note": rule["display_note"],
        "match_type": "merchant" if rule["merchant"] else ("category" if rule["category"] != "general" else "general"),
    }


def recommend(user_id: int, merchant: str, category: str, amount: float) -> dict:
    """
    Main recommendation function.

    Returns:
    {
        "cards": [
            {
                "card_id": int,
                "card_name": str,
                "issuer": str,
                "reward_value": float,
                "reward_type": str,
                "effective_rate": float,
                "match_type": str,
                "display_note": str,
                "capped": bool,
            },
            ...  # second card if close
        ],
        "suggestion_type": "single" | "dual",
        "amount": float,
        "merchant": str,
        "category": str,
    }
    """
    cards_db = load_cards()
    rewards_db = load_card_rewards()
    user_cards_db = load_user_cards()

    card_ids = _get_user_card_ids(user_id, user_cards_db)
    if not card_ids:
        return {
            "cards": [],
            "suggestion_type": "none",
            "amount": amount,
            "merchant": merchant,
            "category": category,
            "message": "No cards found for this user.",
        }

    # Score each card
    scored = []
    for cid in card_ids:
        rule = _find_best_rule(cid, merchant, category, rewards_db)
        if rule is None:
            continue
        result = _compute_reward(rule, amount)
        card_info = cards_db.get(cid, {})
        scored.append({
            "card_id": cid,
            "card_name": card_info.get("card_name", f"Card {cid}"),
            "issuer": card_info.get("issuer", ""),
            "reward_value": result["reward_value"],
            "reward_type": result["reward_type"],
            "effective_rate": result["effective_rate"],
            "match_type": result["match_type"],
            "display_note": result["display_note"],
            "capped": result["capped"],
            "cap_amount": result["cap_amount"],
            "cap_period": result["cap_period"],
        })

    if not scored:
        return {
            "cards": [],
            "suggestion_type": "none",
            "amount": amount,
            "merchant": merchant,
            "category": category,
            "message": "No applicable reward rules found for your cards.",
        }

    # Sort by reward_value descending
    scored.sort(key=lambda x: x["reward_value"], reverse=True)

    best = scored[0]
    suggestion_type = "single"
    result_cards = [best]

    # Check if second card is close enough to suggest both
    if len(scored) > 1:
        second = scored[1]
        if best["reward_value"] > 0:
            gap = (best["reward_value"] - second["reward_value"]) / best["reward_value"]
            if gap <= DUAL_SUGGESTION_THRESHOLD:
                suggestion_type = "dual"
                result_cards.append(second)

    return {
        "cards": result_cards,
        "suggestion_type": suggestion_type,
        "amount": amount,
        "merchant": merchant,
        "category": category,
    }
