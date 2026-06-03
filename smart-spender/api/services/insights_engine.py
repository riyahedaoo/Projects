"""
Insights engine: computes milestone progress, cap usage, lounge status,
and spending summaries from user transaction history.
"""

from datetime import date, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func, extract

from api.db.models import (
    Card, CardMilestone, CardReward, CardLoungeAccess,
    UserCard, UserTransaction, UserLoungeVisit,
)


def _current_year_start() -> date:
    today = date.today()
    return date(today.year, 1, 1)


def _current_quarter_start() -> date:
    today = date.today()
    quarter_month = ((today.month - 1) // 3) * 3 + 1
    return date(today.year, quarter_month, 1)


def _current_month_start() -> date:
    today = date.today()
    return date(today.year, today.month, 1)


def _period_start(period: str) -> date:
    if period == "yearly":
        return _current_year_start()
    elif period == "quarterly":
        return _current_quarter_start()
    elif period in ("monthly", "statement_cycle"):
        return _current_month_start()
    return _current_year_start()


def get_milestone_progress(user_id: int, db: Session) -> list[dict]:
    user_cards = db.query(UserCard).filter(UserCard.user_id == user_id).all()
    card_ids = [uc.card_id for uc in user_cards]

    results = []
    for card_id in card_ids:
        card = db.query(Card).filter(Card.id == card_id).first()
        if not card:
            continue

        milestones = (
            db.query(CardMilestone)
            .filter(CardMilestone.card_id == card_id)
            .filter(CardMilestone.progress_trackable == True)
            .all()
        )

        for ms in milestones:
            if ms.period == "one_time":
                continue

            start = _period_start(ms.period)
            current_spend = (
                db.query(func.coalesce(func.sum(UserTransaction.amount), 0))
                .filter(
                    UserTransaction.user_id == user_id,
                    UserTransaction.card_id == card_id,
                    UserTransaction.created_at >= start,
                )
                .scalar()
            )

            threshold = ms.spend_threshold
            progress_pct = min(round((current_spend / threshold) * 100, 1), 100.0) if threshold > 0 else 0
            remaining = max(threshold - current_spend, 0)

            results.append({
                "card_id": card_id,
                "card_name": card.card_name,
                "milestone_type": ms.milestone_type,
                "spend_threshold": threshold,
                "period": ms.period,
                "current_spend": round(current_spend, 2),
                "progress_pct": progress_pct,
                "remaining": round(remaining, 2),
                "reward_value": ms.reward_value,
                "reward_currency": ms.reward_currency or "INR",
                "display_note": ms.display_note or "",
            })

    return results


def get_cap_usage(user_id: int, db: Session) -> list[dict]:
    user_cards = db.query(UserCard).filter(UserCard.user_id == user_id).all()
    card_ids = [uc.card_id for uc in user_cards]

    results = []
    for card_id in card_ids:
        card = db.query(Card).filter(Card.id == card_id).first()
        if not card:
            continue

        capped_rules = (
            db.query(CardReward)
            .filter(
                CardReward.card_id == card_id,
                CardReward.cap_amount != None,
                CardReward.is_excluded == False,
            )
            .all()
        )

        seen_groups = set()
        for rule in capped_rules:
            group_key = rule.combined_cap_group or f"{card_id}_{rule.category}_{rule.merchant}"
            if group_key in seen_groups:
                continue
            seen_groups.add(group_key)

            start = _period_start(rule.cap_period or "monthly")

            if rule.combined_cap_group:
                group_rules = (
                    db.query(CardReward)
                    .filter(
                        CardReward.card_id == card_id,
                        CardReward.combined_cap_group == rule.combined_cap_group,
                    )
                    .all()
                )
                categories = [r.category for r in group_rules]
                merchants = [r.merchant for r in group_rules if r.merchant]
            else:
                categories = [rule.category]
                merchants = [rule.merchant] if rule.merchant else []

            query = (
                db.query(func.coalesce(func.sum(UserTransaction.reward_earned), 0))
                .filter(
                    UserTransaction.user_id == user_id,
                    UserTransaction.card_id == card_id,
                    UserTransaction.created_at >= start,
                    UserTransaction.category.in_(categories),
                )
            )
            if merchants:
                query = query.filter(UserTransaction.merchant.in_(merchants))

            used = query.scalar()
            cap = rule.cap_amount or 0
            remaining = max(cap - used, 0)

            results.append({
                "card_id": card_id,
                "card_name": card.card_name,
                "category": rule.combined_cap_group or rule.category,
                "merchant": rule.merchant or "",
                "cap_amount": cap,
                "cap_period": rule.cap_period or "monthly",
                "used": round(used, 2),
                "remaining": round(remaining, 2),
                "display_note": rule.display_note or "",
            })

    return results


def get_lounge_status(user_id: int, db: Session) -> list[dict]:
    user_cards = db.query(UserCard).filter(UserCard.user_id == user_id).all()
    card_ids = [uc.card_id for uc in user_cards]

    results = []
    for card_id in card_ids:
        card = db.query(Card).filter(Card.id == card_id).first()
        if not card:
            continue

        access_rules = (
            db.query(CardLoungeAccess)
            .filter(CardLoungeAccess.card_id == card_id)
            .all()
        )

        for rule in access_rules:
            year_start = _current_year_start()
            used = (
                db.query(func.count(UserLoungeVisit.id))
                .filter(
                    UserLoungeVisit.user_id == user_id,
                    UserLoungeVisit.card_id == card_id,
                    UserLoungeVisit.lounge_type == rule.lounge_type,
                    UserLoungeVisit.visit_date >= year_start,
                )
                .scalar()
            )

            total = rule.complimentary_visits_per_year or 0
            remaining = None if rule.is_unlimited else max(total - used, 0)

            results.append({
                "card_id": card_id,
                "card_name": card.card_name,
                "lounge_type": rule.lounge_type,
                "lounge_network": rule.lounge_network or "",
                "total_visits": total,
                "used_visits": used,
                "remaining_visits": remaining,
                "is_unlimited": rule.is_unlimited,
                "display_note": rule.display_note or "",
            })

    return results


def get_spending_summary(user_id: int, db: Session) -> dict:
    year_start = _current_year_start()

    txns = (
        db.query(UserTransaction)
        .filter(
            UserTransaction.user_id == user_id,
            UserTransaction.created_at >= year_start,
        )
        .all()
    )

    total_spent = 0.0
    total_rewards = 0.0
    by_category: dict[str, float] = {}
    by_card: dict[str, float] = {}

    card_name_cache: dict[int, str] = {}

    for txn in txns:
        total_spent += txn.amount
        total_rewards += txn.reward_earned

        by_category[txn.category] = by_category.get(txn.category, 0) + txn.amount

        if txn.card_id not in card_name_cache:
            card = db.query(Card).filter(Card.id == txn.card_id).first()
            card_name_cache[txn.card_id] = card.card_name if card else f"Card {txn.card_id}"
        card_name = card_name_cache[txn.card_id]
        by_card[card_name] = by_card.get(card_name, 0) + txn.amount

    return {
        "total_spent": round(total_spent, 2),
        "total_rewards": round(total_rewards, 2),
        "by_category": {k: round(v, 2) for k, v in by_category.items()},
        "by_card": {k: round(v, 2) for k, v in by_card.items()},
        "transaction_count": len(txns),
    }
