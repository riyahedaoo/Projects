"""
Core reward matching engine.
Given a parsed transaction (merchant, category, amount) and a user's cards,
computes the best card to use based on reward rules only.
Works with SQLAlchemy models.
"""

from sqlalchemy.orm import Session

from api.db.models import Card, CardReward, UserCard

DUAL_SUGGESTION_THRESHOLD = 0.20

SKIP_CONDITIONS = {
    "non_prime", "amazon_pay_partner", "google_pay",
    "monthly_spend_gt_150000", "monthly_spend_gt_20000",
    "monthly_spend_lte_20000", "monthly_spend_lte_150000",
    "travel_edge_portal", "international", "tata_neu_app_neupass",
    "tata_neu", "idfc_travel_shop",
}


def _is_eligible(rule: CardReward) -> bool:
    if rule.is_excluded:
        return False
    cond = rule.condition
    if cond:
        parts = cond.split("|")
        for part in parts:
            if part.strip() in SKIP_CONDITIONS:
                return False
    return True


def _find_best_rule(card_id: int, merchant: str, category: str,
                    db: Session) -> CardReward | None:
    card_rules = db.query(CardReward).filter(CardReward.card_id == card_id).all()

    # 1. Exact merchant match
    if merchant:
        merchant_lower = merchant.lower()
        merchant_rules = [
            r for r in card_rules
            if r.merchant and r.merchant.lower() == merchant_lower and _is_eligible(r)
        ]
        if merchant_rules:
            return max(merchant_rules, key=lambda r: r.reward_rate)

    # 2. Category match
    if category and category != "general":
        category_rules = [
            r for r in card_rules
            if r.category == category and not r.merchant and _is_eligible(r)
        ]
        if category_rules:
            return max(category_rules, key=lambda r: r.reward_rate)

    # 3. General fallback
    general_rules = [
        r for r in card_rules
        if r.category == "general" and not r.merchant and _is_eligible(r)
    ]
    if general_rules:
        return max(general_rules, key=lambda r: r.reward_rate)

    return None


def _compute_reward(rule: CardReward, amount: float) -> dict:
    rate = rule.reward_rate
    raw_reward = amount * rate / 100.0

    capped = False
    effective_reward = raw_reward

    if rule.cap_amount is not None:
        if effective_reward > rule.cap_amount:
            effective_reward = rule.cap_amount
            capped = True

    return {
        "reward_value": round(effective_reward, 2),
        "reward_type": rule.reward_type,
        "effective_rate": rate,
        "capped": capped,
        "cap_amount": rule.cap_amount,
        "cap_period": rule.cap_period,
        "display_note": rule.display_note or "",
        "match_type": (
            "merchant" if rule.merchant
            else ("category" if rule.category != "general" else "general")
        ),
    }


def recommend(user_id: int, merchant: str, category: str,
              amount: float, db: Session, return_all: bool = False) -> dict:
    card_ids = [
        uc.card_id for uc in
        db.query(UserCard).filter(UserCard.user_id == user_id).all()
    ]

    if not card_ids:
        return {
            "cards": [],
            "suggestion_type": "none",
            "amount": amount,
            "merchant": merchant,
            "category": category,
            "message": "No cards found for this user.",
        }

    scored = []
    for cid in card_ids:
        rule = _find_best_rule(cid, merchant, category, db)
        if rule is None:
            # Card has no applicable rule, include with zero reward
            card = db.query(Card).filter(Card.id == cid).first()
            scored.append({
                "card_id": cid,
                "card_name": card.card_name if card else f"Card {cid}",
                "issuer": card.issuer if card else "",
                "reward_value": 0.0,
                "reward_type": card.reward_type if card else "cashback",
                "effective_rate": 0.0,
                "match_type": "none",
                "display_note": "No reward rule applicable",
                "capped": False,
                "cap_amount": None,
                "cap_period": None,
            })
            continue
        result = _compute_reward(rule, amount)
        card = db.query(Card).filter(Card.id == cid).first()
        scored.append({
            "card_id": cid,
            "card_name": card.card_name if card else f"Card {cid}",
            "issuer": card.issuer if card else "",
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

    scored.sort(key=lambda x: x["reward_value"], reverse=True)

    # If return_all is True, return all cards with their rewards
    if return_all:
        return {
            "cards": scored,
            "suggestion_type": "all",
            "amount": amount,
            "merchant": merchant,
            "category": category,
        }

    # Otherwise, return only the best (or best 2 if close) - original behavior
    best = scored[0]
    suggestion_type = "single"
    result_cards = [best]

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
